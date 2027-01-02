"""Build ZZF's Android app and its pack.

usage: python build_android.py app <output.apk> <version> <keystore> [--test]
       python build_android.py pack <an installed MHGU-ZZF folder> <output.zip>

The app needs the Android SDK (ANDROID_HOME) and a JDK 17; the keystore's password is read
from ZZF_KEY_PASSWORD. It holds no game data. The pack does: it is the mod folder as
INSTALL-ZZF.bat leaves it, the player's own files included, so it is only for that player.
--test lets the app read a pack from a plain http link.
"""

import argparse
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "android"
ART = ROOT / "assets" / "branding"
MIN_SDK, TARGET_SDK = 28, 34
FOLDER = "MHGU-ZZF"
TIME = (2027, 1, 1, 0, 0, 0)  # the same files always make the same zip


def version_code(version: str) -> int:
    """1.2.3 -> 10203: Android only updates an app to a higher one."""
    major, minor, patch = (int(part) for part in version.split("."))
    return major * 10000 + minor * 100 + patch


def newest(folder: Path) -> Path:
    found = [p for p in folder.iterdir() if p.is_dir()]
    if not found:
        raise SystemExit(f"nothing installed in {folder}")
    return max(found, key=lambda p: [int(n) for n in p.name.split("-")[-1].split(".")])


def run(*command: object) -> None:
    subprocess.run([str(part) for part in command], check=True)


def build_app(out: Path, version: str, keystore: Path, test: bool) -> None:
    sdk = Path(os.environ["ANDROID_HOME"])
    tools, platform = newest(sdk / "build-tools"), newest(sdk / "platforms") / "android.jar"
    java = Path(os.environ["JAVA_HOME"]) / "bin"
    exe, bat = (".exe", ".bat") if os.name == "nt" else ("", "")
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        manifest = work / "AndroidManifest.xml"
        text = (APP / "AndroidManifest.xml").read_text(encoding="utf-8")
        if test:
            text = text.replace(
                "<application ", '<application android:usesCleartextTraffic="true" '
            )
        manifest.write_text(text, encoding="utf-8")
        res, src, classes = work / "res", work / "src", work / "classes"
        for folder in (res / "drawable-nodpi", src, classes):
            folder.mkdir(parents=True)
        for name_in_app, picture in (("logo", "logo"), ("hunt", "title-background")):
            (res / "drawable-nodpi" / f"{name_in_app}.png").write_bytes(
                (ART / f"{picture}.png").read_bytes()
            )
        (res / "drawable-nodpi" / "icon.png").write_bytes((APP / "icon.png").read_bytes())
        run(tools / f"aapt2{exe}", "compile", "--dir", res, "-o", work / "res.zip")
        bare = work / "bare.apk"
        run(
            *(tools / f"aapt2{exe}", "link", "-o", bare, "-I", platform, "--manifest", manifest),
            *("--min-sdk-version", MIN_SDK, "--target-sdk-version", TARGET_SDK),
            *("--version-code", version_code(version), "--version-name", version, work / "res.zip"),
        )
        for source in (APP / "src").rglob("*.java"):
            code = source.read_text(encoding="utf-8")
            if test:
                code = code.replace("TEST = false", "TEST = true")
            (src / source.name).write_text(code, encoding="utf-8")
        run(
            *(java / f"javac{exe}", "--release", "11", "-encoding", "UTF-8", "-cp", platform),
            *("-Xlint:-options", "-d", classes, *sorted(src.iterdir())),
        )
        run(
            *(tools / f"d8{bat}", "--release", "--min-api", MIN_SDK, "--lib", platform),
            *("--output", work, *sorted(classes.rglob("*.class"))),
        )
        with zipfile.ZipFile(bare, "a", zipfile.ZIP_DEFLATED) as apk:
            apk.write(work / "classes.dex", "classes.dex")
        run(tools / f"zipalign{exe}", "-f", "4", bare, work / "aligned.apk")
        run(
            *(tools / f"apksigner{bat}", "sign", "--ks", keystore),
            *("--ks-pass", "env:ZZF_KEY_PASSWORD", "--out", out, work / "aligned.apk"),
        )
    Path(f"{out}.idsig").unlink(missing_ok=True)


def build_pack(mod: Path, out: Path) -> int:
    for needed in ("version.txt", "romfs/nativeNX/plugins/zzf.nro"):
        if not (mod / needed).is_file():
            raise SystemExit(f"{mod} is not an installed ZZF: {needed} is missing")
    files = sorted(p for p in mod.rglob("*") if p.is_file())
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as pack:
        for path in files:
            info = zipfile.ZipInfo(f"{FOLDER}/{path.relative_to(mod).as_posix()}", TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            pack.writestr(info, path.read_bytes())
    return len(files)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    jobs = parser.add_subparsers(dest="job", required=True)
    app = jobs.add_parser("app")
    app.add_argument("out", type=Path)
    app.add_argument("version")
    app.add_argument("keystore", type=Path)
    app.add_argument("--test", action="store_true")
    pack = jobs.add_parser("pack")
    pack.add_argument("mod", type=Path)
    pack.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.job == "app":
        build_app(args.out, args.version, args.keystore, args.test)
    else:
        print(build_pack(args.mod, args.out), "files")


if __name__ == "__main__":
    main()
