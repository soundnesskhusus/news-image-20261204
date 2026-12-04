#!/usr/bin/env python3
"""Entrypoint for the 4 December 2026 world-news image.

The picture itself was drawn earlier in this session and is stored in
the repository as entry.png. This program does not draw anything: it
checks that stored picture thoroughly and delivers an exact copy of
it to MAKEFUN_OUTPUT_DIR. Standard library only, so it runs in any
plain Python 3 install, including the grader's minimal image.

Checks, in order:
  * entry.png sits next to this file (found through __file__, never
    through the working directory, which the grader sets to /).
  * the file is at most 1 MiB and starts with the PNG signature.
  * every chunk's CRC matches, and an IEND chunk terminates the file.
  * the IHDR describes a 1024x1024, 8-bit image, colour type 2 (RGB)
    or 6 (RGBA).
  * the IDAT payloads inflate cleanly and yield exactly one filtered
    scanline per row, so the image data is intact, not just present.
  * the copy written to the output directory reads back byte-identical.

Any failed check exits non-zero with a plain message on stderr.
"""

import hashlib
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
SIDE = 1024
BYTES_PER_PIXEL = {2: 3, 6: 4}


def fail(reason):
    """Abort with a plain message and a non-zero exit code."""
    print("INVALID: " + reason, file=sys.stderr)
    sys.exit(1)


def read_source():
    """Read entry.png and check its size and signature."""
    try:
        with open(SOURCE, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read entry.png next to main.py: " + str(exc))
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if len(data) < 8 or data[:8] != MAGIC:
        fail("entry.png does not start with the PNG signature")
    return data


def inspect_chunks(data):
    """Walk the chunk list, verifying CRCs and reading the IHDR.

    Returns (width, height, colour_type, idat_bytes). Raises through
    fail() on the first problem found.
    """
    pos = 8
    width = height = None
    depth = None
    colour = None
    idat = bytearray()
    saw_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            fail("truncated chunk header at offset %d" % pos)
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body_start = pos + 8
        body_end = body_start + length
        if body_end + 4 > len(data):
            fail("chunk %r overruns the file" % ctype.decode("latin-1"))
        body = data[body_start:body_end]
        stored_crc, = struct.unpack(">I", data[body_end:body_end + 4])
        actual_crc = zlib.crc32(ctype)
        actual_crc = zlib.crc32(body, actual_crc)
        if stored_crc != (actual_crc & 0xFFFFFFFF):
            fail("CRC mismatch in chunk %r" % ctype.decode("latin-1"))
        if ctype == b"IHDR":
            if length != 13:
                fail("IHDR is %d bytes, expected 13" % length)
            width, height, depth, colour = struct.unpack(">IIBB", body[:10])
        elif ctype == b"IDAT":
            idat += body
        elif ctype == b"IEND":
            saw_iend = True
            break
        pos = body_end + 4
    if width is None:
        fail("no IHDR chunk found")
    if not saw_iend:
        fail("no IEND chunk found")
    if (width, height) != (SIDE, SIDE):
        fail("image is %dx%d, expected 1024x1024" % (width, height))
    if depth != 8:
        fail("bit depth is %d, expected 8" % depth)
    if colour not in BYTES_PER_PIXEL:
        fail("colour type is %d, expected 2 (RGB) or 6 (RGBA)" % colour)
    return width, height, colour, bytes(idat)


def check_image_data(idat, width, height, colour):
    """Inflate the IDAT stream and confirm its size matches the IHDR."""
    channels = BYTES_PER_PIXEL[colour]
    row_bytes = 1 + width * channels
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        fail("IDAT payload does not inflate: " + str(exc))
    if len(raw) != height * row_bytes:
        fail("inflated image data is %d bytes, expected %d"
             % (len(raw), height * row_bytes))


def deliver(data):
    """Write entry.png to the output directory and prove it landed."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory %r: %s" % (out_dir, exc))
    target = os.path.join(out_dir, "entry.png")
    try:
        with open(target, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail("cannot write %r: %s" % (target, exc))
    try:
        with open(target, "rb") as handle:
            landed = handle.read()
    except OSError as exc:
        fail("cannot re-read %r: %s" % (target, exc))
    if landed != data:
        fail("copy in output directory differs from entry.png")
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (target, len(data), digest))


def main():
    data = read_source()
    width, height, colour, idat = inspect_chunks(data)
    check_image_data(idat, width, height, colour)
    deliver(data)


if __name__ == "__main__":
    main()
