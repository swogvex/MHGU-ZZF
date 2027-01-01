package io.github.swogvex.zzf;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.Settings;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.File;
import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/** One screen and one big button: it always says the next thing to do, until it says "play". */
public final class MainActivity extends Activity {
    private static final String TOUCH = "com.mhgu.recomp", ORIGINAL = "io.github.morerokk.mhgurecomp";
    private static final String TOUCH_PAGE = "https://github.com/khorne-hub/gu-native/releases/latest";
    private static final int TEXT = 0xfff6efe0, SOFT = 0xffcfc6b2;
    private static final String ORIGINAL_PAGE = "https://github.com/morerokk/MHGURecomp/releases/latest";
    private static final byte[] BUILD = {(byte) 0xfb, 0x08, (byte) 0xf1, (byte) 0xd2, 0x0f, (byte) 0xd1, 0x20, 0x4f};  // MHGU 1.4.0's first bytes
    private static final boolean TEST = false;  // build_android.py --test
    private static final int ZIP = 7;
    private static volatile boolean busy;  // one install at a time, also if the screen is made again

    private FrameLayout all;
    private LinearLayout page, foot;
    private ScrollView said;
    private ImageView logo;
    private final android.graphics.Rect edge = new android.graphics.Rect();  // the bars and the camera's hole
    private TextView title, text, note, other, language;
    private Button main;
    private Look.Gauge bar;
    private boolean spanish;  // the phone's language until the player picks one
    private Runnable help;  // what "options and help" opens; null: not shown
    private final List<File> lives = new ArrayList<>();  // the original's saves, where the game has them now
    private boolean touched;  // khorne's is installed: its save is seen only in PORTS
    private boolean played;  // ZZF is or was here: the save may hold its gear
    private int turn;  // an answer of an older look is dropped

    private String t(String es, String en) { return spanish ? es : en; }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        getWindow().getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        getWindow().setStatusBarColor(0);
        getWindow().setNavigationBarColor(0);
        spanish = getPreferences(MODE_PRIVATE).getBoolean("spanish", Locale.getDefault().getLanguage().equals("es"));
        logo = new ImageView(this);
        logo.setImageResource(getResources().getIdentifier("logo", "drawable", getPackageName()));
        logo.setContentDescription("MHGU ZZF");
        title = label(28, TEXT);
        title.setTypeface(Typeface.create(Typeface.SERIF, Typeface.BOLD));
        title.setAccessibilityHeading(true);
        text = label(17, TEXT);
        text.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        note = label(15, SOFT);
        LinearLayout words = column();
        words.addView(title, line(0));
        words.addView(text, line(8));
        words.addView(note, line(10));
        said = new ScrollView(this);
        said.setVerticalFadingEdgeEnabled(true);
        said.addView(words);
        main = Look.button(this);
        bar = new Look.Gauge(this);
        other = label(16, SOFT);
        other.setGravity(Gravity.CENTER);
        other.setPaintFlags(other.getPaintFlags() | Paint.UNDERLINE_TEXT_FLAG);
        // the button and the gauge share one place, and the link below keeps its own even when it is not shown
        FrameLayout act = new FrameLayout(this);
        act.addView(main, new FrameLayout.LayoutParams(-1, px(66), Gravity.CENTER));
        act.addView(bar, new FrameLayout.LayoutParams(-1, px(52), Gravity.CENTER));
        foot = column();
        foot.addView(act, new LinearLayout.LayoutParams(-1, px(66)));
        foot.addView(other, new LinearLayout.LayoutParams(-1, px(52)));
        all = new FrameLayout(this);
        Look.Scene scene = new Look.Scene(this);
        all.addView(scene);
        said.addOnLayoutChangeListener((v, l, t, r, b, ol, ot, or, ob) -> scene.wordsAt(t));
        all.setOnApplyWindowInsetsListener((v, insets) -> {
            edge.set(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(), insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            place();
            return insets;
        });
        language = label(15, SOFT);
        language.setGravity(Gravity.CENTER);
        android.graphics.drawable.GradientDrawable plate = new android.graphics.drawable.GradientDrawable();
        plate.setColor(0xb0140e0a);
        plate.setCornerRadius(px(16));
        language.setBackground(new android.graphics.drawable.InsetDrawable(plate, 0, px(8), 0, px(8)));  // 48 to touch, 32 to see
        language.setOnClickListener(v -> {
            spanish = !spanish;
            getPreferences(MODE_PRIVATE).edit().putBoolean("spanish", spanish).apply();
            look();
        });
        all.addView(language, new FrameLayout.LayoutParams(px(84), px(48), Gravity.TOP | Gravity.RIGHT));
        place();
        setContentView(all);
        if (state == null) onNewIntent(getIntent());
    }

    private LinearLayout column() {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        return c;
    }

    @Override public void onConfigurationChanged(android.content.res.Configuration now) {
        super.onConfigurationChanged(now);
        place();
    }

