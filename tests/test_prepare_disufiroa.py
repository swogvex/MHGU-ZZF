"""tools/prepare_disufiroa.py, on made-up files."""

import struct

import pytest
from fix_weapon_models import MODEL, stored
from prepare_disufiroa import MAP_AT, NEW_MAP, OLD_MAP, SCORE, arena, patched, score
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


def test_the_plugin_gets_its_new_map_in_both_places() -> None:
    old = bytearray(0x400)
    for at in MAP_AT:
        old[at : at + 4] = OLD_MAP
    made = patched(bytes(old))
    assert [made[at : at + 4] for at in MAP_AT] == [NEW_MAP] * 2
    assert len(made) == len(old)
    with pytest.raises(ValueError, match="not the Disufiroa plugin"):
        patched(made)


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
