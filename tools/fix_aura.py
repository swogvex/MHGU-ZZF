"""Give Doragyurosu's awake form the aura it has in Frontier instead of solid black patches.

usage: python fix_aura.py <em110_09.arc> <output .arc>

Frontier darkens what is behind his aura by picture * strength, and the strength of each vertex
fades its edges out. mhgu-mods multiplies by the inverted picture * strength: where Frontier fades
to nothing, GU gets black. Its materials have no way to do both, so the strength is painted into
the picture: each wisp of the aura gets a cell of its own in a larger one, and full strength.
The picture also makes up for the curve that GU puts on it.
The file is the player's own and doesn't belong in this repository.
"""

import math
import struct
import sys
from pathlib import Path

import numpy as np
from fix_weapon_models import MODEL, VERSION, fix_archive
from numpy.typing import NDArray

BODY = "enemy\\em110\\em110_09\\mod\\em110_09"
PICTURE = "enemy\\em110\\em110_09\\tex\\em110_09_06"
TEXTURE = 0x241F5DEB
RGBA = 0x010701  # a picture in plain bytes
MESH, MESHES, VERTICES, INDICES = 48, 48, 52, 56  # bytes of a mesh; where a .mod says each starts
COLOURED, STRIDE = 0x77D87024, 32  # vertices whose last four bytes are a colour
UV, COLOUR = 20, 28
FULL = (127, 127, 127, 255)
CUT = 0xFFFF  # ends a strip
OLD_SIDE, SIDE = 128, 1024  # of his picture and of the new one, in pixels
EDGE = 4  # margin of each cell
GAMMA = 2.2  # GU darkens by picture ** this (measured: half left a quarter); Frontier, by picture

Floats = NDArray[np.float64]
Bytes = NDArray[np.uint8]


