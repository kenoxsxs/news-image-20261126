#!/usr/bin/env python3
"""Entrypoint for the news-image-20261126 make.fun entry.

The front page was drawn offline during the build (draw.py stays in the
repo as the record of how it was made) and ships here as entry.png: an
illustrated newspaper summing up Thursday 26 November 2026 in 27
stories across 10 regions and 14 fields, with drawn scenes, a world
map, a UTC timeline strip, a Judge Note, BY THE NUMBERS and LOOK AHEAD
boxes, and a DATE CHECK box.

This script draws nothing. It only copies the finished image, byte for
byte, into the directory named by MAKEFUN_OUTPUT_DIR (or ./output when
that variable is unset). Before copying it checks the file is really a
PNG of exactly 1024 by 1024 pixels; after writing it reads the copy
back and proves the bytes match. Standard library only (hashlib, os,
struct, sys, pathlib) — no Pillow, no network, no drawing — so it runs
identically in the make.fun sandbox, which has no third-party packages.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IHDR_TAG = b"IHDR"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576


def fail(message):
    """Report a problem on stderr and stop with a non-zero status."""
    print("error: %s" % message, file=sys.stderr)
    raise SystemExit(1)


def read_source():
    """Load entry.png from beside this script and validate it."""
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        fail("entry.png not found next to main.py")

    data = source.read_bytes()
    if len(data) < 24:
        fail("entry.png is too short to be a PNG (%d bytes)" % len(data))
    if data[:8] != PNG_SIGNATURE:
        fail("entry.png does not start with the PNG signature")
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))

    # PNG layout: 8-byte signature, then the first chunk: 4-byte length,
    # 4-byte type, then the chunk data. The first chunk must be IHDR and
    # its first eight data bytes are width and height, big-endian uint32.
    chunk_type = data[12:16]
    if chunk_type != IHDR_TAG:
        fail("first PNG chunk is %r, expected IHDR" % chunk_type)
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("entry.png is %dx%d, expected %dx%d"
             % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    return data


def copy_to_output(data):
    """Write data to the output entry.png and verify the copy."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(".", "output")
    destination = Path(out_dir) / "entry.png"
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("wb") as handle:
        handle.write(data)
        handle.flush()

    if destination.stat().st_size != len(data):
        fail("output entry.png is %d bytes, expected %d"
             % (destination.stat().st_size, len(data)))

    written = destination.read_bytes()
    if written != data:
        fail("output entry.png does not match the source bytes")
    return destination


def main():
    data = read_source()
    destination = copy_to_output(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)"
          % (destination, len(data), digest))


if __name__ == "__main__":
    main()
