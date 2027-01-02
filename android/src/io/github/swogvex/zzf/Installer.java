package io.github.swogvex.zzf;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Pattern;
import java.util.zip.CRC32;

/** Puts ZZF in a mods folder. New files wait outside mods until all of them are there and right; then they move in. An
 *  install cut short goes on where it stopped. Plain Java, so it is tested on a PC (android/test). */
final class Installer {
    static final String ZZF = "MHGU-ZZF";
    private static final String WAITING = "zzf-descarga";  // next to mods: a move inside one disk is instant
    private static final String TURNED_OFF = "zzf-mods-apagados.txt";  // next to mods too
    private static final String PLUGINS = "romfs/nativeNX/plugins";
    private static final String KEEPER = PLUGINS + "/mhgu-sdk.nro";
    private static final String LAST = PLUGINS + "/zzf.nro";
    private static final String MARK = "# Written by the Mods tab";  // with it, a mod added later loads without being named
    private static final long SPARE = 50L << 20;
    private static final Pattern DEFINITIVE = Pattern.compile("(?i).*Definitive.*Edition.*");
    private static final Pattern OFF = Pattern.compile("\\s*#\\s*off:\\s*(.*)");

    static final int CHECK = 0, GET = 1, PLACE = 2, COPY = 3;
    interface Progress { void at(int stage, long done, long total); }

    static final class Clash extends IOException { Clash(String folder) { super(folder); } }
    static final class NoSpace extends IOException { final long needed; NoSpace(long n) { super("no space"); needed = n; } }

    private Installer() {}

    /** An install was cut short. */
    static boolean waiting(File mods) { return new File(mods.getParentFile(), WAITING).isDirectory(); }

    static String installed(File mods) {
        File v = new File(mods, ZZF + "/version.txt");
        try {
            if (!new File(mods, ZZF + "/romfs").isDirectory() || new File(mods.getParentFile(), WAITING).exists()) return null;
            return new String(Files.readAllBytes(v.toPath()), StandardCharsets.UTF_8).trim();
        } catch (IOException e) { return null; }
    }

    static void install(Pack pack, File mods, List<File> others, Progress progress) throws IOException {
        if (!mods.isDirectory() && !mods.mkdirs()) throw new IOException("cannot write in " + mods);
        for (Mod m : list(mods)) if (m.on && DEFINITIVE.matcher(m.name).matches()) throw new Clash(m.name);
        File dest = new File(mods, ZZF), waiting = new File(mods.getParentFile(), WAITING);
        List<Pack.Entry> changed = new ArrayList<>(), missing = new ArrayList<>();
        long total = 0, needed = 0;
        for (int i = 0; i < pack.entries.size(); i++) {
            Pack.Entry e = pack.entries.get(i);
            if (!same(new File(dest, e.name), e)) changed.add(e);
            progress.at(CHECK, i + 1, pack.entries.size());
        }
        if (!waiting.isDirectory() && !waiting.mkdirs()) throw new IOException("cannot write in " + waiting);
        for (Pack.Entry e : changed) {
            File to = new File(waiting, e.name);
            if (same(to, e)) continue;
            needed += e.size;
            missing.add(e);
        }
        if (needed + SPARE > waiting.getUsableSpace()) throw new NoSpace(needed + SPARE);
        for (File other : others) {  // the other Recomp may have the file already
            if (other.equals(mods)) continue;
            List<Pack.Entry> wanted = new ArrayList<>(missing);
            for (int i = 0; i < wanted.size(); i++) {
                Pack.Entry e = wanted.get(i);
                File from = new File(other, ZZF + "/" + e.name);
                progress.at(COPY, i + 1, wanted.size());
                if (!same(from, e)) continue;
                write(new File(waiting, e.name), Files.readAllBytes(from.toPath()));
                missing.remove(e);
            }
        }
        for (Pack.Entry e : missing) total += e.packed;
        long all = total;
        long[] done = {0};
        progress.at(GET, 0, all);
        pack.read(missing, (e, data) -> {
            write(new File(waiting, e.name), data);
            progress.at(GET, done[0] += e.packed, all);
        });
        long placed = 0;
        for (Pack.Entry e : changed) {
            File to = new File(dest, e.name);
            progress.at(PLACE, ++placed, changed.size());
            makeParent(to);
            Files.move(new File(waiting, e.name).toPath(), to.toPath(), StandardCopyOption.REPLACE_EXISTING);
        }
        Set<String> names = new HashSet<>();
        for (Pack.Entry e : pack.entries) names.add(e.name.toLowerCase(Locale.ROOT));
        prune(dest, "", names, () -> {});
        arrange(mods, false);
        delete(waiting);  // last: while it is there, the install is not finished
    }

