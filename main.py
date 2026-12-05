#!/usr/bin/env python3
"""Evening Edition entrypoint: copy the pre-rendered front page out.

The grader runs this file with stock python3 -P -s and no Pillow, so
this module uses only the standard library (os, sys, hashlib, struct,
zlib). It never draws anything: entry.png is rendered in-session by
draw.py and shipped in the repository. This file only checks the PNG
is well formed and copies it byte-for-byte to MAKEFUN_OUTPUT_DIR.
"""
import hashlib
import os
import struct
import sys
import zlib

EXPECTED_W = 1024
EXPECTED_H = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def here():
    """Directory holding this file (and entry.png), never the cwd."""
    return os.path.dirname(os.path.abspath(__file__))


def fail(msg):
    sys.stderr.write("main.py: %s\n" % msg)
    return 1


def read_png(path):
    """Read entry.png and validate its structure; return the raw bytes."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return None, "cannot read %s: %s" % (path, exc)
    if len(data) < 8 or data[:8] != PNG_MAGIC:
        return None, "not a PNG file (bad magic)"
    pos = 8
    seen_ihdr = False
    seen_iend = False
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return None, "truncated chunk %r" % ctype
        body = data[pos + 8:pos + 8 + length]
        stored_crc, = struct.unpack(">I", data[pos + 8 + length:end])
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != stored_crc:
            return None, "bad CRC in chunk %r" % ctype
        if ctype == b"IHDR":
            if length != 13:
                return None, "bad IHDR length"
            w, h, depth, colour = struct.unpack(">IIBB", body[:10])
            if (w, h) != (EXPECTED_W, EXPECTED_H):
                return None, "expected 1024x1024, got %dx%d" % (w, h)
            if depth != 8 or colour != 2:
                return None, "expected 8-bit RGB, got depth %d colour %d" % (
                    depth, colour)
            seen_ihdr = True
        elif ctype == b"IEND":
            seen_iend = True
            break
        pos = end
    if not seen_ihdr:
        return None, "missing IHDR chunk"
    if not seen_iend:
        return None, "missing IEND chunk"
    return data, None


def out_dir():
    """Where the grader wants the output; created if missing."""
    target = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    if not os.path.isabs(target):
        target = os.path.join(os.getcwd(), target)
    return target


def main(argv):
    src = os.path.join(here(), "entry.png")
    data, err = read_png(src)
    if err is not None:
        return fail(err)
    dest_dir = out_dir()
    try:
        os.makedirs(dest_dir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output dir %s: %s" % (dest_dir, exc))
    dest = os.path.join(dest_dir, "entry.png")
    try:
        with open(dest, "wb") as fh:
            fh.write(data)
    except OSError as exc:
        return fail("cannot write %s: %s" % (dest, exc))
    digest = hashlib.sha256(data).hexdigest()
    sys.stdout.write("copied entry.png (%d bytes, sha256 %s) to %s\n"
                     % (len(data), digest, dest))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
