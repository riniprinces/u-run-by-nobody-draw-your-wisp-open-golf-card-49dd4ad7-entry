#!/usr/bin/env python3
"""Deliver The Wisp Open golf card for princeskura.

The artwork (entry.png, rendered ahead of time by render.py) sits next to
this file: a cream clubhouse scorecard on deep-green links, glowing wisp
orbs, a gold flagstick, ten solved holes with their program sizes counted
as strokes, and a 2,442-byte total against a par of 3,540.

This program's only job is delivery. It validates that the bundled image
really is a 1024x1024 PNG no larger than 1 MiB, then copies it to
/output/entry.png, creating that directory when needed. If /output cannot
be created (for example when running locally without permission), it falls
back to an output/ folder beside this file so the result is never lost.

Standard library only: no third-party imports, no network, no arguments.
Exit code 0 means the card was written; anything else means it was not.
"""

import os
import shutil
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IMAGE_NAME = "entry.png"


def source_path():
    """Absolute path of the bundled card image, next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, IMAGE_NAME)


def read_png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk.

    Raises ValueError when the file is not a PNG at all, so a stray or
    truncated asset fails loudly instead of being shipped as the entry.
    """
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError("bundled entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("bundled entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate_card(path):
    """Check existence, size cap, and exact dimensions of the card."""
    if not os.path.isfile(path):
        raise FileNotFoundError("entry.png not found next to main.py")
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError("bundled entry.png is empty")
    if size > MAX_BYTES:
        raise ValueError(
            "bundled entry.png is %d bytes, over the 1 MiB limit" % size)
    width, height = read_png_dimensions(path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "bundled entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    return size


def choose_output_dir():
    """Prefer /output; fall back to ./output beside this script."""
    preferred = "/output"
    try:
        os.makedirs(preferred, exist_ok=True)
        if os.path.isdir(preferred) and os.access(preferred, os.W_OK):
            return preferred
    except OSError:
        pass
    here = os.path.dirname(os.path.abspath(__file__))
    fallback = os.path.join(here, "output")
    os.makedirs(fallback, exist_ok=True)
    return fallback


def deliver(source):
    """Copy the validated card into place and report where it landed."""
    target = os.path.join(choose_output_dir(), IMAGE_NAME)
    if os.path.abspath(source) != os.path.abspath(target):
        shutil.copyfile(source, target)
    return target


def main():
    source = source_path()
    try:
        size = validate_card(source)
        target = deliver(source)
    except (OSError, ValueError) as error:
        print("could not deliver golf card: %s" % error, file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d)"
          % (target, size, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
