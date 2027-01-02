"""tools/prepare_disufiroa.py, on made-up files."""

import struct
import sys
from pathlib import Path

import pytest
from fix_weapon_models import MODEL, stored
from prepare_disufiroa import (
    ENGAGE,
    ENGAGE_AT,
    MAP_AT,
    NEW_MAP,
    OLD_MAP,
    ROAR,
    ROAR_AT,
    SCORE,
    arena,
    main,
    patched,
    score,
)
from prepare_voljang import entries


def archive(*files: tuple[str, int, bytes]) -> bytes:
    """As prepare_voljang.pack, which keeps one file of each name: a map has several."""
    start, table, body = 0x8000, b"", b""
    for name, kind, data in files:
        blob = stored(data)
        table += struct.pack(
            "<64s4I", name.encode(), kind, len(blob), 0x40000000 | len(data), start + len(body)
        )
        body += blob
    return (struct.pack("<4sHHI", b"ARC\0", 17, len(files), 0) + table).ljust(start, b"\0") + body


def target(code: bytes, at: int, base: int) -> int:
    """Where the branch at this place goes."""
    words = int.from_bytes(code[at : at + 3], "little", signed=True)
    return base + at + 8 + 4 * words


def test_the_plugin_gets_its_new_map_and_the_roar() -> None:
    old = bytearray(0x46000)
    for at in MAP_AT:
        old[at : at + 4] = OLD_MAP
    old[ENGAGE_AT : ENGAGE_AT + 4] = ENGAGE
    made = patched(bytes(old))
    assert [made[at : at + 4] for at in MAP_AT] == [NEW_MAP] * 2
    assert len(made) == len(old)
    assert target(made, ENGAGE_AT, 0) == ROAR_AT
    assert made[ROAR_AT : ROAR_AT + len(ROAR)] == ROAR
    assert [target(ROAR, at, ROAR_AT) for at in (0xC, 0x20, 0x3C)] == [0x8D18, 0x7D70, 0x8E1C]
    with pytest.raises(ValueError, match="not the Disufiroa plugin"):
        patched(made)
    old[ROAR_AT] = 1
    with pytest.raises(ValueError, match="not the Disufiroa plugin"):
        patched(bytes(old))


def test_the_arena_moves_with_its_paths_and_its_materials_keep_their_names() -> None:
    paths, names = b"stage\\m72d\\m72a01d\\m72a01d_t000", b"m72a01d_m001"
    before = archive(("stage\\m72d\\m72a01d", 1, paths), ("stage\\m72d\\m72a01d", MODEL, names))
    after = entries(arena(before))
    assert after == [
        ("stage\\m76d\\m76a01d", 1, paths.replace(b"m72", b"m76")),
        ("stage\\m76d\\m76a01d", MODEL, names),
    ]


def test_the_songs_are_those_of_the_new_map() -> None:
    assert score(archive(("a", SCORE, b"m72a00d"), ("b", 1, b"-"))) == b"m76a00d"
    with pytest.raises(ValueError, match="map archive"):
        score(archive(("a", 1, b"-")))


def test_never_writes_over_the_pack_and_names_what_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pack, ours = str(tmp_path / "pack"), str(tmp_path / "ours")
    monkeypatch.setattr(sys, "argv", ["", pack, ours, pack])
    with pytest.raises(SystemExit, match="another one"):
        main()
    monkeypatch.setattr(sys, "argv", ["", pack, ours, str(tmp_path / "new")])
    with pytest.raises(SystemExit, match=r"missing: .*em107_disufiroa\.nro.*m76d\.arc"):
        main()
    assert not list(tmp_path.iterdir())
