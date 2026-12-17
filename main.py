"""Night Shift Operator: Retro-Futuristic Mission Patch.

The illustration card (patch.jpg, 1024x1024, built by make_patch.py in
this repository) is handed to the grader as /output/entry.png; this
entrypoint prints that path. Standard library only.
"""

import os
import shutil


def jpeg_size(data):
    """Read (width, height) from a JPEG's start-of-frame marker."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2  # standalone markers have no length field
            continue
        i += 2 + int.from_bytes(data[i + 2 : i + 4], "big")
    raise ValueError("no JPEG start-of-frame marker found")


def validate(path):
    """A square patch card of at most 1024x1024 and 1 MiB."""
    if not os.path.isfile(path):
        raise ValueError("patch.jpg is missing from the repository")
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("patch.jpg is not a JPEG image")
    width, height = jpeg_size(data)
    if width != height or width > 1024:
        raise ValueError(f"patch is {width}x{height}, not square <=1024")
    if len(data) > 1_048_576:
        raise ValueError(f"patch is {len(data)} bytes, over the 1 MiB cap")
    return len(data)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    patch = os.path.join(here, "patch.jpg")
    validate(patch)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "entry.png")
        shutil.copyfile(patch, out)
    except OSError:
        out_dir = os.path.join(here, "output")
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "entry.png")
        shutil.copyfile(patch, out)
    print(out)


if __name__ == "__main__":
    main()
