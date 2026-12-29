"""fix_aura.py on a made-up aura: one wisp of two triangles over a plain grey picture."""

import struct

import numpy as np
import pytest
from fix_aura import COLOURED, FULL, GAMMA, OLD_SIDE, RGBA, SIDE, fixed, places

GREY = 55


def picture() -> bytes:
    pixels = np.full(OLD_SIDE * OLD_SIDE * 4, GREY, np.uint8).tobytes()
    word = OLD_SIDE << 19 | OLD_SIDE << 6 | 1
    return b"TEX\0" + bytes(4) + struct.pack("<4I", word, RGBA, len(pixels), 0) + pixels


def model() -> bytes:
    corners = ((0.25, 0.0, 0), (0.75, 0.0, 255), (0.25, 1.0, 0), (0.75, 1.0, 255))
    vertices = b"".join(bytes(20) + struct.pack("<2e4x4B", u, v, *[s] * 4) for u, v, s in corners)
    mesh = struct.pack("<12I", 0, 0, 0, 0, 0, COLOURED, 0, 4, 0, 0, 0, 0)
    head = b"MOD\0" + struct.pack("<4H", 0xD4, 1, 1, 1) + bytes(36)
    return (
        head
        + struct.pack("<3I", 64, 112, 240)
        + bytes(4)
        + mesh
        + vertices
        + bytes([0, 0, 1, 0, 2, 0, 3, 0])
    )


def test_places_use_every_byte_once() -> None:
    for side in (1, 2, 8, 16, 32, 64, OLD_SIDE):
        at = places(side)
        assert len(np.unique(at)) == side * side
        assert at.max() < max(side * side * 4, 512)


def test_the_strength_moves_from_the_vertices_to_the_picture() -> None:
    body, sheet = fixed(model(), picture())
    vertices = np.frombuffer(body, np.uint8, 128, 112).reshape(4, 32)
    assert (vertices[:, 28:] == FULL).all()
    assert body[:112] == model()[:112] and body[240:] == model()[240:]
    size, *starts = struct.unpack_from("<12I", sheet, 16)[:3]
    assert starts == [0, SIDE * SIDE * 4]
    pixels = np.frombuffer(sheet, np.uint8, offset=len(sheet) - size)[places(SIDE)]
    uv = vertices[:, 20:24].copy().view("<f2") * SIDE
    left, right = uv[0], uv[3]
    middle = (left + right) / 2
    for spot, value in ((left, 255), (middle, (255 + GREY) / 2), (right, GREY)):
        x, y = np.minimum(spot, SIDE - 1).astype(int)
        assert 255 * (pixels[y, x] / 255) ** GAMMA == pytest.approx(value, abs=2)
    with pytest.raises(ValueError, match="already"):
        fixed(body, sheet)
    with pytest.raises(ValueError, match="picture"):
        fixed(model(), sheet)
