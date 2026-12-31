#!/bin/bash
# Builds PyAV (the "av" package) with an FFmpeg that has no GPL parts.
#
#   tools/build_video_library.sh PYTHON OUTPUT_FOLDER
#
# The ready-made PyAV from PyPI includes x264 and x265, which are GPL. The apps
# we hand out use this one instead: FFmpeg from its official source, under the
# LGPL, plus nothing else. PYTHON needs to be version 3.12 or 3.13; the wheel lands in
# OUTPUT_FOLDER. Runs on macOS, and on Windows in an MSYS2 (UCRT64) shell that
# can also find Visual C++, make and nasm.
set -euo pipefail

FFMPEG=9.1
FFMPEG_SHA256=1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433
PYAV=19.1.0
PYAV_SHA256=ad3b5d28670c1fe1ea8d4754f723ed9a05748fc882ff1af41455c9c76e6262b8

PYTHON="$1"
mkdir -p "$2"
OUT="$(cd "$2" && pwd)"
if [ -n "${BUILD_DIR:-}" ]; then  # keep the work here, so a second run skips building FFmpeg
  mkdir -p "$BUILD_DIR"
  WORK="$(cd "$BUILD_DIR" && pwd)"
else
  WORK="$(mktemp -d)"
  trap 'rm -rf "$WORK"' EXIT
fi
cd "$WORK"

case "$(uname -s)" in
  Darwin) WINDOWS=0; JOBS="$(sysctl -n hw.ncpu)" ;;
  *)      WINDOWS=1; JOBS="$(nproc)" ;;
esac

fetch() {  # URL, checksum, file
  curl -fsSL -o "$3" "$1"
  local got
  if command -v sha256sum >/dev/null; then got="$(sha256sum "$3")"; else got="$(shasum -a 256 "$3")"; fi
  [ "${got%% *}" = "$2" ] || { echo "$3 is not the file we expected"; exit 1; }
}
fetch "https://ffmpeg.org/releases/ffmpeg-$FFMPEG.tar.xz" "$FFMPEG_SHA256" ffmpeg.tar.xz
fetch "https://files.pythonhosted.org/packages/source/a/av/av-$PYAV.tar.gz" "$PYAV_SHA256" av.tar.gz
tar xf ffmpeg.tar.xz
tar xf av.tar.gz

# No --enable-gpl and no --enable-nonfree. --disable-autodetect keeps out
# anything that happens to be installed on the machine doing the build.
OPTIONS=(--prefix="$WORK/ffmpeg" --enable-shared --disable-static --disable-autodetect
         --disable-programs --disable-doc --disable-debug --disable-network
         --disable-encoders --enable-encoder=mpeg4
         --disable-muxers --enable-muxer=mov,mp4
         --disable-indevs --disable-outdevs)
if [ "$WINDOWS" = 1 ]; then
  OPTIONS+=(--target-os=mingw32 --arch=x86_64 --extra-ldflags=-static-libgcc)
else
  export MACOSX_DEPLOYMENT_TARGET=11.0
  OPTIONS+=(--extra-cflags=-mmacosx-version-min=11.0 --extra-ldflags=-mmacosx-version-min=11.0)
fi
if [ ! -f ffmpeg/finished ]; then
cd "ffmpeg-$FFMPEG"
./configure "${OPTIONS[@]}" | tee configure.txt | grep -i '^License'
grep -q '^License: LGPL' configure.txt || { echo "FFmpeg is not LGPL"; exit 1; }
make -j"$JOBS" >make.txt 2>&1 || { tail -40 make.txt; exit 1; }
make install >/dev/null
cd ..
touch ffmpeg/finished
fi
rm -rf raw tools

"$PYTHON" -m venv tools
if [ "$WINDOWS" = 1 ]; then
  PY="$WORK/tools/Scripts/python.exe"
  "$PY" -m pip install -q "setuptools>=78" "cython>=3.3.0,<4" wheel delvewheel
  LIBS="$(cygpath -m "$WORK/ffmpeg")"
  cp ffmpeg/bin/*.lib ffmpeg/lib/  # FFmpeg puts the .lib files beside its DLLs
  (cd "av-$PYAV" && "$PY" setup.py -q --ffmpeg-dir="$LIBS" bdist_wheel -d ../raw)
  "$PY" -m delvewheel repair --add-path "$LIBS/bin" -w "$(cygpath -m "$OUT")" raw/*.whl
else
  PY="$WORK/tools/bin/python"
  # python.org's Python would otherwise build for both kinds of Mac.
  export ARCHFLAGS="-arch $(uname -m)" _PYTHON_HOST_PLATFORM="macosx-11.0-$(uname -m)"
  "$PY" -m pip install -q delocate
  (cd "av-$PYAV" && PKG_CONFIG_PATH="$WORK/ffmpeg/lib/pkgconfig" "$PY" -m pip wheel -q --no-deps -w ../raw .)
  "$WORK/tools/bin/delocate-wheel" --require-archs "$(uname -m)" -w "$OUT" raw/*.whl
fi
ls -l "$OUT"
