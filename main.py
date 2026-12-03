#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entry program.

Writes the single entry image to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
Stdlib only, no network. Deterministic: the output is a byte-exact copy of
entry.png shipped in this repository.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    if not SOURCE.is_file():
        print(f"missing source image: {SOURCE}", file=sys.stderr)
        return 1
    expected = sha256(SOURCE)
    shutil.copyfile(SOURCE, dest)
    actual = sha256(dest)
    if actual != expected:
        print(
            f"sha256 mismatch: copied {actual}, expected {expected}",
            file=sys.stderr,
        )
        return 1
    size = dest.stat().st_size
    # Gate sanity: the entry must be a whole JPEG under the 1 MiB cap.
    with open(dest, "rb") as f:
        magic = f.read(2)
    if magic != b"\xff\xd8":
        print("output is not a JPEG (bad magic bytes)", file=sys.stderr)
        return 1
    if size > 1_048_576:
        print(f"output too large: {size} bytes > 1 MiB", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({size} bytes, sha256 {actual})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
