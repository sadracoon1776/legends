#!/usr/bin/env python3
"""Verify recovered source bundles are byte-reproducible across filesystem mtimes."""
import os
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import recover_anonymous_mpq_assets as recovery


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    source = root / "payload.txt"
    source.write_bytes(b"source bundle determinism\n")
    archives = [root / "first.zip", root / "second.zip"]

    for index, archive_path in enumerate(archives):
        os.utime(source, (1_000_000_000 + index * 100_000, 1_000_000_000 + index * 100_000))
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            recovery.write_zip_file(archive, source, "recovered/payload.txt")
            recovery.write_zip_bytes(archive, "manifest.json", b'{"stable": true}')

    assert archives[0].read_bytes() == archives[1].read_bytes(), "ZIP output changed with source mtime"
    with zipfile.ZipFile(archives[0]) as archive:
        assert all(item.date_time == (1980, 1, 1, 0, 0, 0) for item in archive.infolist())
        assert archive.read("recovered/payload.txt") == b"source bundle determinism\n"

print("Verified recovered asset ZIP output is byte-reproducible and uses fixed entry timestamps.")
