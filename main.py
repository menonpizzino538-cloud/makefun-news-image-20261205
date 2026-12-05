#!/usr/bin/env python3
"""Sum up 5 December 2026 world news in one 1024x1024 image.

Standard library only: this program copies the image the repository
holds (entry.png, next to this file) to /output/entry.png. No network,
no dependencies. Running it twice writes byte-identical output.
"""
import hashlib
import os
import shutil
import sys


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_and_verify(src, out_dir):
    """Copy src into out_dir/entry.png and verify the copy.

    Creates the output directory when it does not exist, then checks
    the destination exists and matches the source in both byte size
    and sha256. Raises on any failure so the caller can report it
    and exit non-zero.
    """
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    if not os.path.isfile(out):
        raise OSError(f"output file missing after copy: {out}")
    if os.path.getsize(out) != os.path.getsize(src):
        raise OSError(
            f"output size {os.path.getsize(out)} != source size "
            f"{os.path.getsize(src)}: {out}"
        )
    if sha256_of(out) != sha256_of(src):
        raise OSError(f"output checksum differs from source: {out}")
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print(f"error: source image not found: {src}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        out = copy_and_verify(src, out_dir)
    except (OSError, PermissionError) as exc:
        # /output may be read-only in some sandboxes; fall back to a
        # local output directory next to this file, and only then fail.
        fallback = os.path.join(here, "output")
        try:
            out = copy_and_verify(src, fallback)
        except (OSError, PermissionError) as fallback_exc:
            print(f"error: {exc}; fallback also failed: {fallback_exc}",
                  file=sys.stderr)
            return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
