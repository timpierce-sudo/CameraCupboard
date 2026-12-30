"""Make the captioned 1920x1080 pictures for the Microsoft Store listing.

    python tools/capture_store.py store-screenshots

Steps through the demo photos and captures only the inside of the app's own
window. The Windows workflow runs it; it also works on macOS, for a quick look.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import capture_demo as demo  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

CARD = (1920, 1080)
WINDOW = (1480, 860)
CORNER = (220, 165)  # where the window's top left corner goes on the card
PICTURES = [
    ("02-places", "1-places", "Sort photos and videos by where they were taken"),
    ("03-photo", "2-photo", "See every photo and its details before anything moves"),
    ("04-video", "3-video", "Videos are sorted right alongside your photos"),
    ("06-photo-or-video-then-place", "4-two-levels", "Sort by two things at once"),
    ("08-color", "5-color", "Or sort by main color, date, holiday, camera and more"),
]
CAPTION_FONTS = ("georgiab.ttf", "/System/Library/Fonts/Supplemental/Georgia Bold.ttf")


def use_large_screen() -> None:
    """GitHub's Windows machines start with a small screen, too small for the window."""
    import ctypes
    from ctypes import wintypes

    class DevMode(ctypes.Structure):  # DEVMODEW, with the display half of its union
        _fields_ = [("dmDeviceName", wintypes.WCHAR * 32), ("dmSpecVersion", wintypes.WORD),
                    ("dmDriverVersion", wintypes.WORD), ("dmSize", wintypes.WORD),
                    ("dmDriverExtra", wintypes.WORD), ("dmFields", wintypes.DWORD),
                    ("dmPosition", wintypes.POINT), ("dmDisplayOrientation", wintypes.DWORD),
                    ("dmDisplayFixedOutput", wintypes.DWORD), ("dmColor", ctypes.c_short),
                    ("dmDuplex", ctypes.c_short), ("dmYResolution", ctypes.c_short),
                    ("dmTTOption", ctypes.c_short), ("dmCollate", ctypes.c_short),
                    ("dmFormName", wintypes.WCHAR * 32), ("dmLogPixels", wintypes.WORD),
                    ("dmBitsPerPel", wintypes.DWORD), ("dmPelsWidth", wintypes.DWORD),
                    ("dmPelsHeight", wintypes.DWORD), ("dmDisplayFlags", wintypes.DWORD),
                    ("dmDisplayFrequency", wintypes.DWORD), ("dmICMMethod", wintypes.DWORD),
                    ("dmICMIntent", wintypes.DWORD), ("dmMediaType", wintypes.DWORD),
                    ("dmDitherType", wintypes.DWORD), ("dmReserved1", wintypes.DWORD),
                    ("dmReserved2", wintypes.DWORD), ("dmPanningWidth", wintypes.DWORD),
                    ("dmPanningHeight", wintypes.DWORD)]

    user32 = ctypes.windll.user32
    if user32.GetSystemMetrics(0) >= CARD[0] and user32.GetSystemMetrics(1) >= CARD[1]:
        return
    mode = DevMode()
    mode.dmSize = ctypes.sizeof(DevMode)
    mode.dmPelsWidth, mode.dmPelsHeight = CARD
    mode.dmFields = 0x80000 | 0x100000  # width and height
    result = user32.ChangeDisplaySettingsW(ctypes.byref(mode), 0)  # 0: until sign-out, not saved
    print(f"Screen change: {result} (0 = done), now "
          f"{user32.GetSystemMetrics(0)}x{user32.GetSystemMetrics(1)}")


class StoreCapture(demo.Capture):
    def __init__(self) -> None:
        super().__init__()
        self.failed = False
        self.steps = [(self.step_load, 0), (self.step_place, 2500), (self.step_photo, 2200),
                      (self.step_video, 2200), (self.step_two_levels, 2200),
                      (self.step_color, 1500), (self.step_pick_color, 2800)]

    def crash(self, *exc) -> None:
        import traceback
        traceback.print_exception(*exc)
        self.failed = True
        self.root.destroy()

    def shot(self, name: str, gif: bool = True) -> Path:
        if sys.platform == "darwin":
            return super().shot(name, gif)
        from PIL import ImageGrab
        self.root.attributes("-topmost", True)
        self.root.update()
        x, y = self.root.winfo_rootx(), self.root.winfo_rooty()
        size = self.root.winfo_width(), self.root.winfo_height()
        if size != WINDOW:
            raise RuntimeError(f"The window is {size}, not {WINDOW}: is the screen too small?")
        path = demo.OUT / f"{name}.png"
        ImageGrab.grab((x, y, x + size[0], y + size[1])).save(path)
        return path

    def step_color(self) -> None:
        self.set_sort(demo.SortBy.COLOR)

    def step_pick_color(self) -> None:
        self.select_group(1)
        self.root.after(1800, lambda: self.shot("08-color"))

    def finish(self) -> None:
        self.root.destroy()


def caption_font(size: int) -> ImageFont.FreeTypeFont:
    for name in CAPTION_FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise SystemExit("Georgia Bold wasn't found.")


def make_card(raw: Path, caption: str) -> Image.Image:
    """The window with rounded corners and a soft shadow, under its caption."""
    window = Image.open(raw).convert("RGB")
    inside = round(window.width * WINDOW[1] / WINDOW[0])
    window = window.crop((0, window.height - inside, window.width, window.height))  # no macOS title bar
    if window.size != WINDOW:  # a Retina capture
        window = window.resize(WINDOW, Image.LANCZOS)
    mask = Image.new("L", WINDOW, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, WINDOW[0] - 1, WINDOW[1] - 1), 16, fill=255)
    card = Image.new("RGB", CARD, "#E9D3C4")
    x, y = CORNER
    shadow = Image.new("L", CARD, 0)
    ImageDraw.Draw(shadow).rounded_rectangle((x, y + 10, x + WINDOW[0], y + WINDOW[1] + 10), 16, fill=90)
    card.paste("#6B4634", mask=shadow.filter(ImageFilter.GaussianBlur(18)))
    card.paste(window, (x, y), mask)
    ImageDraw.Draw(card).text((CARD[0] // 2, 84), caption, font=caption_font(50), fill="#4A2C1F", anchor="mm")
    return card


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    demo.WIDTH, demo.HEIGHT = WINDOW
    if sys.platform == "win32":
        use_large_screen()
    with tempfile.TemporaryDirectory() as raw:
        demo.OUT = Path(raw)
        try:
            capture = StoreCapture()
            capture.run()
        finally:
            shutil.rmtree(demo.FAKE_HOME, ignore_errors=True)
        if capture.failed:
            sys.exit(1)
        for name, final, caption in PICTURES:
            make_card(demo.OUT / f"{name}.png", caption).save(out / f"{final}.png", optimize=True)
            print(f"{final}.png")


if __name__ == "__main__":
    main()
