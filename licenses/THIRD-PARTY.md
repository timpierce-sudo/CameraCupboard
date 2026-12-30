# Other people's software in Camera Cupboard

The apps include the software below. Camera Cupboard uses the LGPL libraries
unchanged, as separate library files inside the app, so you can replace them
with your own builds.

| Software | Used for | License | Source |
|---|---|---|---|
| FFmpeg 9.1 | reading videos | LGPL 2.1 or later ([text](LGPL-2.1.txt)) | <https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz> |
| PyAV 19.1.0 | FFmpeg from Python | BSD 3-Clause | <https://pypi.org/project/av/19.1.0/> |
| libheif | reading HEIC photos | LGPL 3 ([text](LGPL-3.0.txt), with [GPL 3](GPL-3.0.txt), which it refers to) | <https://github.com/strukturag/libheif> |
| libde265 | reading HEIC photos | LGPL 3 (same texts) | <https://github.com/strukturag/libde265> |
| pi-heif | libheif from Python | BSD 3-Clause | <https://pypi.org/project/pi-heif/> |
| Pillow | pictures | MIT-CMU | <https://pypi.org/project/pillow/> |
| holidays | public holidays | MIT | <https://pypi.org/project/holidays/> |
| python-dateutil | dates | Apache 2.0 and BSD | <https://pypi.org/project/python-dateutil/> |
| Python, Tcl/Tk | running the app and its window | PSF License, Tcl/Tk License | <https://www.python.org>, <https://www.tcl.tk> |

FFmpeg is built by `tools/build_video_library.sh`, which lists the exact
options. No GPL parts (such as x264 and x265) are included. The GPL 3 text is
here only because the LGPL 3 is written as an addition to it.