    /** Upright: the logo, the picture, the words and the button, one below the other. Lying down: the picture on the left
     *  and the words and the button on the right. */
    private void place() {
        for (View v : new View[] {logo, said, foot}) if (v.getParent() != null) ((android.view.ViewGroup) v.getParent()).removeView(v);
        if (page != null) all.removeView(page);
        android.content.res.Configuration c = getResources().getConfiguration();
        boolean wide = c.screenWidthDp > c.screenHeightDp;
        int gap = px(24), width = Math.min(px(c.screenWidthDp) - 2 * gap, px(560));
        page = new LinearLayout(this);
        page.setPadding(edge.left + gap, edge.top + px(12), edge.right + gap, edge.bottom + px(8));
        logo.setScaleType(wide ? ImageView.ScaleType.FIT_START : ImageView.ScaleType.FIT_CENTER);
        if (wide) {
            FrameLayout left = new FrameLayout(this);
            left.addView(logo, new FrameLayout.LayoutParams(-1, px(84), Gravity.TOP));
            page.addView(left, new LinearLayout.LayoutParams(0, -1, 1));
            LinearLayout right = column();
            right.addView(said, new LinearLayout.LayoutParams(-1, 0, 1));
            right.addView(foot, new LinearLayout.LayoutParams(-1, -2));
            LinearLayout.LayoutParams half = new LinearLayout.LayoutParams(0, -1, 1);
            half.leftMargin = gap;
            page.addView(right, half);
        } else {
            page.setOrientation(LinearLayout.VERTICAL);
            page.setGravity(Gravity.CENTER_HORIZONTAL);
            page.addView(logo, new LinearLayout.LayoutParams(width, px(108)));
            page.addView(new View(this), new LinearLayout.LayoutParams(1, 0, 1));
            page.addView(said, new LinearLayout.LayoutParams(width, px(Math.min((int) (212 * c.fontScale), c.screenHeightDp * 2 / 5))));
            page.addView(foot, new LinearLayout.LayoutParams(width, -2));
        }
        all.addView(page);
        language.bringToFront();
        FrameLayout.LayoutParams corner = (FrameLayout.LayoutParams) language.getLayoutParams();
        corner.topMargin = edge.top;
        corner.rightMargin = edge.right + px(8);
        title.setPadding(0, 0, wide ? px(68) : 0, 0);  // the language is beside it
    }

    @Override protected void onResume() {
        super.onResume();
        if (!busy || turn == 0) look();
    }

    // ---- what to do next

    private void look() {
        int mine = ++turn;
        help = null;
        if (busy) {  // the screen was made again in the middle of an install
            show(t("Un momento…", "One moment…"), t("Sigo trabajando con ZZF. No abras el juego todavía.", "Still working on ZZF. Do not open the game yet."), null, null);
            all.postDelayed(() -> { if (mine == turn && !isDestroyed()) look(); }, 1000);
            return;
        }
        show(t("Un momento…", "One moment…"), t("Estoy mirando tu móvil.", "Looking at your phone."), null, null);
        if (!allowed()) {
            show(t("Paso 1: dame permiso", "Step 1: give permission"),
                t("La app necesita permiso para poner ZZF en la carpeta del juego. Pulsa el botón, activa el interruptor y vuelve atrás.",
                  "The app needs permission to put ZZF in the game's folder. Tap the button, turn the switch on and go back."),
                t("DAR PERMISO", "GIVE PERMISSION"), this::ask);
            return;
        }
        new Thread(() -> {
            boolean touch = has(TOUCH), original = has(ORIGINAL);
            Games games = new Games();
            for (File root : roots()) games.find(root, 4);
            List<File> mods = new ArrayList<>();
            if (original) mods.addAll(games.original);
            if (touch) for (File f : games.touch) if (!mods.contains(f)) mods.add(f);
            boolean tidy = true, removed = false;
            int asleep = 0;
            try {
                for (File f : mods) {
                    removed |= Installer.removed(f);
                    if (Installer.installed(f) == null) continue;
                    tidy &= Installer.arranged(f);
                    asleep += Installer.others(f, false);
                }
            } catch (IOException e) { Log.w("ZZF", "mods", e); }
            boolean arranged = tidy, out = removed;
            int sleeping = asleep;
            Found found = mods.isEmpty() ? null : newest();
            runOnUiThread(() -> {
                if (mine != turn || busy || isFinishing()) { if (found != null) found.close(); return; }
                lives.clear();
                if (original) for (File f : games.original) lives.add(Installer.save(f));
                touched = touch;
                played = out;
                for (File f : mods) played |= Installer.installed(f) != null;
                if (out) gone(mods, touch ? TOUCH : ORIGINAL, found);
                else decide(touch, original, mods, found, games, arranged, sleeping);
            });
        }).start();
    }

