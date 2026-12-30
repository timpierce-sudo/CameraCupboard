"""Pack the built Windows app as an .msix for the Microsoft Store (Windows only).

    python tools/make_msix.py "dist/Camera Cupboard" CameraCupboard.msix

Uses makepri and makeappx from the Windows SDK. The package isn't signed: the
Store does that. The name and publisher come from packaging/windows/identity.json
and have to match the ones Partner Center gives the app.

The prepared folder is kept at build/msix, so it can be tried with
Add-AppxPackage -Register build\\msix\\AppxManifest.xml (in Developer Mode).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PIL import Image  # noqa: E402

from placesorter import __version__  # noqa: E402
from placesorter.icon import app_icon  # noqa: E402

PACKAGING = ROOT / "packaging" / "windows"
STAGE = ROOT / "build" / "msix"
SCALES = (100, 200, 400)
TASKBAR_SIZES = (16, 24, 32, 48, 256)


def write_manifest(folder: Path) -> None:
    identity = json.loads((PACKAGING / "identity.json").read_text(encoding="utf-8"))
    if not re.fullmatch(r"\d+\.\d+\.\d+", __version__):
        raise SystemExit(f"The Store needs a version like 1.2.3, not {__version__}")
    text = (PACKAGING / "AppxManifest.xml").read_text(encoding="utf-8")
    for key, value in {"NAME": identity["name"], "PUBLISHER": identity["publisher"],
                       "PUBLISHER_NAME": identity["publisher_name"],
                       "VERSION": f"{__version__}.0"}.items():  # the Store keeps the last number for itself
        text = text.replace(f"@{key}@", escape(value, {'"': "&quot;"}))
    (folder / "AppxManifest.xml").write_text(text, encoding="utf-8")


def _tile(width: int, height: int, fill: float) -> Image.Image:
    """The icon in the middle of a clear tile, taking up ``fill`` of its height."""
    side = round(height * fill)
    tile = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    tile.paste(app_icon(side), ((width - side) // 2, (height - side) // 2))
    return tile


def write_logos(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, width, height, fill in (("StoreLogo", 50, 50, 1.0), ("Square44x44Logo", 44, 44, 1.0),
                                      ("Square150x150Logo", 150, 150, 0.66),
                                      ("Wide310x150Logo", 310, 150, 0.66)):
        for scale in SCALES:
            w, h = width * scale // 100, height * scale // 100
            _tile(w, h, fill).save(folder / f"{name}.scale-{scale}.png")
    for size in TASKBAR_SIZES:  # "unplated": on the taskbar without a coloured square behind it
        for form in ("", "_altform-unplated", "_altform-lightunplated"):
            app_icon(size).save(folder / f"Square44x44Logo.targetsize-{size}{form}.png")


def sdk_tool(name: str) -> str:
    kits = Path(r"C:\Program Files (x86)\Windows Kits\10\bin")
    found = sorted(kits.glob(f"10.*/x64/{name}"), key=lambda p: [int(n) for n in p.parts[-3].split(".")])
    if not found:
        raise SystemExit(f"{name} not found. Install the Windows SDK.")
    return str(found[-1])


def prepare(app: Path) -> Path:
    """Everything that goes in the package, in build/msix."""
    shutil.rmtree(STAGE, ignore_errors=True)
    shutil.copytree(app, STAGE)
    write_manifest(STAGE)
    write_logos(STAGE / "Assets")
    return STAGE


def main(argv=None) -> None:
    app, output = (Path(a).resolve() for a in (sys.argv[1:] if argv is None else argv))
    stage = prepare(app)
    config = ROOT / "build" / "priconfig.xml"
    makepri, makeappx = sdk_tool("makepri.exe"), sdk_tool("makeappx.exe")
    # resources.pri tells Windows which logo to use at which size.
    subprocess.run([makepri, "createconfig", "/cf", str(config), "/dq", "en-US", "/o"], check=True)
    subprocess.run([makepri, "new", "/pr", str(stage), "/cf", str(config), "/mn", str(stage / "AppxManifest.xml"),
                    "/of", str(stage / "resources.pri"), "/o"], check=True)
    subprocess.run([makeappx, "pack", "/d", str(stage), "/p", str(output), "/o"], check=True)
    print(f"{output.name}: {output.stat().st_size // 1_000_000} MB")


if __name__ == "__main__":
    main()
