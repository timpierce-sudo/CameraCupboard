"""Write assets/icon.ico (Windows), icon.icns (Mac) and icon.png, as drawn by placesorter/icon.py.

    .venv/bin/python tools/make_icon.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from placesorter.icon import app_icon, save_icns, save_ico  # noqa: E402

if __name__ == "__main__":
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    save_ico(assets / "icon.ico")
    save_icns(assets / "icon.icns")
    app_icon(256).save(assets / "icon.png")
    print("Wrote icon.ico, icon.icns and icon.png in assets/")
