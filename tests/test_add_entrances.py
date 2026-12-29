"""tools/add_entrances.py, on made-up files."""

import struct
import sys
from pathlib import Path

import add_entrances
import pytest
from add_entrances import DORAGYUROSU, PATCHES, VOLJANG, animation, patched


def old_plugin(name: str) -> bytes:
    data = bytearray(0x33000)
    for at, (old, _) in PATCHES[name].items():
        data[at : at + len(old)] = old
    return bytes(data)


def test_the_new_branch_of_doragyurosu_reaches_his_animation() -> None:
    made = patched(DORAGYUROSU, old_plugin(DORAGYUROSU))
    (branch,) = struct.unpack_from("<I", made, add_entrances.BRANCHES + 4 * 13)
    at = add_entrances.BRANCHES + branch
    jump, distance = struct.unpack_from("<2I", made, at + 8)
    assert at + 16 + (((jump & 0xFFFFFF) - 0x1000000) << 2) == add_entrances.ONE_ANIMATION
    assert made[at + 12 + distance :][:16] == animation(54)


def test_unknown_or_changed_plugins_are_refused() -> None:
    changed = patched(VOLJANG, old_plugin(VOLJANG))
    with pytest.raises(ValueError, match="not the mhgu-mods plugin"):
        patched(VOLJANG, changed)


def test_both_plugins_are_made(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "plugins").mkdir()
    for name in PATCHES:
        (tmp_path / "plugins" / name).write_bytes(old_plugin(name))
    monkeypatch.setattr(sys, "argv", ["", str(tmp_path), str(tmp_path / "out")])
    assert add_entrances.main() == 0
    for name in PATCHES:
        made = (tmp_path / "out" / "plugins" / name).read_bytes()
        assert made == patched(name, old_plugin(name)) != old_plugin(name)
