#!/usr/bin/env python3
"""Build the compact source WPM no-walk payload into the standalone HTML game.

The original WPM remains preserved in the workbench ZIP. This deterministic
builder extracts only the documented 0x02 no-walk bit, run-length encodes it,
and embeds it in both identical HTML launch files.
"""
from __future__ import annotations

import base64
import re
import struct
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath


WORKBENCH = Path("I_Am_Legend_Source_Workbench.zip")
GAME_FILES = (Path("I_Am_Legend.html"), Path("index.html"))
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
WIDTH = HEIGHT = 1024
CELL_COUNT = WIDTH * HEIGHT
PAYLOAD_PATTERN = re.compile(
    r"const SOURCE_PATHING_RLE_B64='[^']*';"
)


def read_wpm() -> tuple[bytes, bytes]:
    with zipfile.ZipFile(WORKBENCH) as archive:
        members = [
            name for name in archive.namelist()
            if PurePosixPath(name).name.lower() == "war3map.wpm"
        ]
        if len(members) != 1:
            raise SystemExit(f"Expected one war3map.wpm, found {len(members)}")
        raw = archive.read(members[0])
    if len(raw) < 16 or raw[:4] != b"MP3W":
        raise SystemExit("Invalid MP3W source header")
    version, width, height = struct.unpack_from("<III", raw, 4)
    if (version, width, height) != (0, WIDTH, HEIGHT):
        raise SystemExit(f"Unexpected WPM header: {(version, width, height)}")
    extension = raw[12:16]
    flags = raw[16:16 + CELL_COUNT]
    if len(flags) != CELL_COUNT or raw[16 + CELL_COUNT:]:
        raise SystemExit("WPM payload size does not match the validated 1024x1024 grid")
    if extension != bytes.fromhex("00040000"):
        raise SystemExit(f"Unexpected opaque WPM extension: {extension.hex()}")
    if dict(Counter(flags)) != EXPECTED_FLAGS:
        raise SystemExit("WPM raw flag histogram differs from the source audit")
    return extension, flags


def encode_no_walk(flags: bytes) -> str:
    # One bit of meaning per cell: 1 means the documented 0x02 no-walk flag is set.
    blocked = (1 if value & 0x02 else 0 for value in flags)
    iterator = iter(blocked)
    current = next(iterator)
    run_length = 0
    packed = bytearray()

    def flush(value: int, length: int) -> None:
        while length:
            part = min(length, 32768)
            word = (part - 1) | (0x8000 if value else 0)
            packed.extend(struct.pack("<H", word))
            length -= part

    for value in iterator:
        if value == current and run_length < 32768:
            run_length += 1
        else:
            flush(current, run_length)
            current = value
            run_length = 1
    flush(current, run_length)

    # Decode once here so a malformed run stream can never be embedded.
    decoded = bytearray(CELL_COUNT)
    cursor = 0
    for offset in range(0, len(packed), 2):
        word = struct.unpack_from("<H", packed, offset)[0]
        count = (word & 0x7FFF) + 1
        value = word >> 15
        decoded[cursor:cursor + count] = bytes([value]) * count
        cursor += count
    expected = bytes(1 if value & 0x02 else 0 for value in flags)
    if cursor != CELL_COUNT or decoded != expected:
        raise SystemExit("RLE round-trip verification failed")
    return base64.b64encode(packed).decode("ascii")


def main() -> None:
    extension, flags = read_wpm()
    payload = encode_no_walk(flags)
    replacement = f"const SOURCE_PATHING_RLE_B64='{payload}';"
    for path in GAME_FILES:
        html = path.read_text(encoding="utf-8")
        if not PAYLOAD_PATTERN.search(html):
            raise SystemExit(f"Pathing payload insertion point missing from {path}")
        html = PAYLOAD_PATTERN.sub(replacement, html, count=1)
        path.write_text(html, encoding="utf-8")
    if GAME_FILES[0].read_bytes() != GAME_FILES[1].read_bytes():
        raise SystemExit("Generated game entry points are not byte-identical")
    print(
        f"Embedded {CELL_COUNT} source WPM no-walk cells "
        f"({len(payload)} base64 characters; opaque extension {extension.hex()})."
    )


if __name__ == "__main__":
    main()
