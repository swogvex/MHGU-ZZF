package io.github.swogvex.zzf;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/** The installer, on a PC: java -ea io.github.swogvex.zzf.SelfTest (run by tests/test_android.py). */
public final class SelfTest {
    private static final String MARK = "# Written by the Mods tab\n";
    private static final List<Long> reads = new ArrayList<>();
    private static long cutAfter = Long.MAX_VALUE;

    private static Pack pack(Path file) throws IOException {
        Pack.Source real = Pack.file(file.toFile());
        return new Pack(new Pack.Source() {
            @Override public long size() throws IOException { return real.size(); }
            @Override public byte[] read(long at, int count) throws IOException {
                if (reads.size() >= cutAfter) throw new IOException("connection lost");
                reads.add((long) count);
                return real.read(at, count);
            }
            @Override public void close() throws IOException { real.close(); }
        });
    }

    private static Path zip(Path dir, String name, String... files) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (ZipOutputStream z = new ZipOutputStream(bytes)) {
            for (int i = 0; i < files.length; i += 2) {
                z.putNextEntry(new ZipEntry(files[i]));
                z.write(files[i + 1].getBytes(StandardCharsets.UTF_8));
                z.closeEntry();
            }
        }
        return Files.write(dir.resolve(name), bytes.toByteArray());
    }

    private static String text(File f) throws IOException { return new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8); }
    private static void put(File f, String s) throws IOException {
        f.getParentFile().mkdirs();
        Files.write(f.toPath(), s.getBytes(StandardCharsets.UTF_8));
    }
    private static void delete(File f) throws IOException {
        File[] all = f.listFiles();
        if (all != null) for (File x : all) delete(x);
        Files.delete(f.toPath());
    }
    private static void fails(String why, Path zip) {
        try { pack(zip); } catch (IOException e) { return; }
        throw new AssertionError(why);
    }

    public static void main(String[] args) throws IOException {
        Path dir = Files.createTempDirectory("zzf");
        StringBuilder noise = new StringBuilder();
        java.util.Random random = new java.util.Random(1);
        for (int i = 0; i < 300000; i++) noise.append((char) (' ' + random.nextInt(90)));
        String big = noise.toString(), in = "MHGU-ZZF/romfs/nativeNX/";
        Path one = zip(dir, "one.zip", "MHGU-ZZF/version.txt", "1.0\n", in + "a", "first", in + "big", big, in + "gone/b", "b", in + "plugins/zzf.nro", "z");
        Path two = zip(dir, "two.zip", "MHGU-ZZF/version.txt", "1.1\n", in + "a", "second", in + "big", big, in + "c", "new", in + "plugins/zzf.nro", "z", in + "plugins/mhgu-sdk.nro", "s");

        // a first install, beside another mod, a second copy of ZZF and a save
        File mods = dir.resolve("game/mods").toFile(), zzf = new File(mods, "MHGU-ZZF");
        put(new File(mods, "Other/romfs/x"), "x");
        put(new File(mods, "zzf-old/Game/mods/MHGU-ZZF/romfs/nativeNX/plugins/zzf.nro"), "x");
        put(new File(mods, "load_order.txt"), "Other\nzzf-old\n");
        put(new File(mods.getParentFile(), "save/save_0/system"), "save");
        assert Installer.installed(mods) == null;
        Installer.install(pack(one), mods, Collections.emptyList(), (stage, done, total) -> {});
        assert "1.0".equals(Installer.installed(mods));
        assert text(new File(mods, "load_order.txt")).equals(MARK + "Other\n# off: zzf-old\nMHGU-ZZF\n") : text(new File(mods, "load_order.txt"));
        assert new File(mods, "zzf-old").isDirectory();

        // an update cut short does not touch what is installed, and the next try finishes it
        cutAfter = 3;  // the end of the zip, its list and version.txt
        reads.clear();
        try {
            Installer.install(pack(two), mods, Collections.emptyList(), (stage, done, total) -> {});
            throw new AssertionError("not cut");
        } catch (IOException e) { assert e.getMessage().equals("connection lost"); }
        assert text(new File(zzf, "romfs/nativeNX/a")).equals("first");
        cutAfter = Long.MAX_VALUE;
        reads.clear();
        Installer.install(pack(two), mods, Collections.emptyList(), (stage, done, total) -> {});
        assert "1.1".equals(Installer.installed(mods));
        assert text(new File(zzf, "romfs/nativeNX/a")).equals("second") && text(new File(zzf, "romfs/nativeNX/c")).equals("new");
        assert !new File(zzf, "romfs/nativeNX/gone").exists();
        long read = 0;
        for (long n : reads) read += n;
        assert read < Files.size(two) / 2 + 70000 : "the file that did not change was downloaded: " + read;

        // a damaged file is repaired; the other Recomp takes its files from the first one
        put(new File(zzf, "romfs/nativeNX/a"), "sekond");
        Installer.install(pack(two), mods, Collections.emptyList(), (stage, done, total) -> {});
        assert text(new File(zzf, "romfs/nativeNX/a")).equals("second");
        File second = dir.resolve("recomp/mods").toFile();
        long[] total = {-1};
        Installer.install(pack(two), second, java.util.Arrays.asList(mods, second), (stage, d, t) -> { if (stage == Installer.GET) total[0] = t; });
        assert total[0] == 0 && "1.1".equals(Installer.installed(second)) && text(new File(second, "load_order.txt")).equals(MARK + "MHGU-ZZF\n");

        // the save's copies
        File copies = dir.resolve("copies").toFile();
        for (int i = 0; i < 7; i++) Installer.backup(mods, copies, "2027010" + i);
        assert copies.list().length == 5 && text(new File(copies, "20270106/system")).equals("save");

        Installer.backup(mods, copies, "antes");
        put(new File(second.getParentFile(), "save/save_0/system"), "other");
        Installer.backup(second, copies, "antes");  // the other game's copy does not replace it
        assert text(new File(copies, "antes/system")).equals("save") && text(new File(copies, "antes+/system")).equals("other");
        delete(new File(second.getParentFile(), "save"));

        // a game without ZZF stays as it is; its list, with no file, goes as Recomp sorts it, and a broken one does not stop it
        File third = dir.resolve("third/mods").toFile();
        put(new File(third, "Zeta/x"), "x");
        put(new File(third, "alpha/x"), "x");
        Installer.arrange(third, true);
        Installer.restore(third);
        Installer.turnOff(third, "nothing");
        assert third.list().length == 2;
        assert Installer.list(third).get(0).name.equals("alpha");
        Files.write(new File(third, "load_order.txt").toPath(), new byte[] {(byte) 0xff, '\n', 'Z', 'e', 't', 'a', '\n'});
        assert Installer.list(third).get(0).name.equals("Zeta");

        // a file whose name changes only in its capitals is not deleted
        put(new File(third, "MHGU-ZZF/romfs/nativeNX/C"), "new");
        Installer.install(pack(two), third, Collections.emptyList(), (stage, d, t) -> {});
        assert new File(third, "MHGU-ZZF/romfs/nativeNX/c").isFile() || new File(third, "MHGU-ZZF/romfs/nativeNX/C").isFile();

        // what is not ZZF's pack is refused
        fails("another zip", zip(dir, "x.zip", "readme.txt", "x"));
        fails("a way out of the folder", zip(dir, "y.zip", "MHGU-ZZF/version.txt", "1", "MHGU-ZZF/../../x", "x"));
        byte[] b = Files.readAllBytes(two);
        fails("half a zip", Files.write(dir.resolve("half.zip"), java.util.Arrays.copyOf(b, b.length / 2)));
        put(new File(mods, "MHGU Definitive Edition/romfs/x"), "x");
        assert !Installer.arranged(mods);
        try {
            Installer.install(pack(two), mods, Collections.emptyList(), (stage, d, t) -> {});
            throw new AssertionError("beside Definitive Edition");
        } catch (Installer.Clash e) { Installer.turnOff(mods, e.getMessage()); }
        assert Installer.arranged(mods);

        // other mods: one added after ZZF, and one with a plugin of the same name
        put(new File(mods, "sdk/in/romfs/nativeNX/plugins/MHGU-SDK.nro"), "x");
        put(new File(mods, "Zeta/romfs/x"), "x");
        assert !Installer.arranged(mods);
        Installer.arrange(mods, false);
        assert Installer.arranged(mods);
        String order = text(new File(mods, "load_order.txt"));
        assert order.contains("# off: sdk\n") && order.contains("\nZeta\n") && order.contains("\nOther\n") && order.endsWith("\nMHGU-ZZF\n") : order;
        assert Installer.others(mods, true) == 2;
        Installer.arrange(mods, true);
        assert Installer.others(mods, true) == 0 && Installer.others(mods, false) == 2;
        Installer.restore(mods);
        assert text(new File(mods, "load_order.txt")).equals(order);

        // taking it out is cut short: it does not count as done
        try {
            Installer.remove(mods, (stage, d, t) -> { if (d == 2) throw new IllegalStateException(); });
            throw new AssertionError("not cut");
        } catch (IllegalStateException e) { assert !Installer.removed(mods) && Installer.installed(mods) == null; }

        // taken out: only the keeper stays, a mod that clashes with it stays off; installed again; then all of it
        Installer.remove(mods, (stage, d, t) -> {});
        order = text(new File(mods, "load_order.txt"));
        assert Installer.removed(mods) && Installer.installed(mods) == null && Installer.arranged(mods);
        assert java.util.Arrays.equals(zzf.list(), new String[] {"romfs"}) && new File(zzf, "romfs/nativeNX/plugins").list().length == 1;
        assert order.contains("# off: sdk\n") && order.contains("\nOther\n") : order;
        File cut = new File(mods.getParentFile(), "zzf-descarga");
        cut.mkdir();  // and an install over it, cut short, is not "taken out" either
        assert !Installer.removed(mods);
        Installer.install(pack(two), mods, Collections.emptyList(), (stage, d, t) -> {});
        assert !Installer.removed(mods) && "1.1".equals(Installer.installed(mods));
        Installer.remove(mods, (stage, d, t) -> {});
        Installer.forget(mods);
        order = text(new File(mods, "load_order.txt"));
        assert !zzf.exists() && !Installer.removed(mods) && !order.contains("MHGU-ZZF") && order.contains("\nsdk\n")
            && order.contains("\nMHGU Definitive Edition\n") && order.contains("# off: zzf-old\n") : order;
        assert text(new File(mods.getParentFile(), "save/save_0/system")).equals("save");
        Installer.remove(second, (stage, d, t) -> {});
        Installer.forget(second);
        assert !second.exists();  // it held nothing else
        // the whole save, out and back in over another one
        File live = dir.resolve("live/save/save_0").toFile(), kept = dir.resolve("kept").toFile();
        put(new File(live, "system"), "mine");
        put(new File(live, "mhgu-sdk-0.json"), "gear");
        assert new File(live, "system").setLastModified(1_000_000_000_000L);
        Installer.keep(live, kept, "partida-1");
        put(new File(live, "system"), "other");
        put(new File(live, "mhgu-sdk-0.json"), "other");
        put(new File(live, "mhgu-sdk-1.json"), "other");
        Installer.keep(live, kept, "partida-2");
        List<File> found = Installer.saves(kept);
        assert found.size() == 2 && found.get(1).getName().equals("partida-1") && Installer.hasGear(found.get(1));
        Installer.bring(found.get(1), live);
        assert text(new File(live, "system")).equals("mine") && text(new File(live, "system_backup")).equals("mine");
        assert text(new File(live, "mhgu-sdk-0.json")).equals("gear") && !new File(live, "mhgu-sdk-1.json").exists();
        assert text(new File(kept, "partida-2/mhgu-sdk-1.json")).equals("other");
        // MEGA: a small server with its two answers, the address and the encrypted bytes
        byte[] key = new byte[32], aes = new byte[16];
        random.nextBytes(key);
        for (int i = 0; i < 16; i++) aes[i] = (byte) (key[i] ^ key[i + 16]);
        byte[] plain = Files.readAllBytes(two), secret;
        try {
            javax.crypto.Cipher cipher = javax.crypto.Cipher.getInstance("AES/CTR/NoPadding");
            byte[] iv = java.util.Arrays.copyOf(java.util.Arrays.copyOfRange(key, 16, 24), 16);
            cipher.init(javax.crypto.Cipher.ENCRYPT_MODE, new javax.crypto.spec.SecretKeySpec(aes, "AES"), new javax.crypto.spec.IvParameterSpec(iv));
            secret = cipher.doFinal(plain);
        } catch (java.security.GeneralSecurityException e) { throw new IOException(e); }
        com.sun.net.httpserver.HttpServer server = com.sun.net.httpserver.HttpServer.create(new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        String site = "http://127.0.0.1:" + server.getAddress().getPort();
        server.createContext("/cs", x -> {
            byte[] a = ("[{\"s\":" + secret.length + ",\"g\":\"" + site.replace("/", "\\/") + "\\/file\"}]").getBytes(StandardCharsets.UTF_8);
            x.sendResponseHeaders(200, a.length);
            x.getResponseBody().write(a);
            x.close();
        });
        server.createContext("/file", x -> {
            String[] range = x.getRequestHeaders().getFirst("Range").substring(6).split("-");
            int from = Integer.parseInt(range[0]), to = Integer.parseInt(range[1]) + 1;
            x.getResponseHeaders().set("Content-Range", "bytes " + from + "-" + (to - 1) + "/" + secret.length);
            x.sendResponseHeaders(206, to - from);
            x.getResponseBody().write(secret, from, to - from);
            x.close();
        });
        server.start();
        File fromMega = dir.resolve("mega/mods").toFile();
        String text = java.util.Base64.getUrlEncoder().withoutPadding().encodeToString(key);
        Installer.install(new Pack(Pack.mega(site + "/cs", "abcdefgh", text)), fromMega, Collections.emptyList(), (stage, d, t) -> {});
        server.stop(0);
        assert "1.1".equals(Installer.installed(fromMega));
        System.out.println("ok");
    }
}
