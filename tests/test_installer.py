"""The installer, updater and uninstaller scripts on a fake Recomp folder with fake player files."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from collections.abc import Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest

ROOT = Path(__file__).resolve().parent.parent
SHELL = shutil.which("pwsh") or shutil.which("powershell")
pytestmark = pytest.mark.skipif(SHELL is None, reason="no PowerShell")
PLUGINS = "romfs/nativeNX/plugins"


def setup(tmp: Path) -> tuple[Path, Path]:
    """An extracted release with its player files, and a Recomp folder with older mods."""
    rel = tmp / "release"
    files = rel / "zzf-files"
    (files / "MHGU-ZZF" / PLUGINS).mkdir(parents=True)
    (files / "MHGU-ZZF" / PLUGINS / "zzf.nro").write_bytes(b"new zzf")
    (files / "MHGU-ZZF" / "version.txt").write_bytes(b"0.5.0\n")
    (files / "MHGU-ZZF" / PLUGINS / "mhgu-sdk.nro").write_bytes(b"sdk")
    for name in ("update-zzf.ps1", "uninstall-zzf.ps1"):
        shutil.copy(ROOT / "installer" / name, files / "MHGU-ZZF")
    for name in ("install-zzf.ps1", "UPDATE-ZZF.bat", "UNINSTALL-ZZF.bat"):
        shutil.copy(ROOT / "installer" / name, files)
    names = (f"{PLUGINS}/tonfa.nro", "romfs/nativeNX/arc/frontier/tonfa.arc")
    for name in names:
        file = rel / "player-files" / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(name.encode())
    lines = [f"{hashlib.sha256(n.encode()).hexdigest()}  {n}\n" for n in names]
    (files / "player-files.sha256").write_text("".join(lines), encoding="ascii")
    recomp = tmp / "recomp"
    for mod in ("MHGU-ZZF", "Magnet-Spike"):
        (recomp / "mods" / mod).mkdir(parents=True)
        (recomp / "mods" / mod / "old.txt").write_bytes(b"old")
    (recomp / "mhgurecomp.exe").write_bytes(b"")
    (recomp / "mods" / "load_order.txt").write_bytes(
        "Cañón\nMagnet-Spike\n# off: MHGU-ZZF\n".encode()
    )
    return rel, recomp


def run(rel: Path, recomp: Path, *more: str) -> tuple[int, str]:
    return shell(rel / "zzf-files" / "install-zzf.ps1", "-RecompDir", str(recomp), *more)


def shell(script: Path, *more: str) -> tuple[int, str]:
    args = [str(SHELL), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), *more]
    done = subprocess.run(
        args, stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=120
    )
    out = done.stdout.decode(errors="replace")
    print(out)  # pytest shows it when a test fails
    return done.returncode, out


def snapshot(folder: Path) -> dict[str, bytes]:
    files = (p for p in folder.rglob("*") if p.is_file())
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in files}


def test_installs_one_mod_and_keeps_backups(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    (recomp / "mods" / "load_order.txt").chmod(0o444)
    code, out = run(rel, recomp, "-Yes")
    assert code == 0
    assert "NOTE" not in out
    mods = recomp / "mods"
    assert (mods / "MHGU-ZZF" / PLUGINS / "zzf.nro").read_bytes() == b"new zzf"
    assert (mods / "MHGU-ZZF" / PLUGINS / "tonfa.nro").exists()
    assert (mods / "MHGU-ZZF/romfs/nativeNX/arc/frontier/tonfa.arc").exists()
    assert not (mods / "MHGU-ZZF" / "old.txt").exists()
    assert not (mods / "Magnet-Spike").exists()
    assert (mods / "load_order.txt").read_bytes() == "Cañón\nMHGU-ZZF\n".encode()
    assert sorted(p.name for p in mods.iterdir()) == ["MHGU-ZZF", "load_order.txt"]
    (backup,) = (recomp / "zzf-backups").iterdir()
    assert sorted(p.name for p in backup.iterdir()) == [
        "MHGU-ZZF",
        "Magnet-Spike",
        "load_order.txt",
    ]


def test_lists_the_other_mods_when_there_was_no_load_order(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    mods = recomp / "mods"
    (mods / "load_order.txt").unlink()
    (mods / "Other").mkdir()
    (mods / "_MHGU Definitive Edition").mkdir()  # turned off: it must stay off
    assert run(rel, recomp, "-Yes")[0] == 0
    assert (mods / "load_order.txt").read_bytes() == b"Other\nMHGU-ZZF\n"


def test_asks_before_taking_the_old_magnet_spike_out(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    before = snapshot(recomp)
    assert run(rel, recomp)[0] == 1
    assert snapshot(recomp) == before


def test_says_when_a_player_file_is_another_version(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    (rel / "player-files" / PLUGINS / "tonfa.nro").write_bytes(b"other version")
    code, out = run(rel, recomp, "-Yes")
    assert code == 0
    assert "NOTE" in out
    assert "tonfa.nro" in out


@pytest.mark.parametrize("case", ["missing file", "Definitive Edition 6.0.1", "inside mods"])
def test_refuses_and_changes_nothing(tmp_path: Path, case: str) -> None:
    rel, recomp = setup(tmp_path)
    if case == "missing file":
        (rel / "player-files" / PLUGINS / "tonfa.nro").unlink()
    elif case == "Definitive Edition 6.0.1":
        (recomp / "mods" / f"MHGU {case}").mkdir()
    else:
        rel = Path(shutil.copytree(rel, recomp / "mods" / "zzf-zip"))
    before = snapshot(recomp)
    assert run(rel, recomp, "-Yes")[0] == 1
    assert snapshot(recomp) == before


def test_puts_everything_back_when_a_step_fails(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    order = recomp / "mods" / "load_order.txt"
    order.unlink()
    order.mkdir()  # reading it fails after the mod was installed
    before = snapshot(recomp)
    assert run(rel, recomp, "-Yes")[0] == 1
    assert snapshot(recomp) == before


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows locks open files")
def test_a_file_in_use_loses_nothing(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    before = snapshot(recomp)
    with (recomp / "mods/MHGU-ZZF/romfs/nativeNX/arc/frontier/tonfa.arc").open("rb"):
        assert run(rel, recomp, "-Yes")[0] == 1
    assert snapshot(recomp) == before
    assert run(rel, recomp, "-Yes")[0] == 0


TONFA = "romfs/nativeNX/arc/frontier/tonfa.arc"


@pytest.mark.parametrize(
    ("name", "content"),
    [
        (TONFA, b""),
        (TONFA, b"ARC\0\x11\0\1\0" + bytes(4)),
        (TONFA, b"AR"),
        (f"{PLUGINS}/tonfa.nro", bytes(16) + b"NRO0" + bytes(4) + b"\xff\0\0\0"),
    ],
)
def test_refuses_a_damaged_player_file(tmp_path: Path, name: str, content: bytes) -> None:
    rel, recomp = setup(tmp_path)
    (rel / "player-files" / name).write_bytes(content)
    before = snapshot(recomp)
    code, out = run(rel, recomp, "-Yes")
    assert code == 1
    assert "damaged" in out
    assert snapshot(recomp) == before


def test_an_update_asks_for_the_player_files_that_changed(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    table = rel / "zzf-files" / "player-files.sha256"
    old = hashlib.sha256(f"{PLUGINS}/tonfa.nro".encode()).hexdigest()
    newer = hashlib.sha256(b"newer").hexdigest()
    table.write_text(table.read_text(encoding="ascii").replace(old, newer), encoding="ascii")
    shutil.rmtree(rel / "player-files")
    before = snapshot(recomp)
    code, out = run(rel, recomp, "-Yes")
    assert code == 1
    assert "tonfa.nro" in out
    assert snapshot(recomp) == before
    file = rel / "player-files" / PLUGINS / "tonfa.nro"
    file.parent.mkdir(parents=True)
    file.write_bytes(b"newer")
    assert run(rel, recomp, "-Yes")[0] == 0
    assert (recomp / "mods/MHGU-ZZF" / PLUGINS / "tonfa.nro").read_bytes() == b"newer"


def test_an_old_player_files_folder_is_refused_and_listed_with_the_missing(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    table = rel / "zzf-files" / "player-files.sha256"
    old = hashlib.sha256(b"0.5.0").hexdigest()
    with table.open("a", encoding="ascii") as file:
        file.write(f"#old {old}  {PLUGINS}/tonfa.nro\n")
    (rel / "player-files" / PLUGINS / "tonfa.nro").write_bytes(b"0.5.0")
    arc = rel / "player-files/romfs/nativeNX/arc/frontier/tonfa.arc"
    content = arc.read_bytes()
    arc.unlink()
    before = snapshot(recomp)
    code, out = run(rel, recomp, "-Yes")
    assert code == 1
    assert "tonfa.nro (old" in out
    assert "tonfa.arc (missing" in out
    arc.write_bytes(content)
    assert run(rel, recomp, "-Yes")[0] == 1
    assert snapshot(recomp) == before


def test_an_update_keeps_the_player_files_already_installed(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    installed = snapshot(recomp / "mods")
    assert (recomp / "UPDATE-ZZF.bat").exists()
    shutil.rmtree(rel / "player-files")
    assert run(rel, recomp, "-Yes")[0] == 0
    assert snapshot(recomp / "mods") == installed


@pytest.fixture
def github(tmp_path: Path) -> Iterator[str]:
    """What the updater asks GitHub, from a local folder: version 0.6.0 of the release."""
    (tmp_path / "web").mkdir()
    handler = partial(SimpleHTTPRequestHandler, directory=str(tmp_path / "web"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{server.server_port}"
        server.shutdown()


def publish(tmp: Path, rel: Path, url: str, version: str, digest: str = "") -> None:
    (rel / "zzf-files" / "MHGU-ZZF" / "version.txt").write_text(version, encoding="ascii")
    (rel / "zzf-files" / "MHGU-ZZF" / PLUGINS / "zzf.nro").write_bytes(b"newer zzf")
    name = f"MHGU-ZZF-{version}.zip"
    with zipfile.ZipFile(tmp / "web" / name, "w") as z:
        for path, data in snapshot(rel).items():
            if not path.startswith("player-files/"):
                z.writestr(path, data)
    digest = digest or hashlib.sha256((tmp / "web" / name).read_bytes()).hexdigest()
    asset = {"name": name, "digest": f"sha256:{digest}", "browser_download_url": f"{url}/{name}"}
    release = {"tag_name": f"v{version}", "assets": [asset]}
    (tmp / "web" / "latest.json").write_text(json.dumps(release), encoding="utf-8")


def test_updater_installs_the_new_version_and_touches_nothing_else(
    tmp_path: Path, github: str
) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    (recomp / "save_0").mkdir()
    (recomp / "save_0" / "system").write_bytes(b"save")
    publish(tmp_path, rel, github, "0.6.0")
    mod = recomp / "mods" / "MHGU-ZZF"
    code, out = shell(mod / "update-zzf.ps1", "-Api", f"{github}/latest.json")
    assert code == 0, out
    assert (mod / PLUGINS / "zzf.nro").read_bytes() == b"newer zzf"
    assert (mod / PLUGINS / "tonfa.nro").exists()
    assert (recomp / "save_0" / "system").read_bytes() == b"save"
    before = snapshot(recomp)
    code, out = shell(mod / "update-zzf.ps1", "-Api", f"{github}/latest.json")
    assert code == 0
    assert "up to date" in out
    assert snapshot(recomp) == before


@pytest.mark.parametrize(
    ("order", "code"),
    [
        ("_MHGU Definitive Edition\n", 1),
        ("Other\n", 0),
        ("# Written by the Mods tab\nOther\n", 1),
        ("# Written by the Mods tab\n# off: _MHGU Definitive Edition\n", 0),
    ],
)
def test_knows_when_an_underscore_folder_is_on(tmp_path: Path, order: str, code: int) -> None:
    rel, recomp = setup(tmp_path)
    (recomp / "mods" / "_MHGU Definitive Edition").mkdir()
    (recomp / "mods" / "load_order.txt").write_bytes(order.encode())
    assert run(rel, recomp, "-Yes")[0] == code


def test_takes_out_a_renamed_magnet_spike(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    mods = recomp / "mods"
    (mods / "Magnet-Spike").rename(mods / "Magnet-Spike-v0.5.2")
    (mods / "load_order.txt").write_bytes(b"Magnet-Spike-v0.5.2\nOther\n")
    assert run(rel, recomp)[0] == 1
    assert run(rel, recomp, "-Yes")[0] == 0
    assert (mods / "load_order.txt").read_bytes() == b"Other\nMHGU-ZZF\n"
    assert not (mods / "Magnet-Spike-v0.5.2").exists()


def test_an_install_cut_short_finds_its_files_in_the_backup(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    installed = snapshot(recomp / "mods")
    shutil.rmtree(rel / "player-files")
    cut = recomp / "zzf-backups" / "29991231-235959"
    cut.mkdir()
    (recomp / "mods" / "MHGU-ZZF").rename(cut / "MHGU-ZZF")
    assert run(rel, recomp, "-Yes")[0] == 0
    assert snapshot(recomp / "mods") == installed


def test_an_old_player_files_folder_never_replaces_the_right_file(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    (rel / "player-files" / PLUGINS / "tonfa.nro").write_bytes(b"old version")
    before = (recomp / "mods" / "MHGU-ZZF" / PLUGINS / "tonfa.nro").read_bytes()
    code, out = run(rel, recomp, "-Yes")
    assert code == 0
    assert "NOTE" not in out
    assert (recomp / "mods" / "MHGU-ZZF" / PLUGINS / "tonfa.nro").read_bytes() == before


def test_updater_refuses_a_damaged_download(tmp_path: Path, github: str) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    publish(tmp_path, rel, github, "0.6.0", digest="0" * 64)
    before = snapshot(recomp)
    script = recomp / "mods" / "MHGU-ZZF" / "update-zzf.ps1"
    code, out = shell(script, "-Api", f"{github}/latest.json")
    assert code == 1
    assert "damaged" in out
    assert snapshot(recomp) == before


def test_list_names_only_files_inside_the_mod() -> None:
    lines = (ROOT / "installer" / "player-files.sha256").read_text(encoding="ascii").splitlines()
    old = [line.removeprefix("#old ") for line in lines if line.startswith("#old ")]
    lines = [line for line in lines if not line.startswith("#old ")]
    assert not set(old) & set(lines)
    assert {line[66:] for line in old} <= {line[66:] for line in lines}
    names = [line[66:] for line in lines]
    assert len(names) == len(set(names)) > 0
    for line, name in zip(lines, names, strict=True):
        assert re.fullmatch(r"[0-9a-f]{64}  ", line[:66])
        assert name.startswith("romfs/nativeNX/")
        assert ".." not in name


BACK_BLAST = (
    "e584103c e59d005c ebffeca2 e3100001 0aff85e4 e59d205c"
    " e3000fec e19200b0 e0400001 e2800902 e6ff0070 eaff825a"
)


def test_changes_the_accel_axe_once(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    before = bytes(0x28000)
    after = bytearray(before)
    for offset, word in {
        0x2DD0: 0xEEB21A08,  # vmov s2, #12
        0x2D34: 0xEEB21A00,  # 8
        0x2DC8: 0xEEB31A04,  # 20
        0x2D70: 0xEEB21A0E,  # 15
        0x3FE0: 0xEEB31A06,  # 22
        0x167A4: 0xEEB42A00,  # vmov s4, #0.125
        0x41F4: 0xEA007DA1,  # b 0x23880
        **{0x23880 + 4 * i: int(word, 16) for i, word in enumerate(BACK_BLAST.split())},
    }.items():
        after[offset : offset + 4] = word.to_bytes(4, "little")
    old, new = (hashlib.sha256(b).hexdigest() for b in (before, after))
    script = rel / "zzf-files" / "install-zzf.ps1"
    beta = after[:0x41F4] + bytes(4) + after[0x41F8:0x23880] + bytes(len(after) - 0x23880)
    text = re.sub(r"(AXE_FROM = ')\w+", rf"\g<1>{old}", script.read_text(encoding="utf-8"))
    text = re.sub(r"(AXE_BETA = ')\w+", rf"\g<1>{hashlib.sha256(beta).hexdigest()}", text)
    script.write_text(re.sub(r"(AXE_TO = ')\w+", rf"\g<1>{new}", text), encoding="utf-8")
    axe = f"{PLUGINS}/accel_axe.nro"
    (rel / "player-files" / axe).write_bytes(before)
    (rel / "player-files" / axe).chmod(0o444)  # as copied from a disc
    with (rel / "zzf-files" / "player-files.sha256").open("a", encoding="ascii") as table:
        table.write(f"{old}  {axe}\n")
    assert run(rel, recomp, "-Yes")[0] == 0
    assert (recomp / "mods" / "MHGU-ZZF" / axe).read_bytes() == after
    assert (rel / "player-files" / axe).read_bytes() == before
    (rel / "player-files" / axe).chmod(0o644)
    shutil.rmtree(rel / "player-files")  # an update takes the changed one from the installed ZZF
    code, out = run(rel, recomp, "-Yes")
    assert (code, "NOTE" in out) == (0, False)
    assert (recomp / "mods" / "MHGU-ZZF" / axe).read_bytes() == after
    shutil.rmtree(recomp / "zzf-backups")  # a test copy of 0.7.0, with no other axe to take
    (recomp / "mods" / "MHGU-ZZF" / axe).write_bytes(beta)
    code, out = run(rel, recomp, "-Yes")
    assert (code, "NOTE" in out) == (0, False)
    assert (recomp / "mods" / "MHGU-ZZF" / axe).read_bytes() == after


def test_the_list_has_the_accel_axe_the_installer_changes() -> None:
    script = (ROOT / "installer" / "install-zzf.ps1").read_text(encoding="utf-8")
    values = dict(re.findall(r"\$(AXE\w*) = '([^']+)'", script))
    table = (ROOT / "installer" / "player-files.sha256").read_text(encoding="ascii")
    assert f"{values['AXE_FROM']}  {values['AXE']}\n" in table


def test_uninstalls_and_installs_again_with_nothing_lost(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    (recomp / "save_0").mkdir()
    (recomp / "save_0" / "system").write_bytes(b"save")
    mods = recomp / "mods"
    installed = snapshot(mods)
    shutil.rmtree(rel / "player-files")  # the second install takes them from the backup
    code, out = shell(mods / "MHGU-ZZF" / "uninstall-zzf.ps1")
    assert code == 0, out
    assert snapshot(mods) == {
        f"MHGU-ZZF/{PLUGINS}/mhgu-sdk.nro": b"sdk",
        "load_order.txt": installed["load_order.txt"],
    }
    assert not list(recomp.glob("*.bat"))
    assert (recomp / "save_0" / "system").read_bytes() == b"save"
    code, out = run(rel, recomp)
    assert code == 0, out
    assert snapshot(mods) == installed
    assert (recomp / "UNINSTALL-ZZF.bat").exists()


def test_uninstaller_changes_nothing_when_it_fails(tmp_path: Path) -> None:
    rel, recomp = setup(tmp_path)
    assert run(rel, recomp, "-Yes")[0] == 0
    before = snapshot(recomp)
    mod = recomp / "mods" / "MHGU-ZZF"
    with (mod / PLUGINS / "zzf.nro").open("rb"):  # a file in use: Windows refuses the move
        code, out = shell(mod / "uninstall-zzf.ps1")
    if sys.platform == "win32":
        assert code == 1, out
        assert snapshot(recomp) == before
