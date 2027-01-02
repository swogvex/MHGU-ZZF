"""The Android app's installer, run on a PC, and its builder."""

import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest
from build_android import build_pack, version_code

ANDROID = Path(__file__).resolve().parent.parent / "android"


@pytest.mark.skipif(shutil.which("javac") is None, reason="needs a JDK")
def test_the_app_installs_updates_and_repairs(tmp_path: Path) -> None:
    code = ANDROID / "src" / "io" / "github" / "swogvex" / "zzf"
    sources = [code / "Pack.java", code / "Installer.java", ANDROID / "test" / "SelfTest.java"]
    subprocess.run(["javac", "-encoding", "UTF-8", "-d", tmp_path, *sources], check=True)
    command = ["java", "-ea", "-cp", str(tmp_path), "io.github.swogvex.zzf.SelfTest"]
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    assert done.stdout.strip() == "ok", done.stderr


def test_the_pack_holds_the_installed_mod(tmp_path: Path) -> None:
    mod = tmp_path / "MHGU-ZZF"
    plugin = mod / "romfs" / "nativeNX" / "plugins" / "zzf.nro"
    plugin.parent.mkdir(parents=True)
    plugin.write_bytes(b"x")
    with pytest.raises(SystemExit):
        build_pack(mod, tmp_path / "pack.zip")
    (mod / "version.txt").write_text("1.0", encoding="utf-8")
    build_pack(mod, tmp_path / "pack.zip")
    with zipfile.ZipFile(tmp_path / "pack.zip") as pack:
        names = ["MHGU-ZZF/romfs/nativeNX/plugins/zzf.nro", "MHGU-ZZF/version.txt"]
        assert pack.namelist() == names


def test_a_later_version_has_a_higher_code() -> None:
    assert version_code("1.0.0") < version_code("1.0.1") < version_code("1.2.0")