    // ---- the other mods

    static final class Mod {
        final String name;
        boolean on;
        Mod(String name, boolean on) { this.name = name; this.on = on; }
    }

    /** The mods as Recomp reads them (its runtime/modorder.c). */
    static List<Mod> list(File mods) throws IOException {
        List<String> there = folders(mods);
        List<Mod> out = new ArrayList<>();
        File file = new File(mods, "load_order.txt");
        if (!file.isFile()) {
            for (String name : there) out.add(new Mod(name, !name.startsWith("_")));
            return out;
        }
        String[] lines = new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8).split("\\R", -1);  // never fails, whatever wrote it
        boolean tab = lines[0].trim().startsWith(MARK);
        for (String line : lines) {
            java.util.regex.Matcher off = OFF.matcher(line);
            boolean on = !off.matches();
            String name = (on ? line : off.group(1)).trim();
            if (there.remove(name)) out.add(new Mod(name, on));
        }
        for (String name : there) out.add(new Mod(name, tab));  // a folder that only this kind of list loads unnamed
        return out;
    }

    private static void save(File mods, List<Mod> list) throws IOException {
        StringBuilder text = new StringBuilder(MARK + "\n");
        for (Mod m : list) text.append(m.on ? "" : "# off: ").append(m.name).append("\n");
        write(new File(mods, "load_order.txt"), text.toString().getBytes(StandardCharsets.UTF_8));
    }

    /** Never beside ZZF: Definitive Edition, and a mod with a plugin that ZZF has too (another ZZF, mhgu-mods, 403JT's). */
    private static boolean clashes(File mods, String name) {
        if (DEFINITIVE.matcher(name).matches() || name.contains("Magnet-Spike")) return true;
        if (holds(new File(mods, name), Collections.singleton("zzf.nro"), 7)) return true;
        String[] ours = new File(mods, ZZF + "/" + PLUGINS).list();
        Set<String> plugins = new HashSet<>();
        if (ours != null) for (String n : ours) plugins.add(n.toLowerCase(Locale.ROOT));
        return holds(new File(mods, name), plugins, 7);
    }

    private static boolean holds(File dir, Set<String> plugins, int depth) {
        File[] all = depth == 0 ? null : dir.listFiles();
        if (all == null) return false;
        boolean here = dir.getName().equalsIgnoreCase("plugins");
        for (File f : all) if (f.isDirectory() ? holds(f, plugins, depth - 1) : here && plugins.contains(f.getName().toLowerCase(Locale.ROOT))) return true;
        return false;
    }

    /** ZZF is on and last, and no mod that clashes with it is on. */
    static boolean arranged(File mods) throws IOException {
        String last = "";
        for (Mod m : list(mods)) {
            if (!m.on) continue;
            last = m.name;
            if (!last.equals(ZZF) && clashes(mods, last)) return false;
        }
        return last.equals(ZZF);
    }

    /** ZZF on and last; the mods that clash with it (or, `alone`, all the others) are turned off, never deleted. */
    static void arrange(File mods, boolean alone) throws IOException {
        if (!new File(mods, ZZF).isDirectory()) return;  // a game without ZZF stays as it is
        List<Mod> out = new ArrayList<>();
        Set<String> off = turnedOff(mods);
        for (Mod m : list(mods)) {
            if (m.name.equals(ZZF)) continue;
            if (m.on && (alone || clashes(mods, m.name))) { m.on = false; off.add(m.name); }
            out.add(m);
        }
        out.add(new Mod(ZZF, true));
        remember(mods, off);
        save(mods, out);
    }

    /** The mods turned off here, on again; not those that clash with what is left of ZZF. */
    static void restore(File mods) throws IOException {
        if (!new File(mods, ZZF).isDirectory()) return;
        Set<String> off = turnedOff(mods), left = new TreeSet<>();
        List<Mod> all = list(mods);
        for (Mod m : all) {
            if (!off.contains(m.name)) continue;
            if (clashes(mods, m.name)) left.add(m.name);
            else m.on = true;
        }
        save(mods, all);
        remember(mods, left);
    }

    static void turnOff(File mods, String name) throws IOException {
        List<Mod> all = list(mods);
        boolean here = false;
        for (Mod m : all) if (m.name.equals(name)) { m.on = false; here = true; }
        if (!here) return;
        Set<String> off = turnedOff(mods);
        off.add(name);
        remember(mods, off);
        save(mods, all);
    }

    /** How many mods beside ZZF are on, or were turned off here and could be on again. */
    static int others(File mods, boolean on) throws IOException {
        Set<String> off = turnedOff(mods);
        int n = 0;
        for (Mod m : list(mods)) if (!m.name.equals(ZZF) && (on ? m.on : !m.on && off.contains(m.name) && !clashes(mods, m.name))) n++;
        return n;
    }

    private static Set<String> turnedOff(File mods) throws IOException {
        File f = new File(mods.getParentFile(), TURNED_OFF);
        return new TreeSet<>(f.isFile() ? Files.readAllLines(f.toPath(), StandardCharsets.UTF_8) : Collections.emptyList());
    }

    private static void remember(File mods, Set<String> names) throws IOException {
        File f = new File(mods.getParentFile(), TURNED_OFF);
        if (names.isEmpty()) Files.deleteIfExists(f.toPath());
        else write(f, (String.join("\n", names) + "\n").getBytes(StandardCharsets.UTF_8));
    }

    // ---- taking ZZF out

    /** Only the keeper is left: ZZF's SDK alone. It loads a save that has ZZF gear, keeps that gear aside and gives it
     *  back when ZZF is installed again. Without it such a save does not load. */
    static boolean removed(File mods) {
        return !waiting(mods) && new File(mods, ZZF + "/" + KEEPER).isFile() && !new File(mods, ZZF + "/version.txt").exists()
            && !new File(mods, ZZF + "/" + LAST).exists();
    }

    static void remove(File mods, Progress progress) throws IOException {
        if (!new File(mods, ZZF + "/" + KEEPER).isFile()) throw new IOException(KEEPER + " is missing");
        arrange(mods, false);  // the keeper must load
        delete(new File(mods.getParentFile(), WAITING));
        File dest = new File(mods, ZZF);
        long total = count(dest);
        long[] done = {0};
        Files.deleteIfExists(new File(dest, "version.txt").toPath());  // first: cut short, it is a ZZF to install again
        prune(dest, "", new HashSet<>(Arrays.asList(KEEPER.toLowerCase(Locale.ROOT), LAST.toLowerCase(Locale.ROOT))), () -> progress.at(PLACE, ++done[0], total));
        restore(mods);
        Files.deleteIfExists(new File(dest, LAST).toPath());  // last: with it, removed() is still false
    }

    /** The keeper too, for a save with nothing of ZZF. */
    static void forget(File mods) throws IOException {
        delete(new File(mods, ZZF));
        Set<String> off = turnedOff(mods);
        List<Mod> left = list(mods);
        for (Mod m : left) if (off.contains(m.name) && !holds(new File(mods, m.name), Collections.singleton("zzf.nro"), 7)) m.on = true;
        remember(mods, Collections.emptySet());
        save(mods, left);
        if (!left.isEmpty()) return;  // without this folder, khorne's Recomp uses its own again
        Files.deleteIfExists(new File(mods, "load_order.txt").toPath());
        String[] files = mods.list();
        if (files != null && files.length == 0) Files.delete(mods.toPath());
    }

    private static long count(File dir) {
        File[] all = dir.listFiles();
        if (all == null) return 1;
        long n = 0;
        for (File f : all) n += count(f);
        return n;
    }

    // ---- files

    private static List<String> folders(File mods) {
        File[] all = mods.listFiles(File::isDirectory);
        List<String> names = new ArrayList<>();
        if (all != null) for (File f : all) names.add(f.getName());
        names.sort(String.CASE_INSENSITIVE_ORDER);  // as Recomp does
        return names;
    }

    private static boolean same(File file, Pack.Entry e) throws IOException {
        if (!file.isFile() || file.length() != e.size) return false;
        CRC32 crc = new CRC32();
        byte[] b = new byte[1 << 16];
        try (InputStream in = new FileInputStream(file)) { for (int n; (n = in.read(b)) > 0; ) crc.update(b, 0, n); }
        return (int) crc.getValue() == e.crc;
    }

    private static void makeParent(File file) throws IOException {
        File dir = file.getParentFile();
        if (!dir.isDirectory() && !dir.mkdirs()) throw new IOException("cannot write in " + dir);
    }

    private static void write(File to, byte[] data) throws IOException {
        makeParent(to);
        File half = new File(to.getPath() + ".zzf");  // never half a file under its own name
        try (OutputStream out = new FileOutputStream(half)) { out.write(data); }
        Files.move(half.toPath(), to.toPath(), StandardCopyOption.REPLACE_EXISTING);
    }

    /** `keep` in lower case: on a phone's shared storage "Arc" and "arc" are the same file. */
    private static void prune(File dir, String path, Set<String> keep, Runnable each) throws IOException {
        File[] all = dir.listFiles();
        if (all == null) return;
        for (File f : all) {
            if (f.isDirectory()) {
                prune(f, path + f.getName() + "/", keep, each);
                String[] left = f.list();
                if (left != null && left.length == 0) Files.delete(f.toPath());
            } else if (!keep.contains((path + f.getName()).toLowerCase(Locale.ROOT))) {
                Files.delete(f.toPath());
                each.run();
            }
        }
    }

    private static void delete(File f) throws IOException {
        File[] all = f.listFiles();
        if (all != null) for (File x : all) delete(x);
        Files.deleteIfExists(f.toPath());
    }

    /** Copies the save next to `mods`, when there is one; keeps the last five copies and the one from before ZZF. */
    static void backup(File mods, File to, String name) throws IOException {
        keep(save(mods), to, name);
    }

    static File save(File mods) { return new File(mods.getParentFile(), "save/save_0"); }
    static boolean isSave(File dir) { return new File(dir, "system").length() > 0; }

    /** Whether ZZF's gear is there: the Recomps' own "Export save" leaves these files out. */
    static boolean hasGear(File dir) {
        String[] gear = dir.list((d, n) -> n.startsWith("mhgu-sdk-"));
        return gear != null && gear.length > 0;
    }

    /** When it was last saved in the game: every copy keeps the time of its files. */
    static long when(File dir) { return new File(dir, "system").lastModified(); }

    /** The saves one or two folders down, the latest first. */
    static List<File> saves(File... roots) {
        List<File> all = new ArrayList<>();
        for (File root : roots) saves(root, 2, all);
        all.sort((a, b) -> Long.compare(when(b), when(a)));
        return all;
    }

    private static void saves(File dir, int deep, List<File> all) {
        File[] inside = dir.listFiles(File::isDirectory);
        if (inside == null) return;
        for (File f : inside) if (isSave(f)) all.add(f); else if (deep > 1) saves(f, deep - 1, all);
    }

    /** A whole copy of the folder in `save` put in the game's place, with nothing of the save that was there. */
    static void bring(File copy, File save) throws IOException {
        File[] files = copy.listFiles(File::isFile);
        if (files == null || !isSave(copy)) throw new IOException("no save in " + copy);
        Set<String> names = new HashSet<>();
        for (File f : files) { same(f, new File(save, f.getName())); names.add(f.getName()); }
        if (names.add("system_backup")) same(new File(copy, "system"), new File(save, "system_backup"));
        File[] old = save.listFiles(f -> f.getName().startsWith("mhgu-sdk-") && !names.contains(f.getName()));
        if (old != null) for (File f : old) Files.delete(f.toPath());
    }

    private static void same(File from, File to) throws IOException {
        write(to, Files.readAllBytes(from.toPath()));
        to.setLastModified(from.lastModified());
    }

    static void keep(File save, File to, String name) throws IOException {
        File[] files = save.listFiles(File::isFile);
        if (files == null || files.length == 0) return;
        while (new File(to, name).exists()) name += "+";  // never over another copy, such as the other Recomp's
        for (File f : files) same(f, new File(to, name + "/" + f.getName()));
        File[] copies = to.listFiles(f -> f.isDirectory() && Character.isDigit(f.getName().charAt(0)));
        if (copies == null) return;
        Arrays.sort(copies);
        for (int i = 0; i < copies.length - 5; i++) delete(copies[i]);
    }
}
