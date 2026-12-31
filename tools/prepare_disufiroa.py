"""Bring Disufiroa's own World's End, with the moon that turns red, to ZZF's map 76.

usage: python prepare_disufiroa.py <the pack's nativeNX folder> <player-files nativeNX folder>
           <output folder>

The pack of Disufiroa puts it on map 72, which in ZZF is the Volcano. Its arena is Frontier's place
moved as ZZF's own (WORLDS_END in sdk/zzf.patch), and its plugin moves that arena's sky, fog and
light, so ZZF takes the arena's picture and its music from the pack and keeps its own camp, walls
and minimaps, which zzf-maps wrote in the player's files. The plugin comes closed: only the two
places where it names its map change.
The files are the player's own: no folder belongs in this repository.
"""

import struct
import sys
from pathlib import Path

from fix_weapon_models import ENTRY, MODEL, fix_archive

PLUGIN = "plugins/em107_disufiroa.nro"
MAP_AT = (0x2BC, 0x3A8)  # mov r1, #72: before it registers its map and before it asks for its tick
OLD_MAP, NEW_MAP = bytes.fromhex("4810a0e3"), bytes.fromhex("4c10a0e3")
OLD, NEW = "m72", "m76"
ARENA = "arc/stage/{0}d/a01.arc"
PLACE = "arc/stage/{0}d/{0}d.arc"
SONGS = tuple(f"sound/bgm/map/{{0}}d/wav/{{0}}a0{area}d.opus" for area in (0, 1))
SCORE = 0x167DBBFF  # which songs a map has
COPIED = (
    "sound/bgm/em/bgm_em107_00.stqr",
    *(f"sound/bgm/em/wav/bgm_em107_{song}.opus" for song in (539, 540, 541, 615, 616)),
)


def patched(plugin: bytes) -> bytes:
    out = bytearray(plugin)
    for at in MAP_AT:
        if plugin[at : at + 4] != OLD_MAP:
            raise ValueError("not the Disufiroa plugin ZZF knows")
        out[at : at + 4] = NEW_MAP
    return bytes(out)


def moved(name: str, kind: int, data: bytes) -> bytes:
    """The paths a file names; a model names its materials, which keep their names."""
    return data if kind == MODEL else data.replace(OLD.encode(), NEW.encode())


def arena(archive: bytes) -> bytes:
    made = fix_archive(archive, moved)
    names = (8 if made[8] else 12) + ENTRY * struct.unpack_from("<H", made, 6)[0]
    return made[:names].replace(OLD.encode(), NEW.encode()) + made[names:]


def score(archive: bytes) -> bytes:
    found: list[bytes] = []

    def keep(name: str, kind: int, data: bytes) -> bytes:
        if kind == SCORE:
            found.append(moved(name, kind, data))
        return data

    fix_archive(archive, keep)
    if len(found) != 1:
        raise ValueError("not a map archive ZZF knows")
    return found[0]


def main() -> int:
    try:
        theirs, ours, target = map(Path, sys.argv[1:])
    except ValueError:
        sys.exit(__doc__)
    songs = score((theirs / PLACE.format(OLD)).read_bytes())
    place = (ours / PLACE.format(NEW)).read_bytes()
    done = {
        PLUGIN: patched((theirs / PLUGIN).read_bytes()),
        ARENA.format(NEW): arena((theirs / ARENA.format(OLD)).read_bytes()),
        PLACE.format(NEW): fix_archive(
            place, lambda _, kind, data: songs if kind == SCORE else data
        ),
        **{song.format(NEW): (theirs / song.format(OLD)).read_bytes() for song in SONGS},
        **{name: (theirs / name).read_bytes() for name in COPIED},
    }
    for name, data in done.items():  # written only once every file is right
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        (target / name).write_bytes(data)
    print(f"{len(done)} files prepared")
    return 0


if __name__ == "__main__":
    sys.exit(main())
