"""make-player-files.ps1 with a stand-in converter: what it checks, copies and leaves alone."""

import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from test_installer import ROOT, SHELL, shell, snapshot

pytestmark = pytest.mark.skipif(
    SHELL is None or sys.platform != "win32", reason="Windows PowerShell only"
)
ARC = "romfs/nativeNX/arc/frontier/"
# Writes two files that hold the word in made.txt, as many as the list of axes names
STAND_IN = """
using System.IO;
class P { static void Main(string[] a) {
    Directory.CreateDirectory(a[2]);
    string word = File.ReadAllText(Path.Combine(a[0], "made.txt"));
    File.WriteAllText(Path.Combine(a[2], "one.arc"), word);
    if (word != "short") File.WriteAllText(Path.Combine(a[2], "two.arc"), word);
} }
"""


@pytest.fixture(scope="module")
def stand_in(tmp_path_factory: pytest.TempPathFactory) -> Path:
    exe = tmp_path_factory.mktemp("stand-in") / "zzf-convert.exe"
    exe.with_suffix(".cs").write_text(STAND_IN, encoding="ascii")
    csc = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")  # part of Windows
    subprocess.run([str(csc), "/nologo", f"/out:{exe}", str(exe.with_suffix(".cs"))], check=True)
    return exe


def setup(tmp: Path, exe: Path, word: str) -> tuple[Path, Path]:
    """An extracted release whose converter writes ``word``, and a Recomp folder with a game."""
    top = tmp / "zzf [zip]"
    for folder in ("zzf-files", "converter/axes"):
        (top / folder).mkdir(parents=True)
    shutil.copy(ROOT / "installer" / "make-player-files.ps1", top / "zzf-files")
    good = hashlib.sha256(b"good").hexdigest()
    (top / "zzf-files/player-files.sha256").write_text(
        "".join(f"{good}  {ARC}{name}.arc\n" for name in ("one", "two")), encoding="ascii"
    )
    shutil.copy(exe, top / "converter")
    (top / "converter/zzf-maps.exe").touch()
    (top / "converter/axes/axes.json").write_text("[{}, {}]", encoding="ascii")
    (top / "converter/axes/made.txt").write_text(word, encoding="ascii")
    recomp = tmp / "recomp"
    (recomp / "data/romfs/nativeNX/arc").mkdir(parents=True)
    return top, recomp


def run(top: Path, recomp: Path, *more: str) -> tuple[int, str]:
    script = top / "zzf-files" / "make-player-files.ps1"
    return shell(script, "-RecompDir", str(recomp), *more)


def test_makes_the_files_and_checks_them(tmp_path: Path, stand_in: Path) -> None:
    top, recomp = setup(tmp_path, stand_in, "good")
    code, out = run(top, recomp)
    assert code == 0
    assert "2 of them checked" in out
    assert snapshot(top / "player-files") == {f"{ARC}{n}.arc": b"good" for n in ("one", "two")}


def test_expects_every_map_file_of_the_list() -> None:
    listed = (ROOT / "installer/player-files.sha256").read_text(encoding="ascii").splitlines()
    # the siege's own tunes, m80a00d_b.opus and the like, are not made by the tool
    made = re.compile(r"/(stage/(mapUI/|map_com/)?|bgm/map/)m(7[0-4]|77|78|79|80)(?!.*d_[abc]\.)")
    maps = [line for line in listed if not line.startswith("#") and made.search(line)]
    script = (ROOT / "installer/make-player-files.ps1").read_text(encoding="utf-8")
    assert f"$expected += {len(maps)} }}" in script


def test_never_replaces_a_good_file_with_a_wrong_one(tmp_path: Path, stand_in: Path) -> None:
    top, recomp = setup(tmp_path, stand_in, "odd")
    one = top / "player-files" / ARC / "one.arc"
    one.parent.mkdir(parents=True)
    one.write_bytes(b"good")
    code, out = run(top, recomp)
    assert code == 0
    assert "NOTE" in out
    assert "yours stay" in out
    assert snapshot(one.parent) == {"one.arc": b"good", "two.arc": b"odd"}


@pytest.mark.parametrize(
    "case", ["no game", "no drive", "no Frontier", "no converter", "converter fails", "short"]
)
def test_stops_and_leaves_the_player_files_alone(tmp_path: Path, stand_in: Path, case: str) -> None:
    top, recomp = setup(tmp_path, stand_in, "short")
    old = top / "player-files" / ARC / "one.arc"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"old")
    more = []
    if case == "no game":
        shutil.rmtree(recomp / "data")
    elif case == "no drive":
        recomp = Path("B:/nothing")
    elif case == "no Frontier":
        more = ["-Frontier", str(tmp_path / "nothing")]
    elif case == "no converter":
        (top / "converter/zzf-maps.exe").unlink()
    elif case == "converter fails":
        (top / "converter/axes/made.txt").unlink()
    before = snapshot(top)
    code, out = run(top, recomp, *more)
    assert code == 1
    assert "PARADO" in out
    assert snapshot(top) == before
