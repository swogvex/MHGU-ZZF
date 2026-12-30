"""Make a monster's icon from a picture on a black background, for the guides and for the game.

usage: python make_icon.py <picture> assets/monsters/<monster>.png

Any size: the picture is cut to what it shows, its black background becomes transparent (a dark
outline stays around the drawing) and it is saved at 256 x 256, without the picture's metadata.
The README's card, the icon over its name, is written too, in assets/readme/cards/.
tools/build_plugin.py turns that file into the game's texture with tex_rgba.
"""

import struct
import sys
from pathlib import Path

import numpy as np
from make_title import block_height, swizzle
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE = 256
GAME_SIZE = 128  # as the game's own monster icons
BLACK = 40  # shortcut: only black backgrounds, other colours need their own key
OPAQUE = 255
OUTLINE = 90  # the outline is 1/90 of the picture
RGBA8 = 0x07  # MHGU TEX format byte
CARDS = Path(__file__).resolve().parent.parent / "assets" / "readme" / "cards"
CARD = (282, 330)  # shown at a third, 94 x 110: three fit in a row on a phone
CARD_FONT = "seguisb.ttf"  # shortcut: Segoe UI, so cards are made on Windows


def icon(picture: Image.Image) -> Image.Image:
    rgba = picture.convert("RGBA")
    alpha = rgba.getchannel("A")
    if alpha.getextrema()[0] == OPAQUE:  # no transparency of its own
        light = np.asarray(rgba)[..., :3].max(-1) >= BLACK
        drawing = Image.fromarray(np.where(light, OPAQUE, 0).astype(np.uint8))
        drawing = drawing.filter(ImageFilter.MedianFilter(5))  # drops loose specks
        alpha = drawing.filter(ImageFilter.MaxFilter(max(rgba.size) // OUTLINE * 2 + 1))
        rgba.putalpha(alpha)
    box = alpha.getbbox()
    if box is None:
        raise ValueError("the picture is empty")
    cut = rgba.crop(box)
    side = max(cut.size)
    square = Image.new("RGBA", (side, side))
    square.paste(cut, ((side - cut.width) // 2, (side - cut.height) // 2))
    return square.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def card(picture: Image.Image, name: str) -> Image.Image:
    """The icon over its name, on its own background: it reads on a light and on a dark page."""
    image = Image.new("RGBA", CARD)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, CARD[0] - 2, CARD[1] - 2), 24, "#151b23", "#3d444d", 3)
    drawing = picture.resize((222, 222), Image.Resampling.LANCZOS)
    image.alpha_composite(drawing, ((CARD[0] - 222) // 2, 21))
    font = ImageFont.truetype(CARD_FONT, 34)
    draw.text((CARD[0] // 2, 282), name, "#e6edf3", font, "mm")
    return image


def tex_rgba(picture: Image.Image) -> bytes:
    """MHGU TEX: GAME_SIZE x GAME_SIZE, RGBA8, one mip."""
    size = (GAME_SIZE, GAME_SIZE)
    pixels = np.asarray(picture.convert("RGBA").resize(size, Image.Resampling.LANCZOS), np.uint8)
    data = swizzle(pixels, block_height(GAME_SIZE))
    tier0 = 0xA0 | (2 << 14) | (2 << 28)
    tier1 = 1 | (GAME_SIZE << 6) | (GAME_SIZE << 19)
    header = struct.pack("<4sIIBBHII", b"TEX\0", tier0, tier1, 1, RGBA8, 1, len(data), 0)
    return header + data


def main() -> int:
    try:
        source, target = map(Path, sys.argv[1:])
    except ValueError:
        print(__doc__)
        return 2
    with Image.open(source) as picture:
        drawing = icon(picture)
    drawing.save(target, optimize=True)
    CARDS.mkdir(exist_ok=True)
    card(drawing, target.stem.replace("_", " ").title()).save(CARDS / target.name, optimize=True)
    print(f"{target}: {target.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
