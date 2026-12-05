#!/usr/bin/env python3
"""Deliver the pre-rendered 12-04 news poster to the grading output dir.

The poster itself is a fixed asset (entry.png) baked into this repo at
build time. This script is only the delivery step: locate the asset next
to this file, copy it into the directory the grader expects, and prove
the copy arrived intact by checking its size and SHA-256 digest.

Only the standard library is used, and nothing here touches the network.
"""

import hashlib
import os
import shutil
import sys

# What the copied poster must look like, byte for byte.
EXPECTED_SIZE = 233807
EXPECTED_SHA256 = (
    "d0300ff641a80f9442ec2bbdd6168014977c83ed630449ba9062f0c426d2d021"
)

ASSET_NAME = "entry.png"


def script_dir():
    """Directory holding this script, independent of the caller's cwd."""
    return os.path.dirname(os.path.abspath(__file__))


def digest_file(path):
    """SHA-256 hex digest of a file, streamed in small chunks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def fail(message):
    """Report a fatal problem on stderr and stop with a nonzero code."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    source_path = os.path.join(script_dir(), ASSET_NAME)

    if not os.path.isfile(source_path):
        fail(f"missing asset next to script: {source_path}")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory {out_dir}: {exc}")

    dest_path = os.path.join(out_dir, ASSET_NAME)
    try:
        shutil.copyfile(source_path, dest_path)
    except OSError as exc:
        fail(f"cannot copy {source_path} to {dest_path}: {exc}")

    actual_size = os.path.getsize(dest_path)
    if actual_size != EXPECTED_SIZE:
        fail(
            f"size mismatch for {dest_path}: "
            f"expected {EXPECTED_SIZE} bytes, got {actual_size}"
        )

    actual_digest = digest_file(dest_path)
    if actual_digest != EXPECTED_SHA256:
        fail(
            f"sha256 mismatch for {dest_path}: "
            f"expected {EXPECTED_SHA256}, got {actual_digest}"
        )

    print(
        f"wrote {dest_path} "
        f"({actual_size} bytes, sha256 {actual_digest[:12]}...)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