    private void decide(boolean touch, boolean original, List<File> mods, Found found, Games games, boolean arranged, int sleeping) {
        if (!touch && !original) {
            show(t("Falta el juego", "The game is missing"),
                t("Primero instala MHGU Recomp. Esta versión tiene botones en la pantalla. En la página, baja hasta «Assets» y pulsa el archivo que acaba en .apk.",
                  "Install MHGU Recomp first. This version has buttons on the screen. On the page, scroll to \"Assets\" and tap the file that ends in .apk."),
                t("IR A LA PÁGINA", "GO TO THE PAGE"), () -> open(TOUCH_PAGE));
            return;
        }
        if (mods.isEmpty()) {
            if (touch) show(t("No encuentro tu juego", "Your game was not found"),
                t("Abre MHGU y comprueba que el juego arranca. Tu carpeta del juego tiene dentro «exefs» y «romfs». Cuando arranque, ciérralo y vuelve aquí.",
                  "Open MHGU and check that the game starts. Your game's folder has \"exefs\" and \"romfs\" inside. Once it starts, close it and come back here."),
                t("ABRIR MHGU", "OPEN MHGU"), () -> play(TOUCH));
            else show(t("Falta un ajuste", "One setting is missing"),
                t("Solo una vez:\n1. Abre MHGU Recomp.\n2. Si te pregunta dónde guardar sus archivos, elige «Choose a folder». Si no pregunta: ajustes, pestaña «Android», «Files folder».\n3. Crea una carpeta llamada MHGU y elígela.\n4. Cierra el juego y vuelve aquí.",
                  "Only once:\n1. Open MHGU Recomp.\n2. If it asks where to keep its files, tap \"Choose a folder\". If it does not: settings, \"Android\" tab, \"Files folder\".\n3. Make a folder called MHGU and choose it.\n4. Close the game and come back here."),
                t("ABRIR MHGU RECOMP", "OPEN MHGU RECOMP"), () -> play(ORIGINAL));
            return;
        }
        String now = Installer.installed(mods.get(0));
        for (File f : mods) {
            String v = Installer.installed(f);
            if (v == null || !v.equals(now)) now = null;
        }
        String careful = warning(touch, original, games);
        String start = touch ? TOUCH : ORIGINAL;
        boolean here = false;
        for (File f : mods) here |= new File(f, Installer.ZZF).isDirectory();
        boolean there = here;
        help = () -> options(mods, start, there, sleeping);
        if (now != null && !arranged) {
            if (found != null) found.close();
            show(t("Otro mod choca con ZZF", "Another mod clashes with ZZF"),
                t("Has añadido o cambiado mods, y así el juego puede fallar. Pongo ZZF en su sitio y apago el que choca. No se borra nada.",
                  "Mods were added or changed, and the game may fail like this. ZZF goes back to its place and the one that clashes is turned off. Nothing is deleted."),
                t("ARREGLAR", "FIX IT"), () -> change(mods, f -> Installer.arrange(f, false)));
            return;
        }
        if (found == null) {
            if (now != null) show(t("ZZF está instalada", "ZZF is installed"),
                t("Tienes la versión " + now + ". No he podido mirar si hay una nueva. Puedes jugar igual.",
                  "You have version " + now + ". A newer one could not be looked for. You can play anyway."),
                t("JUGAR", "PLAY"), () -> play(start));
            else if (link().isEmpty()) show(t("Falta el paquete de ZZF", "ZZF's pack is missing"),
                t("En la página de ZZF, pulsa «Conectar la app». También puedes descargar «ZZF-Android.zip» y volver aquí: no lo abras ni lo muevas, lo encuentro yo.",
                  "On ZZF's page, tap \"Connect the app\". You can also download \"ZZF-Android.zip\" and come back here: do not open it or move it, the app finds it."),
                t("YA ESTÁ: BUSCAR", "DONE: LOOK FOR IT"), this::look);
            else show(t("No hay conexión", "No connection"),
                t("No consigo leer el paquete de ZZF. Comprueba el wifi. Si sigue igual, el enlace puede ser antiguo: pulsa otra vez «Conectar la app» en la página.",
                  "ZZF's pack cannot be read. Check the Wi-Fi. If it stays like this, the link may be old: tap \"Connect the app\" on the page again."),
                t("PROBAR OTRA VEZ", "TRY AGAIN"), this::look);
            return;
        }
        if (found.pack.version.equals(now) || now != null && !found.linked && older(found.pack.version, now)) {
            found.close();
            show(t("Todo listo", "All ready"), t("Tienes la última versión de ZZF: " + now + ". ¡A\u00a0cazar!", "You have the latest ZZF: " + now + ". Happy hunting!"),
                t("JUGAR", "PLAY"), () -> play(start));
            note.setText(!careful.isEmpty() ? careful : t("¿Hay una versión nueva con otro enlace? Cópialo y ve a Opciones y ayuda, «Pegar el enlace de ZZF».",
                "Is there a new version with another link? Copy it and go to Options and help, \"Paste ZZF's link\"."));
            return;
        }
        boolean update = now != null, half = false;
        for (File f : mods) half |= Installer.waiting(f);
        show(half ? t("Se quedó a medias", "It was cut short") : update ? t("Hay una versión nueva", "There is a new version") : t("Listo para instalar", "Ready to install"),
            (half ? t("Sigo por donde iba: lo que ya está no se descarga otra vez.", "It goes on where it was: nothing is downloaded twice.") : update ? t("Tienes la " + now + " y puedes pasar a la " + found.pack.version + ". Tu partida no se toca.", "You have " + now + " and can move to " + found.pack.version + ". Your save is not touched.")
                    : t("Voy a instalar ZZF " + found.pack.version + ".", "ZZF " + found.pack.version + " will be installed."))
            + t(" Antes, cierra el juego del todo.", " Close the game completely first."),
            half ? t("SEGUIR", "GO ON") : update ? t("ACTUALIZAR", "UPDATE") : t("INSTALAR ZZF", "INSTALL ZZF"), () -> install(found, mods, start));
        note.setText(!careful.isEmpty() ? careful : !update && !half && touch
            ? t("Consejo: antes de instalar, abre MHGU y ve a engranaje, «System», «Your game», «Save folder», «Use khorne-ports». Así esta app podrá guardar tu partida completa.",
                "Tip: before you install, open MHGU and go to gear, \"System\", \"Your game\", \"Save folder\", \"Use khorne-ports\". Then this app can keep your whole save.") : "");
    }

    private static boolean older(String a, String b) {
        String[] x = a.split("\\D+"), y = b.split("\\D+");
        for (int i = 0; i < Math.min(x.length, y.length); i++) {
            int c = x[i].length() != y[i].length() ? x[i].length() - y[i].length() : x[i].compareTo(y[i]);
            if (c != 0) return c < 0;
        }
        return x.length < y.length;
    }

    /** What may be wrong with the game itself, or nothing. */
    private String warning(boolean touch, boolean original, Games games) {
        StringBuilder out = new StringBuilder();
        for (String[] app : new String[][] {{TOUCH, "1.2.1"}, {ORIGINAL, "0.24.2"}}) {
            if (!(app[0].equals(TOUCH) ? touch : original)) continue;
            try {
                String version = getPackageManager().getPackageInfo(app[0], 0).versionName;
                if (version != null && older(version.replaceFirst("^\\D+", ""), app[1]))
                    out.append(t("Tu MHGU Recomp es la versión " + version + ". Actualízalo desde «Opciones y ayuda»: ZZF necesita la " + app[1] + " o una más nueva.",
                        "Your MHGU Recomp is version " + version + ". Update it in \"Options and help\": ZZF needs " + app[1] + " or a newer one."));
            } catch (PackageManager.NameNotFoundException e) { Log.w("ZZF", e); }
        }
        if (touch) for (File f : games.touch) {
            try (java.io.RandomAccessFile main = new java.io.RandomAccessFile(new File(f.getParentFile(), "exefs/main"), "r")) {
                byte[] id = new byte[BUILD.length];
                main.seek(0x40);
                main.readFully(id);
                if (!java.util.Arrays.equals(id, BUILD))
                    out.append(t("Ojo: tu juego no parece la versión 1.4.0, y ZZF solo funciona con esa. ", "Careful: your game does not look like version 1.4.0, the only one ZZF works with."));
            } catch (IOException e) { Log.w("ZZF", "main", e); }
        }
        return out.toString();
    }

