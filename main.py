#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — entrypoint.

Copies the shipped entry.png (drawn from code by render.py) to the
grader's output directory. Stdlib only, deterministic.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def png_size(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG")
    if not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("entry.png is truncated (no IEND trailer)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    width, height = png_size(src)
    size = os.path.getsize(src)
    assert width <= 1024 and height <= 1024, "image too large: %dx%d" % (width, height)
    assert size <= 1048576, "image over 1 MiB: %d bytes" % size
    shutil.copyfile(src, dst)
    print("wrote %s (%dx%d, %d bytes)" % (dst, width, height, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
