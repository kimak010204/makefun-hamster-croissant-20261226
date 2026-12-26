#!/usr/bin/env python3
"""Copy the wordless hamster picture to the make.fun output directory."""

import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB gate limit
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"missing entry image: {source}", file=sys.stderr)
        return 1

    data = source.read_bytes()
    if not data:
        print("entry.png is empty", file=sys.stderr)
        return 1
    is_png = data.startswith(PNG_MAGIC) and data.endswith(b"IEND\xaeB`\x82")
    is_jpeg = data.startswith(JPEG_MAGIC) and data.endswith(b"\xff\xd9")
    if not (is_png or is_jpeg):
        print("entry.png is not a whole PNG or JPEG image", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"entry.png is {len(data)} bytes, over the 1 MiB limit", file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination = output_dir / "entry.png"
    if destination.resolve() == source:
        print("refusing to write into the repository", file=sys.stderr)
        return 1
    output_dir.mkdir(parents=True, exist_ok=True)
    # Write via a sibling temp file so a partial copy never looks complete.
    temporary = output_dir / ".entry.png.tmp"
    temporary.write_bytes(data)
    temporary.replace(destination)
    print(f"wrote {destination} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