    // ---- options

    private void options(List<File> mods, String start, boolean here, int sleeping) {
        List<String> names = new ArrayList<>();
        List<Runnable> jobs = new ArrayList<>();
        if (here) {
            names.add(t("El juego falla: reparar ZZF", "The game fails: repair ZZF"));
            jobs.add(() -> repair(mods, start));
            if (sleeping > 0) {
                names.add(t("Encender otra vez mis otros mods", "Turn my other mods on again"));
                jobs.add(() -> change(mods, Installer::restore));
            } else {
                names.add(t("Sigue fallando: jugar solo con ZZF", "It still fails: play with ZZF alone"));
                jobs.add(() -> ask(t("¿Jugar solo con ZZF?", "Play with ZZF alone?"), t("Apago tus otros mods para saber si alguno tiene la culpa. No se borran: luego puedes encenderlos aquí mismo.",
                    "Your other mods are turned off, to see if one of them is to blame. They are not deleted: turn them on again here later."), t("Apagarlos", "Turn them off"),
                    () -> change(mods, f -> Installer.arrange(f, true))));
            }
        }
        names.add(t("Exportar partida completa", "Export whole save"));
        jobs.add(this::keepSave);
        names.add(t("Importar partida guardada", "Import a saved copy"));
        jobs.add(this::bringSave);
        names.add(t("Mis archivos: partida, copias y registros", "My files: save, copies and logs"));
        jobs.add(() -> showFiles(mods, start));
        names.add(t("Actualizar MHGU Recomp", "Update MHGU Recomp"));
        jobs.add(() -> open(start.equals(TOUCH) ? TOUCH_PAGE : ORIGINAL_PAGE));
        names.add(t("Pegar el enlace de ZZF", "Paste ZZF's link"));
        jobs.add(this::paste);
        names.add(t("Elegir el archivo de ZZF a mano", "Choose ZZF's file by hand"));
        jobs.add(() -> byHand(mods));
        if (here) {
            names.add(t("Quitar ZZF", "Remove ZZF"));
            jobs.add(() -> leave(mods));
        }
        menu(names.toArray(new String[0]), jobs.toArray(new Runnable[0]));
    }

    private void showFiles(List<File> mods, String start) {
        StringBuilder where = new StringBuilder("\n\nMODS");
        for (File f : mods) {
            String v = Installer.installed(f);
            where.append("\n").append(f).append(v == null ? "" : "  ·  ZZF " + v);
        }
        tell(t("Mis archivos", "My files"), (start.equals(TOUCH)
            ? t("TU PARTIDA\nkhorne-ports/MHGU, si activaste «Use khorne-ports». Si no, está oculta dentro de Android/data.\n\nCOPIAS DE TU PARTIDA\nDocuments/ZZF-partidas\nDocuments/MHGU/backups\n\nREGISTRO, SI ALGO FALLA\nDeja pulsado el icono de MHGU y elige «Share log» o «Compartir registro».\n\nOJO\n«Export save» e «Import save» de MHGU no llevan tu equipo de ZZF. Usa «Exportar partida completa», en esta app.",
                "YOUR SAVE\nkhorne-ports/MHGU, if you turned on \"Use khorne-ports\". If not, it is hidden inside Android/data.\n\nCOPIES OF YOUR SAVE\nDocuments/ZZF-partidas\nDocuments/MHGU/backups\n\nLOG, IF SOMETHING FAILS\nHold down MHGU's icon and choose \"Share log\".\n\nCAREFUL\nMHGU's \"Export save\" and \"Import save\" leave your ZZF gear out. Use \"Export whole save\", in this app.")
            : t("TU PARTIDA\nLa carpeta save/save_0 de tu juego. Cópiala siempre entera.\n\nCOPIAS DE TU PARTIDA\nDocuments/ZZF-partidas\n\nREGISTRO, SI ALGO FALLA\nDeja pulsado el icono de MHGU Recomp y elige «Share log».\n\nOJO\n«Export save» e «Import save» del juego no llevan tu equipo de ZZF. Usa «Exportar partida completa», en esta app.",
                "YOUR SAVE\nThe folder save/save_0 of your game. Always copy all of it.\n\nCOPIES OF YOUR SAVE\nDocuments/ZZF-partidas\n\nLOG, IF SOMETHING FAILS\nHold down MHGU Recomp's icon and choose \"Share log\".\n\nCAREFUL\nThe game's \"Export save\" and \"Import save\" leave your ZZF gear out. Use \"Export whole save\", in this app."))
            + where);
    }

    private void menu(String[] names, Runnable... jobs) {
        Look.dress(new AlertDialog.Builder(this).setTitle(t("Opciones y ayuda", "Options and help"))
            .setItems(names, (d, i) -> jobs[i].run()).setNegativeButton(t("Volver", "Back"), null).create());
    }

    private void ask(String head, String body, String yes, Runnable run) {
        Look.dress(new AlertDialog.Builder(this).setTitle(head).setMessage(body).setPositiveButton(yes, (d, i) -> run.run()).setNegativeButton(t("No", "No"), null).create());
    }

    private interface Job { void on(File mods) throws IOException; }

    private void change(List<File> mods, Job job) { change(mods, job, false); }

