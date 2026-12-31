"""The app's icon: a wooden cupboard with a camera in each of its four cubbies.

Drawn in code with Pillow, so there is no picture file to ship or lose. The
window, the Windows .exe, the Store logos and the Mac app all take their sizes
from here (``tools/make_icon.py`` writes the files in ``assets/``).
"""
from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw

ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
ICNS_SIZES = (32, 64, 128, 256, 512, 1024)
SMALL = 32  # up to this size: one camera, because four would blur together
MAC_FILL = 824 / 1024  # Mac icons leave a clear margin, so they line up with others in the Dock
MAC_CORNER = 0.225  # and Apple's corner radius; macOS 26 puts other shapes on a grey tile

CANVAS = 2048  # drawn this large, then scaled down smoothly
EDGE = 3  # clear space around the cupboard, in the 0-100 units used for drawing

WOOD, WOOD_SHADE = "#B5603C", "#7E3F26"
BACK, BACK_SHADE = "#FBEBDD", "#EBCDB6"
INK, CREAM, GLASS = "#3B2A24", "#FFF8F0", "#3E7C8C"
ORANGE, TEAL, YELLOW, GREEN = "#D9774A", "#4E93A0", "#E3A93C", "#8A9A5B"


class _Pen:
    """Draws in units of 0-100 across the picture. Cameras stand on ``floor``, centred on ``cx``."""

    def __init__(self) -> None:
        self.image = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)
        self.k = CANVAS / 100

    def box(self, x0, y0, x1, y1, color, radius=0) -> None:
        self.draw.rounded_rectangle([v * self.k for v in (x0, y0, x1, y1)], radius * self.k, fill=color)

    def dot(self, x, y, r, color) -> None:
        self.draw.ellipse([v * self.k for v in (x - r, y - r, x + r, y + r)], fill=color)

    def lens(self, x, y, r) -> None:
        self.dot(x, y, r, CREAM)
        self.dot(x, y, r * 0.8, INK)
        self.dot(x, y, r * 0.56, GLASS)
        self.dot(x - r * 0.2, y - r * 0.22, r * 0.17, "#FFFFFF")

    def slr(self, cx, floor, w, color) -> None:
        h = w * 0.62
        top = floor - h
        hump = [(cx - w * 0.2, top + 0.3), (cx - w * 0.12, top - w * 0.14),
                (cx + w * 0.12, top - w * 0.14), (cx + w * 0.2, top + 0.3)]
        self.draw.polygon([(x * self.k, y * self.k) for x, y in hump], fill=color)
        self.box(cx + w * 0.27, top - w * 0.07, cx + w * 0.41, top + 1, INK, w * 0.02)
        self.box(cx - w / 2, top, cx + w / 2, floor, color, w * 0.08)
        self.box(cx - w / 2, top + h * 0.28, cx + w / 2, top + h * 0.8, INK)
        self.lens(cx, top + h * 0.54, w * 0.265)

    def compact(self, cx, floor, w, color) -> None:
        h = w * 0.6
        top = floor - h
        self.box(cx - w * 0.38, top - w * 0.07, cx - w * 0.2, top + 1, INK, w * 0.02)
        self.box(cx - w / 2, top, cx + w / 2, floor, color, w * 0.13)
        self.box(cx + w * 0.2, top + h * 0.13, cx + w * 0.4, top + h * 0.34, CREAM, w * 0.03)
        self.lens(cx - w * 0.06, top + h * 0.55, w * 0.22)

    def instant(self, cx, floor, w, color) -> None:
        h = w * 0.84
        top = floor - h
        self.box(cx - w * 0.42, top, cx + w * 0.42, floor - h * 0.3, CREAM, w * 0.09)
        self.box(cx - w / 2, floor - h * 0.36, cx + w / 2, floor, color, w * 0.07)
        self.box(cx - w * 0.33, floor - h * 0.17, cx + w * 0.33, floor - h * 0.1, INK, w * 0.02)
        self.lens(cx, top + h * 0.38, w * 0.23)
        self.box(cx + w * 0.24, top + h * 0.08, cx + w * 0.37, top + h * 0.21, INK, w * 0.02)


@lru_cache(maxsize=2)
def _picture(small: bool) -> Image.Image:
    pen = _Pen()
    pen.box(EDGE, EDGE, 100 - EDGE, 100 - EDGE, WOOD_SHADE, 17)
    pen.box(EDGE, EDGE, 100 - EDGE, 94.5, WOOD, 17)
    if small:
        pen.box(13, 13, 87, 84, BACK, 7)
        pen.slr(50, 84, 62, ORANGE)
        return pen.image
    for x in (11.5, 52):
        for y in (11.5, 51.5):
            pen.box(x, y, x + 36.5, y + 35.5, BACK_SHADE, 4)
            pen.box(x, y + 3, x + 36.5, y + 35.5, BACK, 4)
    pen.slr(29.75, 47, 28, ORANGE)
    pen.compact(70.25, 47, 28, TEAL)
    pen.instant(29.75, 87, 26, YELLOW)
    pen.slr(70.25, 87, 28, GREEN)
    return pen.image


def app_icon(size: int = 256, mac: bool = False) -> Image.Image:
    """The icon as a square RGBA image, ``size`` pixels across. ``mac`` adds the Mac margin."""
    picture = _picture(size <= SMALL)
    if not mac:
        return picture.resize((size, size), Image.LANCZOS)
    inner = round(size * MAC_FILL)
    edge = CANVAS * EDGE / 100  # the Mac margin replaces the picture's own
    picture = picture.resize((inner, inner), Image.LANCZOS, box=(edge, edge, CANVAS - edge, CANVAS - edge))
    shape = Image.new("L", (inner * 4, inner * 4), 0)  # drawn large, then scaled down smoothly
    ImageDraw.Draw(shape).rounded_rectangle((0, 0, inner * 4 - 1, inner * 4 - 1),
                                            radius=inner * 4 * MAC_CORNER, fill=255)
    shape = shape.resize((inner, inner), Image.LANCZOS)
    picture.putalpha(ImageChops.multiply(picture.getchannel("A"), shape))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(picture, ((size - inner) // 2,) * 2)
    return out


def save_ico(path) -> None:
    """Write a Windows .ico holding every usual size."""
    images = [app_icon(s) for s in ICO_SIZES]
    images[-1].save(path, format="ICO", sizes=[(s, s) for s in ICO_SIZES], append_images=images[:-1])


def save_icns(path) -> None:
    """Write a Mac .icns holding every usual size."""
    images = [app_icon(s, mac=True) for s in ICNS_SIZES]
    images[-1].save(path, format="ICNS", append_images=images[:-1])