def places(side: int) -> NDArray[np.int64]:
    """Where the Switch keeps each pixel of a square picture, in bytes."""
    block = 16
    while block > 1 and side <= 4 * block:
        block //= 2
    y, x = np.mgrid[0:side, 0:side].astype(np.int64)
    x *= 4
    row = 512 * block * max(side * 4 // 64, 1)
    at = y // (8 * block) * row + x // 64 * 512 * block + y % (8 * block) // 8 * 512
    at += x % 64 // 32 * 256 + y % 8 // 2 * 64 + x % 32 // 16 * 32 + y % 2 * 16 + x % 16
    return np.asarray(at)


def read_picture(data: bytes) -> Floats:
    """The colours of the largest picture, from 0 to 255."""
    word, pixels, size = struct.unpack_from("<3I", data, 8)
    if data[:4] != b"TEX\0" or word >> 6 != OLD_SIDE << 13 | OLD_SIDE or pixels != RGBA:
        raise ValueError("not the aura's picture ZZF knows")
    at = places(OLD_SIDE)[..., None] + np.arange(3)
    return np.asarray(np.frombuffer(data, np.uint8, offset=len(data) - size)[at], np.float64)


def write_picture(old: bytes, colours: Floats) -> bytes:
    """A square texture like the old one, with its smaller copies, ready for GU's curve."""
    starts, body = [], bytearray()
    while True:
        side = len(colours)
        starts.append(len(body))
        at = places(side)
        out = np.zeros(max(int(at.max()) + 4 + 511 & ~511, 512), np.uint8)
        out[at[..., None] + np.arange(3)] = np.rint(255 * (colours / 255) ** (1 / GAMMA))
        out[at + 3] = 255
        body += out.tobytes()
        if side == 1:
            break
        colours = colours.reshape(side // 2, 2, side // 2, 2, 3).mean((1, 3))
    word = SIDE << 19 | SIDE << 6 | len(starts)
    head = old[:8] + struct.pack("<I", word) + old[12:16] + struct.pack("<I", len(body))
    return head + struct.pack(f"<{len(starts)}I", *starts) + bytes(body)


def wisps(model: bytes) -> tuple[int, Bytes, list[list[tuple[int, ...]]]]:
    """Where the aura's vertices start, a copy of them, and the triangles of each separate wisp."""
    if model[:4] != b"MOD\0" or model[4] != VERSION:
        raise ValueError("not a GU model")
    (count,) = struct.unpack_from("<H", model, 8)
    meshes, vertices, indices = (
        struct.unpack_from("<I", model, at)[0] for at in (MESHES, VERTICES, INDICES)
    )
    rows = [struct.unpack_from("<12I", model, meshes + MESH * i) for i in range(count)]
    rows = [row for row in rows if row[5] == COLOURED]
    if not rows or len({row[4] for row in rows}) != 1:
        raise ValueError("not the aura ZZF knows")
    triangles = []
    for row in rows:
        strip = struct.unpack_from(f"<{row[7]}H", model, indices + 2 * row[6])
        three = (strip[i : i + 3] for i in range(len(strip) - 2))
        triangles += [t for t in three if CUT not in t and len(set(t)) == len(t)]
    groups: list[list[tuple[int, ...]]] = []
    for t in triangles:
        touched = [g for g in groups if any(set(t) & set(other) for other in g)]
        groups = [g for g in groups if g not in touched] + [[t, *(x for g in touched for x in g)]]
    start = vertices + rows[0][4]
    size = STRIDE * (max(map(max, triangles)) + 1)
    return start, np.frombuffer(model, np.uint8, size, start).reshape(-1, STRIDE).copy(), groups


def cell(picture: Floats, uv: Floats, strength: Floats, side: int) -> tuple[Floats, Floats]:
    """A wisp's part of the picture with its strength painted in, and the wisp's place in it.

    uv and strength: of the three corners of each triangle.
    """
    low, high = uv.min((0, 1)), uv.max((0, 1))
    inner = side - 2 * EDGE
    y, x = np.mgrid[0:side, 0:side]
    spot = low + (np.stack([x, y], -1) + 0.5 - EDGE) / inner * (high - low)
    best, painted = np.full((side, side), -np.inf), np.zeros((side, side))
    # Plain sums and products, not numpy's matrix ones: those vary with the processor.
    for (a, b, c), power in zip(uv, strength, strict=True):
        (ux, uy), (vx, vy), (px, py) = b - a, c - a, (spot - a).transpose(2, 0, 1)
        area = ux * vy - uy * vx
        if abs(area) < 1e-9:  # noqa: PLR2004 (a triangle with no area here)
            continue
        two, three = (px * vy - py * vx) / area, (ux * py - uy * px) / area
        one = 1 - two - three
        least = np.minimum(np.minimum(one, two), three)
        nearer = least > best + 1e-9  # inside a triangle all three are positive
        best = np.where(nearer, least, best)
        value = one * power[0] + two * power[1] + three * power[2]
        painted = np.where(nearer, np.clip(value, 0, 1), painted)
    at = spot * OLD_SIDE - 0.5
    first = np.floor(at).astype(int)
    part = at - first
    colour = np.zeros((side, side, 3))
    for dx in (0, 1):
        for dy in (0, 1):
            share = abs(1 - dx - part[..., 0]) * abs(1 - dy - part[..., 1])
            taken = picture[(first[..., 1] + dy) % OLD_SIDE, (first[..., 0] + dx) % OLD_SIDE]
            colour += share[..., None] * taken
    return 255 - (255 - colour) * painted[..., None], (uv - low) / (high - low) * inner + EDGE


def fixed(model: bytes, texture: bytes) -> tuple[bytes, bytes]:
    start, vertices, groups = wisps(model)
    uv = vertices[:, UV : UV + 4].copy().view("<f2").astype(np.float64)
    strength = vertices[:, COLOUR + 3] / 255
    if (strength == 1).all():
        raise ValueError("the aura is fixed already")
    picture = read_picture(texture)
    cells = math.ceil(math.sqrt(len(groups)))
    side = SIDE // cells
    sheet = np.full((SIDE, SIDE, 3), 255.0)
    for i, group in enumerate(groups):
        y, x = i // cells * side, i % cells * side
        corners = np.array(group)
        drawn, place = cell(picture, uv[corners], strength[corners], side)
        sheet[y : y + side, x : x + side] = drawn
        at = ((place + np.array([x, y])) / SIDE).astype("<f2").reshape(-1, 2)
        vertices[corners.ravel(), UV : UV + 4] = at.view(np.uint8)
    vertices[:, COLOUR:] = FULL
    done = model[:start] + vertices.tobytes() + model[start + vertices.size :]
    return done, write_picture(texture, sheet)


def main() -> int:
    try:
        source, target = map(Path, sys.argv[1:])
    except ValueError:
        sys.exit(__doc__)
    archive, found = source.read_bytes(), {}

    def keep(name: str, kind: int, data: bytes) -> bytes:
        found[name, kind] = data
        return data

    fix_archive(archive, keep)
    new = dict(
        zip(
            ((BODY, MODEL), (PICTURE, TEXTURE)),
            fixed(found[BODY, MODEL], found[PICTURE, TEXTURE]),
            strict=True,
        )
    )
    target.write_bytes(fix_archive(archive, lambda name, kind, data: new.get((name, kind), data)))
    print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