    private void change(List<File> mods, Job job, boolean wears) {
        if (busy) return;
        busy = true;
        turn++;
        help = null;
        show(wears ? t("Guardando el equipo…", "Putting the gear away…") : t("Un momento…", "One moment…"), t("No cierres la app.", "Do not close the app."), null, null);
        bar.setVisibility(View.VISIBLE);
        bar.start(wears ? 1 : 0);
        bar.set(wears ? 0 : 1);
        new Thread(() -> {
            IOException error = null;
            long end = System.currentTimeMillis() + 1200;  // most are instant: time to see what happened
            for (File f : mods) try { job.on(f); } catch (IOException e) { Log.e("ZZF", "change", e); error = e; }
            IOException problem = error;
            try { Thread.sleep(Math.max(0, end - System.currentTimeMillis())); } catch (InterruptedException e) { Log.w("ZZF", e); }
            runOnUiThread(() -> { busy = false; if (problem == null) look(); else failed(problem, mods); });
        }).start();
    }

    private void leave(List<File> mods) {
        ask(t("¿Quitar ZZF?", "Remove ZZF?"),
            t("El juego vuelve a ser el normal y se liberan unos 600 MB.\n\nNo pierdes nada: tus armas, armaduras y materiales de ZZF se quedan guardados en tu partida. Si un día la instalas otra vez, todo vuelve.\n\nAntes, guarda y cierra el juego.",
              "The game goes back to normal and about 600 MB are freed.\n\nNothing is lost: your ZZF weapons, armour and materials stay in your save. If you install it again one day, everything comes back.\n\nSave and close the game first."),
            t("Quitar ZZF", "Remove ZZF"), () -> change(mods, f -> {
                if (!new File(f, Installer.ZZF).isDirectory()) return;
                Installer.backup(f, copies(), stamp());
                if (touched && f.equals(mods.get(0))) Installer.keep(PORTS, copies(), stamp());
                Installer.remove(f, (stage, done, total) -> runOnUiThread(() -> {
                    bar.set(1 - (float) done / total);
                    text.setText(t("Guardando el equipo… ", "Putting the gear away… ") + done * 100 / total + " %");
                }));
            }, true));
    }

    private void gone(List<File> mods, String start, Found found) {
        show(t("ZZF está quitada", "ZZF is removed"),
            t("Juegas al MHGU normal. Tus cosas de ZZF están guardadas en tu partida: en el baúl salen como no disponibles. No las vendas y volverán al instalarla.",
              "You are playing normal MHGU. Your ZZF things are kept in your save: the box shows them as unavailable. Do not sell them and they come back when you install it."),
            t("JUGAR", "PLAY"), () -> play(start));
        note.setText(t("Queda un solo archivo pequeño, «mhgu-sdk»: es el guardián de tus cosas.", "One small file is left, \"mhgu-sdk\": it is the keeper of your things."));
        other.setVisibility(View.VISIBLE);
        other.setOnClickListener(v -> menu(
            new String[] {t("Volver a instalar ZZF", "Install ZZF again"), t("Exportar partida completa", "Export whole save"), t("Importar partida guardada", "Import a saved copy"), t("Mis archivos: partida, copias y registros", "My files: save, copies and logs"), t("Borrar también el guardián", "Delete the keeper too")},
            () -> { if (found == null) byHand(mods); else install(found, mods, start); },
            this::keepSave, this::bringSave, () -> showFiles(mods, start),
            () -> ask(t("¿Borrar el guardián?", "Delete the keeper?"),
                t("Solo si tu partida NO tiene nada de ZZF. Si lo tiene, sin este archivo no carga hasta que instales ZZF otra vez.",
                  "Only if your save has NOTHING of ZZF. If it has, it does not load without this file until you install ZZF again."),
                t("Borrar", "Delete"), () -> change(mods, Installer::forget))));
    }

    // ---- the save, with ZZF's gear (the Recomps' "Export save" takes only GU's two files)

