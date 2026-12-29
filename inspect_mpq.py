#!/usr/bin/env python3
"""Read Warcraft III MPQ hash/block tables and identify standard map files.

This tool deliberately inventories files without claiming to decompress payloads.
It supports classic MPQ v0 archives with a user-data header prefix.
"""
from __future__ import annotations
import argparse, csv, struct
from pathlib import Path

MASK = 0xFFFFFFFF

def make_crypt_table():
    table = [0] * 0x500
    seed = 0x00100001
    for i in range(0x100):
        for j in range(5):
            seed = (seed * 125 + 3) % 0x2AAAAB
            hi = (seed & 0xFFFF) << 16
            seed = (seed * 125 + 3) % 0x2AAAAB
            table[i + j * 0x100] = hi | (seed & 0xFFFF)
    return table

CRYPT = make_crypt_table()

def mpq_hash(name: str, kind: int) -> int:
    s1, s2 = 0x7FED7FED, 0xEEEEEEEE
    for ch in name.upper().encode('latin1'):
        s1 = (CRYPT[kind * 0x100 + ch] ^ (s1 + s2)) & MASK
        s2 = (ch + s1 + s2 + ((s2 << 5) & MASK) + 3) & MASK
    return s1

def decrypt(data: bytes, key: int) -> bytes:
    out = bytearray(data)
    s1, s2 = key & MASK, 0xEEEEEEEE
    for pos in range(0, len(out) - 3, 4):
        s2 = (s2 + CRYPT[0x400 + (s1 & 0xFF)]) & MASK
        encrypted = struct.unpack_from('<I', out, pos)[0]
        plain = encrypted ^ ((s1 + s2) & MASK)
        struct.pack_into('<I', out, pos, plain)
        s1 = (((~s1 << 21) + 0x11111111) | (s1 >> 11)) & MASK
        s2 = (plain + s2 + ((s2 << 5) & MASK) + 3) & MASK
    return bytes(out)

STANDARD_NAMES = [
    '(listfile)', '(attributes)', '(signature)', '(patch_metadata)',
    'war3map.w3e', 'war3map.w3i', 'war3map.j', 'war3map.wtg', 'war3map.wct',
    'war3map.doo', 'war3mapUnits.doo', 'war3map.w3u', 'war3map.w3t',
    'war3map.w3a', 'war3map.w3b', 'war3map.w3d', 'war3map.w3h', 'war3map.w3q',
    'war3mapMap.blp', 'war3mapPreview.tga', 'war3map.mmp', 'war3map.shd',
    'war3map.wpm', 'war3map.imp', 'war3mapSkin.txt', 'war3mapExtra.txt',
    'war3map.w3r', 'war3map.w3c', 'war3map.w3s', 'war3map.w3o',
]

def inspect(path: Path):
    blob = path.read_bytes()
    sig = blob.find(b'MPQ\x1a')
    if sig < 0:
        raise ValueError('MPQ signature not found')
    arc = blob[sig:]
    header = struct.unpack_from('<4sIIHHIIII', arc, 0)
    _, header_size, archive_size, version, sector_shift, hash_pos, block_pos, hash_count, block_count = header
    if version != 0:
        raise ValueError(f'Only classic MPQ v0 supported here; found version {version}')
    hashes_raw = decrypt(arc[hash_pos:hash_pos + hash_count * 16], mpq_hash('(hash table)', 3))
    blocks_raw = decrypt(arc[block_pos:block_pos + block_count * 16], mpq_hash('(block table)', 3))
    hashes = [struct.unpack_from('<IIHHI', hashes_raw, i * 16) for i in range(hash_count)]
    blocks = [struct.unpack_from('<IIII', blocks_raw, i * 16) for i in range(block_count)]
    name_map = {}
    for name in STANDARD_NAMES:
        ha, hb = mpq_hash(name, 1), mpq_hash(name, 2)
        for entry in hashes:
            if entry[0] == ha and entry[1] == hb and entry[4] < len(blocks):
                name_map[entry[4]] = name
                break
    rows = []
    for index, (offset, packed, size, flags) in enumerate(blocks):
        if not flags & 0x80000000:
            continue
        rows.append({
            'block_index': index,
            'known_name': name_map.get(index, ''),
            'archive_offset': offset,
            'packed_bytes': packed,
            'unpacked_bytes': size,
            'flags_hex': f'0x{flags:08X}',
            'compressed': bool(flags & 0x00000200),
            'encrypted': bool(flags & 0x00010000),
        })
    metadata = {
        'archive_path': str(path), 'file_bytes': len(blob), 'mpq_base_offset': sig,
        'header_size': header_size, 'archive_size_field': archive_size,
        'format_version': version, 'sector_shift': sector_shift,
        'hash_entries': hash_count, 'block_entries': block_count,
        'occupied_hash_entries': sum(1 for h in hashes if h[4] < len(blocks)),
        'recognized_standard_files': len(name_map),
    }
    return metadata, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('map_file', type=Path)
    ap.add_argument('--csv', type=Path, default=Path('mpq_inventory.csv'))
    args = ap.parse_args()
    meta, rows = inspect(args.map_file)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with args.csv.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else [])
        if rows:
            w.writeheader(); w.writerows(rows)
    for k, v in meta.items(): print(f'{k}: {v}')
    print(f'inventory_csv: {args.csv}')
    print('recognized_files:')
    for r in rows:
        if r['known_name']:
            print(f"  {r['known_name']}: {r['unpacked_bytes']} bytes (packed {r['packed_bytes']}, flags {r['flags_hex']})")

if __name__ == '__main__': main()
