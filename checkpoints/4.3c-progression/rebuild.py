#!/usr/bin/env python3
"""Rebuild and verify the exact offline progression checkpoint."""
import gzip, hashlib, json, re, subprocess, tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / "manifest.json").read_text())
def digest(data): return hashlib.sha256(data).hexdigest()
parts = []
for record in manifest["parts"]:
    path = root / "parts" / record["name"]
    data = path.read_bytes()
    assert len(data) == record["bytes"] and digest(data) == record["sha256"], path
    parts.append(data)
packed = b"".join(parts)
assert len(packed) == manifest["compressed_bytes"]
assert digest(packed) == manifest["compressed_sha256"]
game = gzip.decompress(packed)
assert len(game) == manifest["bytes"] and digest(game) == manifest["sha256"]
text = game.decode("utf8")
scripts = re.findall(r"<script\b([^>]*)>(.*?)</script>", text, re.I | re.S)
archive = [body for attrs,body in scripts if 'id="consolidated-source-archive"' in attrs]
assert len(archive) == 1
import base64
records = json.loads(gzip.decompress(base64.b64decode(archive[0])))
assert len(records) == 444
raw = [v for k,v in records.items() if re.fullmatch(r"conversion/raw/block_\d{3}\.bin",k)]
assert len(raw) == 108
ledger=json.loads((root/"archive_verification.json").read_text())
assert len(ledger["raw_block_ledger"]) == 108
for item in ledger["raw_block_ledger"]:
    data=base64.b64decode(records[item["key"]]["content"])
    assert len(data)==item["bytes"] and digest(data)==item["sha256"],item["key"]
with tempfile.TemporaryDirectory() as tmp:
    code=[body for attrs,body in scripts if "application/octet-stream" not in attrs.lower()]
    assert len(code)==2
    for i, body in enumerate(code):
        p=Path(tmp)/f"inline-{i}.js";p.write_text(body)
        subprocess.run(["node","--check",str(p)],check=True)
out=root.parent.parent/manifest["filename"]
assert out.name=="I_Am_Legend_Progression.html"
out.write_bytes(game)
print(f"Verified {len(raw)} source blocks; {len(records)} archive entries; rebuilt {out.name}: {digest(game)}")