    private static final File PORTS = new File(Environment.getExternalStorageDirectory(), "khorne-ports/MHGU");
    private static File khorneCopies() { return new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOCUMENTS), "MHGU/backups"); }

    private String date(File save) { return new SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.ROOT).format(new Date(Installer.when(save))); }
    private void tell(String head, String body) { Look.dress(new AlertDialog.Builder(this).setTitle(head).setMessage(body).setPositiveButton("OK", null).create()); }

    private void keepSave() {
        List<File> from = new ArrayList<>();
        for (File f : lives) if (Installer.isSave(f)) from.add(f);
        boolean old = false;
        if (touched) {
            List<File> theirs = Installer.saves(khorneCopies());
            boolean live = Installer.isSave(PORTS);
            old = !theirs.isEmpty() && (!live || Installer.when(theirs.get(0)) > Installer.when(PORTS));
            if (old) from.add(theirs.get(0)); else if (live) from.add(PORTS);
        }
        if (from.isEmpty()) {
            tell(t("No veo tu partida", "Your save was not found"), touched && played  // moving it now would leave the gear behind
                ? t("MHGU deja una copia completa una vez al día. Dale permiso para usar todos los archivos, ábrelo mañana y vuelve aquí. Todavía no uses «Save folder»: dejaría fuera tu equipo de ZZF.",
                    "MHGU leaves a whole copy once a day. Give it permission to use all files, open it tomorrow and come back here. Do not use \"Save folder\" yet: it would leave your ZZF gear out.")
                : touched ? t("Abre MHGU y ve a engranaje, «System», «Your game», «Save folder», «Use khorne-ports». Después vuelve aquí.",
                "Open MHGU and go to gear, \"System\", \"Your game\", \"Save folder\", \"Use khorne-ports\". Then come back here.")
                : t("Abre el juego, guarda la partida, ciérralo y vuelve aquí.", "Open the game, save, close it and come back here."));
            return;
        }
        StringBuilder done = new StringBuilder(t("Está aquí:\nAlmacenamiento interno > Documents > ZZF-partidas\n", "It is here:\nInternal storage > Documents > ZZF-partidas\n"));
        try {
            for (File f : from) {
                String name = "partida-" + stamp() + (from.size() == 1 ? "" : f == PORTS || old && f == from.get(from.size() - 1) ? "-khorne" : "-original");
                Installer.keep(f, copies(), name);
                done.append("\n").append(name).append(t("\nGuardada en el juego: ", "\nSaved in the game: ")).append(date(f)).append(gear(f)).append("\n");
            }
        } catch (IOException e) { Log.e("ZZF", "keep", e); tell(t("No he podido exportarla", "It could not be exported"), String.valueOf(e.getMessage())); return; }
        if (old) done.append(t("\nMira la fecha: en khorne es la última copia que hizo el juego. Lo que jugaste después no está.",
            "\nLook at the date: with khorne's it is the last copy the game made. What you played later is not in it."));
        tell(t("Partida exportada", "Save exported"), done.toString());
    }

    private String gear(File save) { return Installer.hasGear(save) ? t("\nCon tu equipo de ZZF", "\nWith your ZZF gear") : t("\nSin equipo de ZZF", "\nNo ZZF gear in it"); }

    private void bringSave() {
        List<File> all = touched ? Installer.saves(copies(), khorneCopies()) : Installer.saves(copies());
        if (all.isEmpty()) { tell(t("No hay copias", "There are no copies"), t("Haz una con «Exportar partida completa».", "Make one with \"Export whole save\".")); return; }
        String[] names = new String[all.size()];
        for (int i = 0; i < names.length; i++) {
            File f = all.get(i);
            boolean ours = copies().equals(f.getParentFile());
            names[i] = date(f) + gear(f) + "\n" + (ours ? f.getName() : "MHGU/backups: " + f.getParentFile().getName()) + "\n";
        }
        Look.dress(new AlertDialog.Builder(this).setTitle(t("¿Qué partida quieres?", "Which save do you want?")).setItems(names, (d, i) -> {
            List<File> to = new ArrayList<>(lives);
            if (touched) to.add(PORTS);
            if (to.size() == 1) { bring(all.get(i), to.get(0)); return; }
            String[] games = new String[to.size()];
            for (int k = 0; k < games.length; k++) games[k] = to.get(k) == PORTS ? "MHGU (khorne)" : "MHGU Recomp (original)\n" + to.get(k);
            Look.dress(new AlertDialog.Builder(this).setTitle(t("¿En qué juego?", "In which game?")).setItems(games, (e, k) -> bring(all.get(i), to.get(k)))
                .setNegativeButton(t("Volver", "Back"), null).create());
        }).setNegativeButton(t("Volver", "Back"), null).create());
    }

    private void bring(File copy, File to) {
        ask(t("¿Importar esta partida?", "Import this save?"),
            date(copy) + gear(copy) + t("\n\nCierra el juego del todo antes de seguir. Cambian los tres cazadores. La partida que tienes ahora se guarda antes en otra copia.",
                "\n\nClose the game completely before you go on. All three hunters change. The save you have now is kept in another copy first."),
            t("Importar", "Import"), () -> {
                try {
                    Installer.keep(to, copies(), "partida-" + stamp() + "-antes");
                    Installer.bring(copy, to);
                } catch (IOException e) { Log.e("ZZF", "bring", e); tell(t("No he podido importarla", "It could not be imported"), String.valueOf(e.getMessage())); return; }
                tell(t("Partida importada", "Save imported"), to == PORTS
                    ? t("Falta un paso, solo la primera vez: abre MHGU y ve a engranaje, «System», «Your game», «Save folder», «Use khorne-ports». Si te pregunta, elige la partida de khorne-ports.",
                        "One step is left, only the first time: open MHGU and go to gear, \"System\", \"Your game\", \"Save folder\", \"Use khorne-ports\". If it asks, choose the save in khorne-ports.")
                    : t("Abre el juego y a cazar.", "Open the game and happy hunting."));
            });
    }

    private static File copies() { return new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOCUMENTS), "ZZF-partidas"); }
    private static String stamp() { return new SimpleDateFormat("yyyyMMdd-HHmmss", Locale.ROOT).format(new Date()); }

    private List<File> chosen;  // where the file chosen by hand goes
    private void byHand(List<File> mods) {
        chosen = mods;
        startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), ZIP);
    }

    private void repair(List<File> mods, String start) {
        int mine = ++turn;
        help = null;
        show(t("Un momento…", "One moment…"), t("Compruebo todos los archivos.", "Checking every file."), null, null);
        new Thread(() -> {
            Found found = newest();
            runOnUiThread(() -> {
                if (mine != turn) { if (found != null) found.close(); return; }
                String now = Installer.installed(mods.get(0));
                if (found != null && (found.linked || now == null || !older(found.pack.version, now))) { install(found, mods, start); return; }
                if (found != null) found.close();
                show(t("No puedo repararla ahora", "It cannot be repaired now"), t("Necesito internet, o el archivo «ZZF-Android.zip» en Descargas.", "Internet is needed, or the file \"ZZF-Android.zip\" in Downloads."),
                    t("VOLVER", "BACK"), this::look);
            });
        }).start();
    }

    // ---- the install

    private void install(Found found, List<File> mods, String start) {
        if (busy) return;
        busy = true;
        turn++;
        help = null;
        show(t("Instalando ZZF…", "Installing ZZF…"), t("Empiezo…", "Starting…"), null, null);
        bar.setVisibility(View.VISIBLE);
        bar.start(0);
        note.setText(t("Deja esta pantalla abierta y no abras el juego. Si se corta, vuelve a entrar: sigue donde se quedó.",
                        "Leave this screen open and do not open the game. If it stops, come back: it goes on where it was."));
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        new Thread(() -> {
            Throwable error = null;
            try {
                String when = stamp();
                if (touched && !Installer.waiting(mods.get(0))) Installer.keep(PORTS, copies(), when);
                for (File f : mods) {
                    boolean first = !new File(f, Installer.ZZF).isDirectory();
                    if (!Installer.waiting(f)) Installer.backup(f, copies(), first ? "antes-de-ZZF-" + when : when);
                    Installer.install(found.pack, f, mods, (stage, done, total) -> runOnUiThread(() -> progress(stage, done, total)));
                }
            } catch (Exception | OutOfMemoryError e) {
                Log.e("ZZF", "install", e);
                error = e;
            }
            found.close();
            Throwable problem = error;
            runOnUiThread(() -> {
                busy = false;
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                if (problem != null) failed(problem, mods);
                else {
                    show(t("¡Misión cumplida!", "Quest complete!"), t("ZZF " + found.pack.version + " está instalada. La primera vez el juego tarda más en cargar.",
                        "ZZF " + found.pack.version + " is installed. The first start takes longer."), t("JUGAR", "PLAY"), () -> play(start));
                }
            });
        }).start();
    }

    private void progress(int stage, long done, long total) {
        if (stage == Installer.CHECK) {
            text.setText(t("Preparando la piedra de afilar… reviso tus archivos: ", "Taking the whetstone out… checking your files: ") + done * 100 / total + " %");
            return;
        }
        if (stage == Installer.COPY) {
            bar.set((float) done / total);
            text.setText(t("Copio lo que ya tienes en tu otro MHGU: ", "Copying what your other MHGU already has: ") + done * 100 / total + " %");
            return;
        }
        if (stage == Installer.PLACE) {
            bar.set(1);
            text.setText(t("¡Filo morado! Guardando la hoja: ", "Purple sharpness! Sheathing the blade: ") + done * 100 / total + " %");
            return;
        }
        float part = total == 0 ? 1 : (float) done / total;
        bar.set(part);
        if (total == 0) return;
        String edge = (spanish ? new String[] {"rojo", "naranja", "amarillo", "verde", "azul", "blanco", "morado"}
            : new String[] {"red", "orange", "yellow", "green", "blue", "white", "purple"})[Look.Gauge.level(part)];
        text.setText(t("Afilando… filo " + edge, "Sharpening… " + edge + " sharpness") + "\n"
            + (int) (part * 100) + " %   ·   " + (done >> 20) + t(" de ", " of ") + Math.max(1, total >> 20) + " MB");
    }

    private void failed(Throwable e, List<File> mods) {
        if (e instanceof Installer.Clash) {
            String name = e.getMessage();
            show(t("Otro mod choca con ZZF", "Another mod clashes with ZZF"),
                t("«" + name + "» no funciona junto a ZZF. Puedo apagarlo, sin borrarlo. Ojo: si tu cazador lleva cosas de ese mod, quítaselas antes en el juego y guarda.",
                  "\"" + name + "\" does not work beside ZZF. It can be turned off, not deleted. Careful: if your hunter has gear of that mod, take it off in the game first and save."),
                t("APAGARLO Y SEGUIR", "TURN IT OFF AND GO ON"), () -> change(mods, f -> Installer.turnOff(f, name)));
            return;
        }
        String why;
        if (e instanceof Installer.NoSpace)
            why = t("No hay sitio. Libera unos " + ((((Installer.NoSpace) e).needed >> 20) + 1) + " MB y prueba otra vez.",
                    "Not enough space. Free about " + ((((Installer.NoSpace) e).needed >> 20) + 1) + " MB and try again.");
        else
            why = t("Se ha cortado. Comprueba el wifi y pulsa el botón: sigue donde se quedó. No abras el juego hasta que termine.",
                    "It stopped. Check the Wi-Fi and tap the button: it goes on where it was. Do not open the game until it finishes.");
        show(t("No he podido terminar", "It could not finish"), why, t("PROBAR OTRA VEZ", "TRY AGAIN"), this::look);
        note.setText(t("Detalle: ", "Detail: ") + e.getMessage());
    }

    // ---- the pack

    private static final class Found {
        final Pack pack;
        final boolean linked;
        Found(Pack pack, boolean linked) { this.pack = pack; this.linked = linked; }
        void close() { new Thread(() -> { try { pack.source.close(); } catch (IOException e) { Log.w("ZZF", e); } }).start(); }
    }

    /** The one behind the link; with no link or no connection, the newest ZZF zip in Downloads. */
    private Found newest() {
        String link = link();
        if (!link.isEmpty()) {
            try { return new Found(new Pack(Pack.link(link)), true); }
            catch (IOException | RuntimeException e) { Log.w("ZZF", "link", e); }
        }
        File[] zips = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS).listFiles(
            f -> f.isFile() && f.getName().toLowerCase(Locale.ROOT).matches(".*zzf.*\\.zip"));
        if (zips == null) return null;
        java.util.Arrays.sort(zips, (a, b) -> Long.compare(b.lastModified(), a.lastModified()));
        for (File f : zips) {
            try {
                Pack.Source source = Pack.file(f);
                try { return new Found(new Pack(source), false); }
                catch (IOException | RuntimeException e) { source.close(); throw e; }
            } catch (IOException | RuntimeException e) { Log.w("ZZF", f.getName(), e); }
        }
        return null;
    }

    private String link() { return getPreferences(MODE_PRIVATE).getString("link", ""); }

    /** A page's button opens zzf://conectar?enlace=<link>: from then on the app looks there by itself. */
    @Override protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        Uri uri = intent.getData();
        if (uri != null && "zzf".equals(uri.getScheme())) connect(uri.getQueryParameter("enlace"));
    }

    private void connect(String text) {
        String link = text == null ? "" : text.trim();
        String host = Uri.parse(link).getHost();
        if (host == null || !(link.startsWith("https://") || TEST && link.startsWith("http://"))) {
            Look.dress(new AlertDialog.Builder(this).setMessage(t("No hay un enlace copiado. Copia el enlace de «ZZF-Android.zip» y prueba otra vez.",
                "No link is copied. Copy the link of \"ZZF-Android.zip\" and try again.")).setPositiveButton("OK", null).create());
            return;
        }
        ask(t("¿Conectar con este enlace?", "Connect to this link?"),
            t("La app bajará ZZF de «" + host + "» y mirará ahí si hay versiones nuevas.\n\nAcepta solo si el enlace te lo ha dado alguien de confianza.",
              "The app will get ZZF from \"" + host + "\" and look there for new versions.\n\nAccept only if someone you trust gave you the link."),
            t("Conectar", "Connect"), () -> {
                getPreferences(MODE_PRIVATE).edit().putString("link", link).apply();
                if (!busy) look();
            });
    }

    private void paste() {
        android.content.ClipData clip = ((android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).getPrimaryClip();
        connect(clip == null || clip.getItemCount() == 0 ? "" : String.valueOf(clip.getItemAt(0).coerceToText(this)));
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        if (request != ZIP || result != RESULT_OK || data == null || data.getData() == null || chosen == null) return;
        Uri uri = data.getData();
        List<File> mods = chosen;
        String start = has(TOUCH) ? TOUCH : ORIGINAL;
        try {
            android.os.ParcelFileDescriptor fd = getContentResolver().openFileDescriptor(uri, "r");
            if (fd == null) throw new IOException("no file");
            java.nio.channels.FileChannel in = new android.os.ParcelFileDescriptor.AutoCloseInputStream(fd).getChannel();
            install(new Found(new Pack(new Pack.Source() {
                @Override public long size() throws IOException { return in.size(); }
                @Override public byte[] read(long at, int count) throws IOException {
                    java.nio.ByteBuffer b = java.nio.ByteBuffer.allocate(count);
                    while (b.hasRemaining()) if (in.read(b, at + b.position()) < 0) throw new IOException("cut short");
                    return b.array();
                }
                @Override public void close() throws IOException { in.close(); }
            }), false), mods, start);
        } catch (IOException | RuntimeException e) {
            Log.w("ZZF", "chosen", e);
            Look.dress(new AlertDialog.Builder(this).setMessage(t("Ese archivo no es el de ZZF para Android, o se descargó a medias.",
                "That file is not ZZF for Android, or its download was cut short.")).setPositiveButton("OK", null).create());
        }
    }

    // ---- the phone

    private final class Games {
        final List<File> touch = new ArrayList<>(), original = new ArrayList<>();

        void find(File dir, int depth) {
            if (new File(dir, "mhgurecomp.ini").isFile()) original.add(new File(dir, "mods"));
            if (new File(dir, "exefs/main").isFile() && new File(dir, "romfs/nativeNX").isDirectory()) touch.add(new File(dir, "mods"));
            File mods = new File(dir, "mods");
            if (original.contains(mods) || touch.contains(mods)) return;
            File[] inside = depth == 0 ? null : dir.listFiles(File::isDirectory);
            if (inside == null) return;
            for (File f : inside) if (!f.getName().startsWith(".") && !(depth == 4 && f.getName().equals("Android"))) find(f, depth - 1);
        }
    }

    private List<File> roots() {
        List<File> out = new ArrayList<>();
        for (File f : getExternalFilesDirs(null)) {  // the phone's own storage, then each SD card
            int cut = f == null ? -1 : f.getPath().indexOf("/Android/data/");
            if (cut > 0) out.add(new File(f.getPath().substring(0, cut)));
        }
        return out;
    }

    private boolean allowed() {
        return Build.VERSION.SDK_INT >= 30 ? Environment.isExternalStorageManager()
            : checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) == PackageManager.PERMISSION_GRANTED;
    }

    private void ask() {
        if (Build.VERSION.SDK_INT < 30) { requestPermissions(new String[] {Manifest.permission.WRITE_EXTERNAL_STORAGE}, 1); return; }
        try { startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, Uri.parse("package:" + getPackageName()))); }
        catch (RuntimeException e) { startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)); }
    }

    private boolean has(String app) { return getPackageManager().getLaunchIntentForPackage(app) != null; }
    private void play(String app) {
        Intent i = getPackageManager().getLaunchIntentForPackage(app);
        if (i != null) startActivity(i); else look();
    }
    private void open(String page) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(page))); }
        catch (RuntimeException e) { Log.w("ZZF", e); }
    }

    // ---- looks

    private void show(String head, String body, String action, Runnable run) {
        title.setText(head);
        text.setText(body);
        note.setText("");
        said.scrollTo(0, 0);
        android.text.SpannableString both = new android.text.SpannableString("ES  |  EN");
        both.setSpan(new android.text.style.ForegroundColorSpan(Look.LIGHT_GOLD), spanish ? 0 : 7, spanish ? 2 : 9, 0);
        both.setSpan(new android.text.style.StyleSpan(Typeface.BOLD), spanish ? 0 : 7, spanish ? 2 : 9, 0);
        language.setText(both);
        language.setContentDescription(spanish ? "Change to English" : "Cambiar a español");
        language.setVisibility(busy ? View.INVISIBLE : View.VISIBLE);  // in the middle of an install the screen stays
        bar.setVisibility(View.INVISIBLE);
        other.setVisibility(help == null ? View.INVISIBLE : View.VISIBLE);
        other.setOnClickListener(v -> { if (help != null) help.run(); });
        other.setText(t("Opciones y ayuda", "Options and help"));
        main.setVisibility(action == null ? View.INVISIBLE : View.VISIBLE);
        main.setText(action);
        main.setOnClickListener(run == null ? null : v -> run.run());
    }
    private TextView label(int size, int color) {
        TextView v = new TextView(this);
        v.setTextSize(size);
        v.setTextColor(color);
        v.setLineSpacing(0, 1.15f);
        v.setBreakStrategy(android.text.Layout.BREAK_STRATEGY_HIGH_QUALITY);
        v.setShadowLayer(px(3), 0, px(1), 0xcc000000);
        return v;
    }
    private LinearLayout.LayoutParams line(int above) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        p.topMargin = px(above);
        p.gravity = Gravity.CENTER_HORIZONTAL;
        return p;
    }
    private int px(int dp) { return Math.round(dp * getResources().getDisplayMetrics().density); }
}
