"""
SkillPulse — SHA-256 Hash Calculator & Duplicate Detector.

Computes SHA-256 hashes for all files in sources/ and data/ (and optionally
matching ZIP archives in %USERPROFILE%\\Downloads) to support reproducible
provenance tracking and exact duplicate auditing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
from collections import defaultdict
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_directory(base: Path, root: Path) -> list[dict]:
    rows = []
    if not base.exists():
        return rows
    for dp, _, fns in os.walk(base):
        for fn in sorted(fns):
            p = Path(dp) / fn
            rows.append(
                {
                    "relative_path": str(p.relative_to(root)).replace("\\", "/"),
                    "file_name": fn,
                    "extension": p.suffix.lower(),
                    "size_bytes": p.stat().st_size,
                    "sha256": sha256_file(p),
                }
            )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate SHA-256 hashes for SkillPulse files.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--target", choices=["sources", "data", "all"], default="all")
    parser.add_argument("--csv-out", type=Path, default=None, help="Optional CSV output path.")
    args = parser.parse_args()

    targets = ["sources", "data"] if args.target == "all" else [args.target]
    records = []
    for t in targets:
        records.extend(hash_directory(args.root / t, args.root))

    by_hash = defaultdict(list)
    for r in records:
        by_hash[r["sha256"]].append(r["relative_path"])

    dup_groups = {h: paths for h, paths in by_hash.items() if len(paths) > 1}
    print(f"Hashed {len(records)} files under {targets}. Exact duplicate hash groups: {len(dup_groups)}")

    if args.csv_out:
        args.csv_out.parent.mkdir(parents=True, exist_ok=True)
        with open(args.csv_out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["relative_path", "file_name", "extension", "size_bytes", "sha256"])
            w.writeheader()
            w.writerows(records)
        print(f"Wrote hash manifest to {args.csv_out}")


if __name__ == "__main__":
    main()
