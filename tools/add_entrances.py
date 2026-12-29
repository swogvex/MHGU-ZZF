"""Give Voljang and Doragyurosu the entrance they have in Frontier when they discover a hunter.

usage: python add_entrances.py <player nativeNX folder> <output folder>

In Frontier they turn to the hunter and play one animation before the first attack: Voljang's is 59
and Doragyurosu's 54. mhgu-mods converts both but its plugins never play them, nor the calm turn
of Voljang (6 to the left, 5 to the right). Here each gets an action of its own in a slot that
nothing asks for, so they move and sound like the rest. ZZF's SDK asks for them when a fight starts
(sdk/zzf.patch, monster/entrance.rs).
The files are the player's own: neither folder belongs in this repository.
"""

import struct
import sys
from pathlib import Path

VOLJANG, DORAGYUROSU = "em111_voljang.nro", "em110_supremacy_doragyurosu.nro"


def words(*values: int) -> bytes:
    return struct.pack(f"<{len(values)}I", *values)


def animation(clip: int) -> bytes:
    """One animation to its end, as the plugins keep it: no marks (an empty list's address is 4)."""
    return words(4, 0, 0xFFFFFFFF, clip)


# Doragyurosu's plugin has a branch for each action and none is free: action 14 (3:145), which was
# empty, gets this one, in the unused end of the code.
BRANCHES, BRANCH, ONE_ANIMATION = 0xCC24, 0x29180, 0xCE9C
NEW_BRANCH = words(
    0xE59F0004,  # ldr r0, [pc, #4]
    0xE08F0000,  # add r0, pc, r0
    0xEA000000 | ((ONE_ANIMATION - (BRANCH + 16)) >> 2 & 0xFFFFFF),  # b ONE_ANIMATION
    4,  # from the second instruction to the animation
) + animation(54)
PATCHES = {  # where: what is there, what goes there
    VOLJANG: {
        0x32170: (animation(138), animation(6)),  # action 4 (3:144)
        0x31F2C: (animation(42), animation(5)),  # action 13 (3:153), which had two animations
        0x323A8 + 13: (b"\2", b"\1"),
        0x320E0: (animation(108), animation(59)),  # action 24 (3:164)
    },
    DORAGYUROSU: {
        BRANCHES + 4 * 13: (words(0x27C), words(BRANCH - BRANCHES)),
        BRANCH: (bytes(len(NEW_BRANCH)), NEW_BRANCH),
    },
}


def patched(name: str, data: bytes) -> bytes:
    out = bytearray(data)
    for at, (old, new) in PATCHES[name].items():
        if data[at : at + len(old)] != old:
            raise ValueError(f"{name}: not the mhgu-mods plugin ZZF knows")
        out[at : at + len(new)] = new
    return bytes(out)


def main() -> int:
    try:
        source, target = map(Path, sys.argv[1:])
    except ValueError:
        sys.exit(__doc__)
    made = {name: patched(name, (source / "plugins" / name).read_bytes()) for name in PATCHES}
    (target / "plugins").mkdir(parents=True, exist_ok=True)
    for name, data in made.items():
        (target / "plugins" / name).write_bytes(data)
        print(target / "plugins" / name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
