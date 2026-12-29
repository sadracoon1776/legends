#!/usr/bin/env python3
"""Inspect the original Warcraft III WPM payload without guessing its semantics.

The workbench ZIP is the canonical source. This tool validates the MP3W header,
dimensions, byte count, and raw flag histogram. It deliberately does not assign
walkability meanings or choose an axis orientation.
"""
from __future__ import annotations

import argparse
import json
import struct
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath


EXPECTED_FLAGS = {
    0: 896,
    8: 13228,
    10: 101872,
    64: 503292,
    72: 159558,
    96: 7620,
    202: 133366,
    206: 128684,
    234: 44,
    238: 16,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--export-grid",
        metavar="PATH",
        help="write the validated raw cell bytes to PATH for analysis",
    )
    parser.add_argument(
        "workbench",
        nargs="?",
        default="I_Am_Legend_Source_Workbench.zip",
        help="canonical source workbench ZIP",
    )
    args = parser.parse_args()

    with zipfile.ZipFile(args.workbench) as archive:
        matches = [
            name for name in archive.namelist()
            if PurePosixPath(name).name.lower() == "war3map.wpm"
        ]
        if len(matches) != 1:
            raise SystemExit(
                f"Expected exactly one war3map.wpm in {args.workbench}; found {len(matches)}"
            )
        member = matches[0]
        raw = archive.read(member)

    if len(raw) < 12 or raw[:4] != b"MP3W":
        raise SystemExit("Invalid WPM payload: expected MP3W header")
    version, width, height = struct.unpack_from("<III", raw, 4)
    expected_size = width * height
    # This recovered map has a four-byte opaque extension after the standard header.
    # The preserved flag histogram independently identifies the grid beginning at byte 16.
    header_extension = raw[12:16]
    flags = raw[16:16 + expected_size]
    trailer = raw[16 + expected_size:]
    if version != 0:
        raise SystemExit(f"Unexpected WPM version: {version}")
    if (width, height) != (1024, 1024):
        raise SystemExit(f"Unexpected WPM dimensions: {width}x{height}")
    if len(flags) != expected_size:
        raise SystemExit("WPM cell payload length mismatch")
    if len(header_extension) != 4:
        raise SystemExit("Recovered WPM header extension is missing or truncated")
    if trailer:
        raise SystemExit(f"Unexpected trailing WPM bytes: {len(trailer)}")

    if args.export_grid:
        Path(args.export_grid).write_bytes(flags)

    counts = Counter(flags)
    if dict(counts) != EXPECTED_FLAGS:
        raise SystemExit(
            "Raw WPM flag histogram differs from the preserved source audit: "
            f"{dict(sorted(counts.items()))}"
        )

    print(json.dumps({
        "source_member": member,
        "format": "MP3W",
        "version": version,
        "width": width,
        "height": height,
        "cell_count": len(flags),
        "opaque_header_extension_hex": header_extension.hex(),
        "raw_flag_counts": {
            str(value): counts[value] for value in sorted(counts)
        },
        "interpretation": (
            "Raw source bytes validated. Row/axis orientation and flag meanings "
            "remain unverified; this output is not collision truth."
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
