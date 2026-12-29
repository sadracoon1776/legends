#!/usr/bin/env python3
"""Recover anonymous assets from the preserved I Am Legend MPQ archive.

Filenames are assigned only after an exact MPQ hash-table or original object-
manifest match. Unresolved blocks retain numeric IDs and explicit failures.
"""
from __future__ import annotations
import argparse, base64, csv, gzip, hashlib, io, json, re, shutil, struct, subprocess, sys, tempfile, zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXISTS, ENCRYPTED = 0x80000000, 0x00010000

def write_zip_bytes(bundle: zipfile.ZipFile, arcname: str | Path, data: bytes):
    """Write a reproducible ZIP entry independent of filesystem timestamps."""
    info = zipfile.ZipInfo(Path(arcname).as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    bundle.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

def write_zip_file(bundle: zipfile.ZipFile, path: Path, arcname: str | Path):
    write_zip_bytes(bundle, arcname, path.read_bytes())


def load_records(path: Path):
    html = path.read_text(encoding="utf-8")
    match = re.search(r"""<script[^>]*id=["']consolidated-source-archive["'][^>]*>(.*?)</script>""", html, re.S | re.I)
    if not match:
        raise ValueError("Consolidated source archive payload is missing")
    return json.loads(gzip.decompress(base64.b64decode(match.group(1).strip())))


def mdx_info(data: bytes, mpq, index: int):
    chunks, pos = [], 4
    while data.startswith(b"MDLX") and pos + 8 <= len(data):
        tag = data[pos:pos+4].decode("ascii", "replace")
        size = struct.unpack_from("<I", data, pos+4)[0]
        end = pos + 8 + size
        if end > len(data):
            break
        chunks.append((tag, data[pos+8:end])); pos = end
    modl = next((v for t, v in chunks if t == "MODL"), b"")
    internal = modl[:80].split(b"\0", 1)[0].decode("latin1", "replace")
    tex = next((v for t, v in chunks if t == "TEXS"), b"")
    textures = []
    for pos in range(0, len(tex), 268):
        rec = tex[pos:pos+268]
        if len(rec) != 268:
            continue
        path = rec[4:264].split(b"\0", 1)[0].decode("latin1", "replace")
        if path:
            target = mpq.lookup(path)
            textures.append({"path": path, "block_index": target, "hash_match": target is not None})
    resolved = None
    for ext in (".mdx", ".mdl"):
        for prefix in ("", "war3mapImported\\"):
            candidate = prefix + internal + ext
            if mpq.lookup(candidate) == index:
                resolved = candidate; break
        if resolved:
            break
    return {"block_index": index, "internal_name": internal, "resolved_path": resolved,
            "resolution_method": "exact_mpq_hash_lookup" if resolved else None,
            "textures": textures, "chunk_tags": [t for t, _ in chunks]}


def blp_to_png(data: bytes, dest: Path):
    if data[:4] != b"BLP1":
        raise ValueError("not a BLP1 texture")
    compression, _flags, width, height, _kind, _subkind = struct.unpack_from("<6I", data, 4)
    if compression != 0:
        raise ValueError(f"unsupported BLP1 compression {compression}")
    header_size = struct.unpack_from("<I", data, 156)[0]
    offset, size = struct.unpack_from("<I", data, 28)[0], struct.unpack_from("<I", data, 92)[0]
    from PIL import Image
    image = Image.open(io.BytesIO(data[160:160+header_size] + data[offset:offset+size]))
    image.load(); image.convert("RGBA").save(dest)
    return {"width": width, "height": height, "png": dest.name}


def wav_info(data: bytes, block_index: int):
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return None
    pos, fmt, data_bytes, extra = 12, None, 0, b""
    while pos + 8 <= len(data):
        tag = data[pos:pos+4]
        size = struct.unpack_from("<I", data, pos+4)[0]
        chunk = data[pos+8:pos+8+size]
        if len(chunk) != size:
            break
        if tag == b"fmt " and size >= 16:
            fmt = struct.unpack_from("<HHIIHH", chunk, 0)
            extra = chunk[16:]
        elif tag == b"data":
            data_bytes = size
        pos += 8 + size + (size & 1)
    if not fmt:
        return None
    tag, channels, rate, avg_bytes, align, bits = fmt
    duration = (data_bytes / avg_bytes) if avg_bytes else None
    samples_per_block = None
    if tag == 0x11 and len(extra) >= 4:
        samples_per_block = struct.unpack_from("<H", extra, 2)[0]
        if align and rate:
            duration = ((data_bytes + align - 1) // align) * samples_per_block / rate
    return {"block_index": block_index, "file": f"block_{block_index:03d}.wav",
            "format_tag": f"0x{tag:04X}", "channels": channels, "sample_rate": rate,
            "average_bytes_per_second": avg_bytes, "block_align": align,
            "bits_per_sample": bits, "samples_per_block": samples_per_block,
            "data_bytes": data_bytes, "duration_seconds": duration,
            "sha256": hashlib.sha256(data).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-archive-html", type=Path, default=ROOT / "I_Am_Legend_Source_Archive.html")
    ap.add_argument("--object-manifest", type=Path, default=ROOT / "source_object_manifest.json")
    ap.add_argument("--out", type=Path, default=Path("/tmp/iamlegend-anonymous-assets"))
    ap.add_argument("--report-out", type=Path)
    ap.add_argument("--bundle", type=Path)
    ap.add_argument("--no-png", action="store_true")
    args = ap.parse_args()

    records = load_records(args.source_archive_html)
    original = records.get("original_source/I am Legend..w3x")
    if not original or original.get("kind") != "binary":
        raise ValueError("Original W3X map is missing from the source archive")
    with tempfile.TemporaryDirectory(prefix="ial-mpq-") as temp_name:
        temp = Path(temp_name); map_path = temp / "I am Legend..w3x"
        map_path.write_bytes(base64.b64decode(original["content"]))
        tools_dir = temp / "tools"; tools_dir.mkdir()
        for name in ("extract_mpq.py", "inspect_mpq.py", "pkware.py"):
            tools_dir.joinpath(name).write_text(records[f"tools/{name}"]["content"], encoding="utf-8")
        sys.path.insert(0, str(tools_dir))
        import extract_mpq
        from inspect_mpq import STANDARD_NAMES
        decoder = temp / "mpq_wave_decompress"
        subprocess.run(["go", "build", "-o", str(decoder), "./cmd/decompress"], cwd=ROOT / "tools/mpqcodec", check=True)
        standard_decompress = extract_mpq.decompress_mpq
        def decompress_with_wave(data, expected):
            if len(data) == expected:
                return data
            if data and data[0] == 0x41:
                result = subprocess.run([str(decoder), str(expected)], input=data[1:], capture_output=True)
                if result.returncode:
                    raise ValueError("Huffman+ADPCM decode failed: " + result.stderr.decode("utf-8", "replace"))
                if len(result.stdout) != expected:
                    raise ValueError(f"Huffman+ADPCM output size {len(result.stdout)} != expected {expected}")
                return result.stdout
            return standard_decompress(data, expected)
        extract_mpq.decompress_mpq = decompress_with_wave
        MPQ = extract_mpq.MPQ
        mpq = MPQ(map_path)

        named = {}
        lf = mpq.lookup("(listfile)")
        if lf is not None:
            listing = mpq.extract_index(lf, "(listfile)").decode("utf-8-sig", "replace")
            for name in (x.strip() for x in listing.splitlines() if x.strip()):
                idx = mpq.lookup(name)
                if idx is not None: named[idx] = name
        for name in STANDARD_NAMES:
            idx = mpq.lookup(name)
            if idx is not None: named[idx] = name

        out = args.out.resolve(); raw_dir = out / "raw"; png_dir = out / "png"; audio_dir = out / "audio"
        raw_dir.mkdir(parents=True, exist_ok=True)
        if not args.no_png: png_dir.mkdir(parents=True, exist_ok=True)
        audio_dir.mkdir(parents=True, exist_ok=True)
        extracted, block_rows = {}, []
        for idx, (_offset, packed, size, flags) in enumerate(mpq.block_entries):
            if not flags & EXISTS or idx in named: continue
            row = {"block_index": idx, "packed_bytes": packed, "unpacked_bytes": size,
                   "flags_hex": f"0x{flags:08X}", "encrypted": bool(flags & ENCRYPTED), "status": "failed"}
            try:
                if flags & ENCRYPTED: raise ValueError("anonymous encrypted block cannot be named safely")
                data = mpq.extract_index(idx, f"block_{idx:03d}.bin")
                (raw_dir / f"block_{idx:03d}.bin").write_bytes(data); extracted[idx] = data
                row.update({"status": "decoded", "sha256": hashlib.sha256(data).hexdigest(),
                            "magic": data[:4].decode("latin1", "replace")})
            except Exception as exc:
                row["error"] = str(exc)
                match = re.search(r"compression mask 0x([0-9a-f]+)", str(exc), re.I)
                if match: row["compression_mask"] = match.group(1).lower()
            block_rows.append(row)

        object_data = json.loads(args.object_manifest.read_text(encoding="utf-8")) if args.object_manifest.exists() else json.loads(records["source_data/source_object_manifest.json"]["content"])
        models, texture_paths = [], {}
        for idx, data in extracted.items():
            if data.startswith(b"MDLX"):
                model = mdx_info(data, mpq, idx); models.append(model)
                for texture in model["textures"]:
                    if texture["block_index"] is not None:
                        texture_paths.setdefault(texture["block_index"], []).append(texture["path"])

        object_matches, object_texture_paths = [], set()
        for asset in object_data.get("assets", []):
            path = asset.get("path")
            if not path: continue
            idx = mpq.lookup(path)
            if idx not in extracted: continue
            object_matches.append({"path": path, "block_index": idx})
            suffix = Path(path).suffix.lower()
            if suffix in (".mdl", ".mdx"):
                model = next((m for m in models if m["block_index"] == idx), None)
                if model:
                    model["resolved_path"] = path
                    model["resolution_method"] = "exact_object_manifest_hash_lookup"
            elif suffix == ".blp":
                object_texture_paths.add(path); texture_paths.setdefault(idx, []).append(path)

        object_model_paths = [a.get("path") for a in object_data.get("assets", [])
                              if a.get("path") and Path(a["path"]).suffix.lower() in (".mdl", ".mdx")]
        def normalized_path(value):
            return value.replace("/", "\\").casefold()
        candidate_model_matches = []
        for model in models:
            recovered_path = model.get("resolved_path")
            if not recovered_path:
                continue
            recovered_base = Path(recovered_path.replace("\\", "/")).stem.casefold()
            for object_path in object_model_paths:
                if normalized_path(object_path) == normalized_path(recovered_path):
                    continue
                object_base = Path(object_path.replace("\\", "/")).stem.casefold()
                if object_base == recovered_base:
                    candidate_model_matches.append({
                        "object_path": object_path, "recovered_path": recovered_path,
                        "block_index": model["block_index"],
                        "match_basis": "same_basename_only_path_or_extension_mismatch"
                    })
        candidate_model_matches.sort(key=lambda item: (item["object_path"].casefold(), item["block_index"]))

        named_dir = out / "named"; named_dir.mkdir(parents=True, exist_ok=True)
        named_models = []
        for model in models:
            if not model["resolved_path"]: continue
            rel = model["resolved_path"].replace("\\", "/")
            dest = named_dir / "models" / rel; dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(extracted[model["block_index"]])
            named_models.append({"block_index": model["block_index"], "path": rel, "method": model["resolution_method"]})

        model_index_path = out / "named_model_index.json"
        model_index_path.write_text(json.dumps(named_models, indent=2), encoding="utf-8")
        model_catalog_path = out / "model_catalog.json"
        model_catalog_csv = out / "model_catalog.csv"
        subprocess.run(["node", str(ROOT / "tools/model-catalog/catalog_models.mjs"),
                        str(named_dir / "models"), str(model_index_path),
                        str(model_catalog_path), str(model_catalog_csv)], check=True)
        model_catalog = json.loads(model_catalog_path.read_text(encoding="utf-8"))
        model_catalog_summary = {
            "total": len(model_catalog),
            "parsed": sum(item["parse_status"] == "ok" for item in model_catalog),
            "errors": sum(item["parse_status"] != "ok" for item in model_catalog),
            "animated": sum(bool(item.get("sequences")) for item in model_catalog),
            "static_geometry": sum(item.get("structural_class") == "static_geometry" for item in model_catalog),
            "animated_geometry": sum(item.get("structural_class") == "animated_geometry" for item in model_catalog),
            "particle_effects": sum(item.get("structural_class") == "particle_effect" for item in model_catalog),
            "non_geometry": sum(item.get("structural_class") == "non_geometry" for item in model_catalog),
            "total_vertices": sum(item.get("vertex_count", 0) for item in model_catalog),
            "total_triangles": sum(item.get("triangle_count", 0) for item in model_catalog)
        }

        blps, named_textures = [], []
        for idx, data in extracted.items():
            if not data.startswith(b"BLP1"): continue
            paths = sorted(set(texture_paths.get(idx, []))); png_info = None
            if not args.no_png:
                try: png_info = blp_to_png(data, png_dir / f"block_{idx:03d}.png")
                except Exception as exc: png_info = {"error": str(exc)}
            for path in paths:
                rel = path.replace("\\", "/")
                dest = named_dir / "textures" / rel; dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                method = "exact_object_manifest_hash_lookup" if path in object_texture_paths else "exact_model_texture_hash_lookup"
                named_textures.append({"block_index": idx, "path": rel, "method": method})
                if png_info and "png" in png_info:
                    png_dest = out / "png_named" / Path(rel).with_suffix(".png")
                    png_dest.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(png_dir / png_info["png"], png_dest)
            blps.append({"block_index": idx, "resolved_texture_paths": paths,
                         "name_resolution": "exact_hash_lookup" if paths else None, "png_conversion": png_info})

        audio_files = []
        for idx, data in extracted.items():
            info = wav_info(data, idx)
            if info:
                (audio_dir / info["file"]).write_bytes(data)
                audio_files.append(info)

        counts = Counter(r.get("magic", "") for r in block_rows if r["status"] == "decoded")
        report = {
            "schema": "iamlegend.anonymous-mpq-recovery.v1", "source_map": map_path.name,
            "source_bytes": map_path.stat().st_size, "source_sha256": hashlib.sha256(map_path.read_bytes()).hexdigest(),
            "mpq_version": mpq.version, "occupied_block_count": sum(bool(b[3] & EXISTS) for b in mpq.block_entries),
            "named_block_count": len(named), "named_files": [{"block_index": i, "path": p} for i, p in sorted(named.items())],
            "anonymous_block_count": len(block_rows), "decoded_anonymous_count": sum(r["status"] == "decoded" for r in block_rows),
            "failed_anonymous_count": sum(r["status"] != "decoded" for r in block_rows),
            "decoded_magic_counts": dict(sorted(counts.items())), "object_manifest_asset_matches": object_matches,
            "models": models, "named_model_files": named_models, "candidate_model_basename_matches": candidate_model_matches, "model_catalog": model_catalog, "model_catalog_summary": model_catalog_summary, "textures": blps, "named_texture_files": named_textures, "audio_files": audio_files,
            "blocks": block_rows,
            "interpretation": {"path_resolution": "Filenames are assigned only after exact MPQ hash-table or object-manifest confirmation.",
                "unresolved_blocks": f"{sum(row['status'] != 'decoded' for row in block_rows)} blocks remain undecoded; exact failures are retained in the block ledger.",
                "integration": "Recovered assets are preserved for conversion; their presence does not imply browser-runtime integration.", "wave_codec": "MPQ mask 0x41 is decoded as Blizzard adaptive Huffman followed by mono IMA ADPCM.", "audio_names": "Recovered RIFF/WAVE files retain anonymous numeric block IDs; original filenames are not inferred.", "candidate_model_matches": "Same-basename object/model links are candidates only; path and/or extension differs, so they are not treated as exact asset resolutions."}}
        out.mkdir(parents=True, exist_ok=True)
        report_path = out / "anonymous_asset_recovery.json"
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        with (out / "anonymous_asset_recovery.csv").open("w", newline="", encoding="utf-8") as stream:
            fields = ["block_index", "status", "unpacked_bytes", "magic", "sha256", "error"]
            writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader()
            writer.writerows({k: row.get(k, "") for k in fields} for row in block_rows)
        with (out / "candidate_model_basename_matches.csv").open("w", newline="", encoding="utf-8") as stream:
            fields = ["object_path", "recovered_path", "block_index", "match_basis"]
            writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader()
            writer.writerows(candidate_model_matches)
        summary = (f"Recovered {report['decoded_anonymous_count']} of {report['anonymous_block_count']} anonymous MPQ blocks; "
                   f"{report['failed_anonymous_count']} remain undecoded. Found {len(models)} MDX models and {len(blps)} BLP1 textures.\n")
        (out / "README.txt").write_text(summary + "Exact paths require hash-table/object-manifest confirmation. Unresolved blocks retain numeric IDs.\n", encoding="utf-8")
        if args.report_out:
            args.report_out.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(report_path, args.report_out)
        if args.bundle:
            args.bundle.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(args.bundle, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
                for item in sorted(out.rglob("*")):
                    if item.is_file(): write_zip_file(bundle, item, Path("recovered") / item.relative_to(out))
                write_zip_file(bundle, Path(__file__), "tools/recover_anonymous_mpq_assets.py")
                for name in ("extract_mpq.py", "inspect_mpq.py", "pkware.py"):
                    write_zip_file(bundle, tools_dir / name, f"tools/{name}")
                codec_root = ROOT / "tools/mpqcodec"
                for item in sorted(codec_root.rglob("*")):
                    if item.is_file():
                        write_zip_file(bundle, item, Path("tools/mpqcodec") / item.relative_to(codec_root))
                catalog_root = ROOT / "tools/model-catalog"
                for name in ("catalog_models.mjs", "package.json", "package-lock.json", "NOTICE.md", "war3-model.LICENSE", ".gitignore", "preview.html", "build_preview.mjs", "src/main.js", "src/style.css", "dist/index.html"):
                    item = catalog_root / name
                    if item.exists():
                        write_zip_file(bundle, item, Path("tools/model-catalog") / name)
                write_zip_bytes(bundle, "source_object_manifest.json", json.dumps(object_data, indent=2).encode("utf-8"))
        print(summary.strip())
        if report["failed_anonymous_count"]:
            print("Unresolved blocks:", [(r["block_index"], r.get("compression_mask"), r.get("error")) for r in block_rows if r["status"] != "decoded"])
        print(f"report: {report_path}")
        if args.bundle: print(f"bundle: {args.bundle} ({args.bundle.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
