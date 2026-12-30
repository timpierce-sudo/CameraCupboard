#!/bin/bash
# Builds "Camera Cupboard" as a standalone desktop app with PyInstaller.
# Run on your Mac from Terminal:
#   cd CameraCupboard   (the folder you cloned)
#   ./build_app.sh
# (On Windows, run the same pyinstaller command from a terminal; see README.)
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
  echo "Creating .venv ..."
  python3 -m venv .venv
fi
.venv/bin/python -c "import tkinter" || {
  echo "This Python has no Tkinter. Install Python from python.org, or: brew install python-tk"; exit 1; }

echo "Installing dependencies ..."
.venv/bin/pip install --upgrade pip --quiet
.venv/bin/pip install --quiet -r requirements.txt pyinstaller pyinstaller-hooks-contrib

echo "Building the video library without GPL parts (about 5 minutes the first time) ..."
BUILD_DIR=build-video tools/build_video_library.sh "$PWD/.venv/bin/python" build-video/wheel
.venv/bin/pip install --quiet --force-reinstall --no-deps build-video/wheel/av-*.whl

echo "Running tests ..."
.venv/bin/pip install --quiet pytest
.venv/bin/python -m pytest -q tests

echo "Building ..."
rm -rf build dist "Camera Cupboard.spec"
.venv/bin/pyinstaller \
  --noconfirm \
  --windowed \
  --name "Camera Cupboard" \
  --osx-bundle-identifier com.timpierce.cameracupboard \
  --icon assets/icon.icns \
  --add-data "placesorter/icon.png:placesorter" \
  --add-data "placesorter/demo_heic:placesorter/demo_heic" \
  --add-data "licenses:licenses" \
  --collect-all pi_heif \
  --collect-all av \
  --collect-all holidays \
  run.py

echo
echo "Done: $(pwd)/dist/Camera Cupboard.app"
echo "First launch: right-click the app, choose Open, then confirm (it isn't notarized by Apple)."
