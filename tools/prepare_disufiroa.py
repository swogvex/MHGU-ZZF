"""Bring Disufiroa's own World's End, with the moon that turns red, to ZZF's map 76.

usage: python prepare_disufiroa.py <the pack's nativeNX folder> <player-files nativeNX folder>
           <output folder>

The pack of Disufiroa puts it on map 72, which in ZZF is the Volcano. Its arena is Frontier's place
moved as ZZF's own (WORLDS_END in sdk/zzf.patch), and its plugin moves that arena's sky, fog and
light, so ZZF takes the arena's picture and its music from the pack and keeps its own camp, walls
and minimaps, which zzf-maps wrote in the player's files. The plugin comes closed: only the two
places where it names its map change, and what he does when he discovers a hunter. In Frontier he
turns to them and roars before the first attack; the plugin attacked at once.
The files are the player's own: no folder belongs in this repository.
"""

import struct
import sys
from pathlib import Path

from fix_weapon_models import ENTRY, MODEL, fix_archive

PLUGIN = "plugins/em107_disufiroa.nro"
MAP_AT = (0x2BC, 0x3A8)  # mov r1, #72: before it registers its map and before it asks for its tick
OLD_MAP, NEW_MAP = bytes.fromhex("4810a0e3"), bytes.fromhex("4c10a0e3")
# Where it notes that the fight has begun, before it chooses the first attack.
ENGAGE_AT, ENGAGE = 0x8D14, bytes.fromhex("0020c0e5")  # strb r2, [r0]
TO_ROAR = bytes.fromhex("39f200ea")  # b ROAR_AT
# The empty end of its code.
ROAR_AT = 0x45600
ROAR = bytes.fromhex(
    "0030d0e5"  # ldrb r3, [r0]          was he fighting?
    "0020c0e5"  # strb r2, [r0]
    "000053e3"  # cmp r3, #0
    "c10dff1a"  # bne 0x8d18             yes: on with the attack
    "703185e5"  # str r3, [r5, #0x170]   nothing left of what he was doing
    "0500a0e1"  # mov r0, r5
    "0410a0e1"  # mov r1, r4
    "fe20a0e3"  # mov r2, #254
    "d209ffeb"  # bl 0x7d70              the plugin's own turn to the hunter
    "700195e5"  # ldr r0, [r5, #0x170]   clips that follow it: none, or two if he turns in steps
    "14108fe2"  # adr r1, tail
    "801041e0"  # sub r1, r1, r0, lsl #1
    "010080e2"  # add r0, r0, #1
    "6c1185e5"  # str r1, [r5, #0x16c]
    "700185e5"  # str r0, [r5, #0x170]
    "f60dffea"  # b 0x8e1c               done for this frame
    "16002600"  # .short 22, 38
    "20000000"  # tail: .short 32, 0     the roar
)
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
    end = ROAR_AT + len(ROAR)
    if plugin[ENGAGE_AT : ENGAGE_AT + 4] != ENGAGE or plugin[ROAR_AT:end] != bytes(len(ROAR)):
        raise ValueError("not the Disufiroa plugin ZZF knows")
    out[ENGAGE_AT : ENGAGE_AT + 4] = TO_ROAR
    out[ROAR_AT:end] = ROAR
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


def needed(theirs: Path, ours: Path) -> list[Path]:
    """The pack's files, and the map that MAKE-PLAYER-FILES makes."""
    names = (PLUGIN, ARENA.format(OLD), PLACE.format(OLD), *COPIED)
    songs = (song.format(OLD) for song in SONGS)
    return [theirs / name for name in (*names, *songs)] + [ours / PLACE.format(NEW)]


def main() -> int:
    try:
        theirs, ours, target = map(Path, sys.argv[1:])
    except ValueError:
        sys.exit(__doc__)
    if target.resolve() in (theirs.resolve(), ours.resolve()):
        sys.exit("the output folder must be another one")
    if missing := [str(p) for p in needed(theirs, ours) if not p.is_file()]:
        sys.exit("missing: " + ", ".join(missing))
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
