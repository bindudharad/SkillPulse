"""
SkillPulse Dataset Audit & Integrity Verification Script.

Scans C:\\Projects\\SkillPulse (or a specified project root) to:
1. Inventory all dataset files (CSV, XLSX, JSON, Parquet) under sources/ and data/.
2. Compute SHA-256 hashes and verify every organized copy under data/ matches its
   source file under sources/.
3. Detect exact duplicate files (by SHA-256) and filename collisions across sources/.
4. Profile schema, row/column counts, missing values, duplicates, and date ranges
   (automatically handling comma- and pipe-delimited CSV files).
5. Flag potential PII columns (emails/phone numbers) without exposing raw PII values.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd

DATASET_EXTS = {".csv", ".xlsx", ".xls", ".json", ".parquet"}
EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_csv_delimiter(path: Path) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        header = f.readline()
    if "|" in header and header.count("|") > header.count(","):
        return "|"
    if ";" in header and header.count(";") > header.count(","):
        return ";"
    return ","


def read_csv_safely(path: Path) -> tuple[pd.DataFrame, str]:
    sep = detect_csv_delimiter(path)
    try:
        df = pd.read_csv(path, sep=sep, low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(path, sep=sep, encoding="latin1", low_memory=False)
    return df, sep


def check_pii_counts(df: pd.DataFrame, sample_n: int = 500) -> dict[str, dict[str, int]]:
    flags: dict[str, dict[str, int]] = {}
    for col in df.columns:
        if df[col].dtype == object:
            s = df[col].dropna().astype(str).head(sample_n)
            emails = int(s.str.contains(EMAIL_RE, regex=True).sum())
            phones = int(s.str.contains(PHONE_RE, regex=True).sum())
            if emails or phones:
                flags[str(col)] = {"emails_in_sample": emails, "phones_in_sample": phones}
    return flags


def scan_tree(base: Path) -> list[dict[str, Any]]:
    records = []
    if not base.exists():
        return records
    for dirpath, _, filenames in os.walk(base):
        for fn in filenames:
            p = Path(dirpath) / fn
            records.append(
                {
                    "path": p,
                    "rel_path": str(p.relative_to(base.parent)).replace("\\", "/"),
                    "name": fn,
                    "ext": p.suffix.lower(),
                    "size_bytes": p.stat().st_size,
                    "sha256": sha256_file(p),
                }
            )
    return records


def verify_copies(root: Path) -> dict[str, Any]:
    source_files = scan_tree(root / "sources")
    data_files = scan_tree(root / "data")

    source_by_hash = defaultdict(list)
    for f in source_files:
        source_by_hash[f["sha256"]].append(f["rel_path"])

    verified = []
    unmatched = []
    for f in data_files:
        if f["ext"] not in DATASET_EXTS:
            continue
        matches = source_by_hash.get(f["sha256"], [])
        if matches:
            verified.append(
                {
                    "organized_path": f["rel_path"],
                    "source_matches": matches,
                    "sha256": f["sha256"],
                    "size_bytes": f["size_bytes"],
                }
            )
        else:
            unmatched.append({"organized_path": f["rel_path"], "sha256": f["sha256"]})

    # Detect duplicates within sources/
    exact_dups = {h: paths for h, paths in source_by_hash.items() if len(paths) > 1}
    by_name = defaultdict(list)
    for f in source_files:
        by_name[f["name"].lower()].append(f["rel_path"])
    same_names = {n: paths for n, paths in by_name.items() if len(paths) > 1}

    return {
        "total_source_files": len(source_files),
        "total_organized_datasets": len(verified) + len(unmatched),
        "verified_copies": len(verified),
        "unmatched_copies": len(unmatched),
        "unmatched_details": unmatched,
        "source_exact_duplicate_groups": exact_dups,
        "source_same_filename_groups": same_names,
        "verified_details": verified,
    }


def profile_organized_datasets(root: Path) -> list[dict[str, Any]]:
    data_files = [f for f in scan_tree(root / "data") if f["ext"] in DATASET_EXTS]
    profiles: list[dict[str, Any]] = []
    for f in sorted(data_files, key=lambda x: x["rel_path"]):
        p: Path = f["path"]
        ext = f["ext"]
        entry: dict[str, Any] = {
            "organized_path": f["rel_path"],
            "file_format": ext.lstrip("."),
            "size_bytes": f["size_bytes"],
            "sha256": f["sha256"],
        }
        try:
            if ext == ".csv":
                df, sep = read_csv_safely(p)
                entry.update(
                    {
                        "delimiter": sep,
                        "rows": int(df.shape[0]),
                        "cols": int(df.shape[1]),
                        "missing_cells": int(df.isna().sum().sum()),
                        "duplicate_rows": int(df.duplicated().sum()),
                        "pii_flags": check_pii_counts(df),
                    }
                )
            elif ext in (".xlsx", ".xls"):
                xl = pd.ExcelFile(p)
                sheets = {}
                for sh in xl.sheet_names:
                    df = xl.parse(sh)
                    sheets[sh] = {
                        "rows": int(df.shape[0]),
                        "cols": int(df.shape[1]),
                        "missing_cells": int(df.isna().sum().sum()),
                        "duplicate_rows": int(df.duplicated().sum()),
                        "pii_flags": check_pii_counts(df),
                    }
                entry["sheets"] = sheets
            elif ext == ".json":
                with open(p, "r", encoding="utf-8") as jf:
                    obj = json.load(jf)
                entry["json_type"] = type(obj).__name__
                entry["keys"] = list(obj.keys()) if isinstance(obj, dict) else len(obj)
            elif ext == ".parquet":
                df = pd.read_parquet(p)
                entry.update(
                    {
                        "rows": int(df.shape[0]),
                        "cols": int(df.shape[1]),
                        "missing_cells": int(df.isna().sum().sum()),
                        "duplicate_rows": int(df.duplicated().sum()),
                    }
                )
        except Exception as exc:
            entry["error"] = str(exc)
        profiles.append(entry)
    return profiles


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit and verify SkillPulse datasets.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to SkillPulse project root.",
    )
    parser.add_argument(
        "--profile",
        action="store_true",
        help="Also profile rows, columns, missing values, and PII flags for organized datasets.",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write JSON audit report.",
    )
    args = parser.parse_args()

    result = verify_copies(args.root)
    print(f"Project root: {args.root}")
    print(f"Total files in sources/: {result['total_source_files']}")
    print(
        f"Organized datasets in data/: {result['total_organized_datasets']} "
        f"(hash-verified: {result['verified_copies']}, unmatched: {result['unmatched_copies']})"
    )
    print(f"Exact duplicate hash groups in sources/: {len(result['source_exact_duplicate_groups'])}")
    print(f"Same-filename groups in sources/: {len(result['source_same_filename_groups'])}")

    if result["unmatched_copies"] > 0:
        print("WARNING: Unmatched dataset copies detected:")
        for item in result["unmatched_details"]:
            print(f"  - {item['organized_path']}")

    if args.profile:
        profiles = profile_organized_datasets(args.root)
        result["profiles"] = profiles
        print("\nDataset profiles:")
        for pr in profiles:
            if "sheets" in pr:
                for sh, st in pr["sheets"].items():
                    print(f"  {pr['organized_path']} [{sh}]: {st['rows']}x{st['cols']} (missing={st['missing_cells']}, dups={st['duplicate_rows']})")
            elif "rows" in pr:
                delim = f" sep='{pr['delimiter']}'" if pr.get("delimiter", ",") != "," else ""
                print(f"  {pr['organized_path']}{delim}: {pr['rows']}x{pr['cols']} (missing={pr['missing_cells']}, dups={pr['duplicate_rows']})")
            else:
                print(f"  {pr['organized_path']}: {pr.get('json_type', 'unknown')} keys={pr.get('keys')}")

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\nSaved JSON audit report to {args.json_out}")


if __name__ == "__main__":
    main()
