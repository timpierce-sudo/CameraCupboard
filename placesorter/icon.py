"""The app's icon: a wooden cupboard full of cameras.

The picture is ``icon.png`` beside this file. The window, the Windows .exe and
the Mac app all take their sizes from it (``tools/make_icon.py`` writes
``assets/icon.ico`` and ``assets/icon.icns``).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
ICNS_SIZES = (32, 64, 128, 256, 512, 1024)
MAC_FILL = 824 / 1024  # Mac icons leave a clear margin, so they line up with others in the Dock
MAC_CORNER = 0.225  # and Apple's corner radius; macOS 26 puts other shapes on a grey tile


@lru_cache(maxsize=1)
def _picture() -> Image.Image:
    with Image.open(Path(__file__).with_name("icon.png")) as img:
        return img.convert("RGBA")


def app_icon(size: int = 256, mac: bool = False) -> Image.Image:
    """The icon as a square RGBA image, ``size`` pixels across. ``mac`` adds the Mac margin."""
    if not mac:
        return _picture().resize((size, size), Image.LANCZOS)
    inner = round(size * MAC_FILL)
    picture = app_icon(inner)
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
    app_icon(256).save(path, format="ICO", sizes=[(s, s) for s in ICO_SIZES])


def save_icns(path) -> None:
    """Write a Mac .icns holding every usual size."""
    images = [app_icon(s, mac=True) for s in ICNS_SIZES]
    images[-1].save(path, format="ICNS", append_images=images[:-1])
