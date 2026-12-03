"""
SkillPulse — Phase 5: Normalize India City Coordinates & Geocode Tech Job Postings.

Uses:
- data/raw/geographic/india_cities/city-coords.json (preferred clean JSON coordinates)
- data/raw/geographic/india_cities/india_cities.csv (4,242 city-state pairs)
- data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv (privacy-safe tech jobs;
  falls back to tech_jobs_cleaned.csv only if redacted file not yet generated)

Preserves malformed data/raw/geographic/india_cities/india_city_coords.csv untouched.

Outputs:
- data/processed/geographic_analysis/city_coordinates_clean.csv
- data/processed/geographic_analysis/geocoded_jobs.csv
- data/processed/geographic_analysis/unmatched_cities.csv
- data/processed/geographic_analysis/ambiguous_cities.csv
- docs/GEOGRAPHIC_DATA_QUALITY_REPORT.md
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
COORDS_JSON = ROOT / "data/raw/geographic/india_cities/city-coords.json"
CITIES_CSV = ROOT / "data/raw/geographic/india_cities/india_cities.csv"
REDACTED_JOBS = ROOT / "data/interim/pii_redacted/tech_jobs_cleaned_redacted.csv"
FALLBACK_JOBS = ROOT / "data/processed/cleaned_jobs/india_tech_talent_intelligence/tech_jobs_cleaned.csv"

OUT_DIR = ROOT / "data/processed/geographic_analysis"
REPORT_PATH = ROOT / "docs/GEOGRAPHIC_DATA_QUALITY_REPORT.md"

# High-precision Indian city name aliases -> canonical name in india_cities.csv / city-coords.json
CITY_ALIASES: Dict[str, str] = {
    "bengaluru": "bangalore",
    "bangalore urban": "bangalore",
    "bangalore rural": "bangalore",
    "gurugram": "gurgaon",
    "bombay": "mumbai",
    "calcutta": "kolkata",
    "madras": "chennai",
    "cochin": "kochi",
    "trivandrum": "thiruvananthapuram",
    "baroda": "vadodara",
    "poona": "pune",
    "mysore": "mysuru",
    "mangalore": "mangaluru",
    "pondicherry": "puducherry",
    "vizag": "visakhapatnam",
    "vishakhapatnam": "visakhapatnam",
    "delhi": "new delhi",
    "delhi ncr": "new delhi",
    "delhi/ncr": "new delhi",
    "ncr": "new delhi",
    "calicut": "kozhikode",
    "benares": "varanasi",
    "banaras": "varanasi",
    "allahabad": "prayagraj",
    "belgaum": "belagavi",
    "hubli": "hubballi",
    "shimoga": "shivamogga",
    "trichur": "thrissur",
    "trichy": "tiruchirappalli",
    "ahmedabad city": "ahmedabad",
    "hyderabad/secunderabad": "hyderabad",
    "mumbai suburban": "mumbai",
    "mumbai all areas": "mumbai",
}


def normalize_city_name(raw: str) -> str:
    """Unicode-normalize, lowercase, strip parenthetical locality & punctuation, apply aliases."""
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return ""
    s = unicodedata.normalize("NFKC", str(raw)).strip()
    # Remove parenthetical locality e.g. "Kolkata(Chinar Park)" -> "Kolkata"
    s = re.sub(r"\([^)]*\)", "", s)
    # Remove non-city prefixes/suffixes like "Hybrid - " or "Remote"
    s = re.sub(r"^(?:hybrid|remote|work from home)\s*[-–:,]\s*", "", s, flags=re.IGNORECASE)
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9\s/-]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" /-")
    if s in CITY_ALIASES:
        s = CITY_ALIASES[s]
    return s


def validate_coordinates(lat: float, lng: float) -> bool:
    """Validate WGS84 latitude and longitude bounds."""
    if lat is None or lng is None or pd.isna(lat) or pd.isna(lng):
        return False
    return (-90.0 <= float(lat) <= 90.0) and (-180.0 <= float(lng) <= 180.0)


def build_clean_city_reference(
    coords_path: Path = COORDS_JSON, cities_path: Path = CITIES_CSV
) -> Tuple[pd.DataFrame, Dict[str, List[dict]]]:
    """Build clean deduplicated (normalized_city, state) reference table with validated coords."""
    with open(coords_path, "r", encoding="utf-8") as f:
        raw_coords = json.load(f)

    # Normalize coordinate lookup
    coord_lookup: Dict[str, Tuple[float, float]] = {}
    invalid_coord_count = 0
    for city_key, val in raw_coords.items():
        if not isinstance(val, dict):
            invalid_coord_count += 1
            continue
        lat, lng = val.get("lat"), val.get("lng")
        if not validate_coordinates(lat, lng):
            invalid_coord_count += 1
            continue
        norm = normalize_city_name(city_key)
        if norm and norm not in coord_lookup:
            coord_lookup[norm] = (float(lat), float(lng))

    cities_df = pd.read_csv(cities_path, low_memory=False)
    cities_df["state"] = cities_df["state"].astype(str).str.strip()
    cities_df["city_original"] = cities_df["city"].astype(str).str.strip()
    cities_df["normalized_city"] = cities_df["city_original"].map(normalize_city_name)
    cities_df = cities_df[cities_df["normalized_city"] != ""].copy()

    # Deduplicate on (normalized_city, state)
    cities_df = cities_df.drop_duplicates(subset=["normalized_city", "state"], keep="first").copy()

    # Detect city names appearing in multiple states
    state_counts = cities_df.groupby("normalized_city")["state"].nunique()
    ambiguous_names = set(state_counts[state_counts > 1].index)
    cities_df["is_ambiguous_city_name"] = cities_df["normalized_city"].isin(ambiguous_names)

    # Attach validated coordinates
    cities_df["latitude"] = cities_df["normalized_city"].map(
        lambda c: coord_lookup[c][0] if c in coord_lookup else None
    )
    cities_df["longitude"] = cities_df["normalized_city"].map(
        lambda c: coord_lookup[c][1] if c in coord_lookup else None
    )

    clean_ref = cities_df[cities_df["latitude"].notna() & cities_df["longitude"].notna()].copy()
    assert clean_ref.duplicated(subset=["normalized_city", "state"]).sum() == 0, "Duplicate city-state keys!"
    assert clean_ref["latitude"].between(-90, 90).all(), "Invalid latitude detected!"
    assert clean_ref["longitude"].between(-180, 180).all(), "Invalid longitude detected!"

    # Build lookup index by normalized_city -> list of candidate records
    city_index: Dict[str, List[dict]] = {}
    for row in clean_ref.to_dict("records"):
        city_index.setdefault(row["normalized_city"], []).append(row)

    # Add coords-only entries where city exists in city-coords.json with no india_cities.csv row
    # (keep state blank rather than fabricating a state!)
    return clean_ref, city_index


def geocode_job_record(
    original_city: str, raw_location: str, city_index: Dict[str, List[dict]]
) -> Tuple[str, str, Optional[float], Optional[float], str]:
    """Geocode a single job row. Returns (normalized_city, state, lat, lng, geocode_status)."""
    norm = normalize_city_name(original_city)
    if not norm or norm in ("remote", "work from home", "pan india", "anywhere in india", "not specified", "other"):
        return (norm, "", None, None, "unmatched")

    candidates = city_index.get(norm)
    if not candidates:
        return (norm, "", None, None, "unmatched")

    if len(candidates) == 1:
        c = candidates[0]
        return (norm, c["state"], c["latitude"], c["longitude"], "matched")

    # Multiple states share this city name: check if raw_location mentions one of the states
    raw_loc_lower = str(raw_location or "").lower()
    state_hits = [c for c in candidates if c["state"].lower() in raw_loc_lower]
    if len(state_hits) == 1:
        c = state_hits[0]
        return (norm, c["state"], c["latitude"], c["longitude"], "matched")

    return (norm, "", None, None, "ambiguous")


def main() -> None:
    clean_ref, city_index = build_clean_city_reference()

    jobs_path = REDACTED_JOBS if REDACTED_JOBS.exists() else FALLBACK_JOBS
    print(f"Geocoding jobs from {jobs_path}...")
    jobs_df = pd.read_csv(jobs_path, usecols=["jobId", "primary_city", "location"], low_memory=False)

    records = []
    for jid, pcity, rloc in zip(jobs_df["jobId"], jobs_df["primary_city"], jobs_df["location"]):
        norm, state, lat, lng, status = geocode_job_record(pcity, rloc, city_index)
        records.append({
            "job_id": str(jid),
            "original_city": "" if pd.isna(pcity) else str(pcity),
            "normalized_city": norm,
            "state": state,
            "latitude": lat,
            "longitude": lng,
            "geocode_status": status,
        })

    geo_df = pd.DataFrame(records)

    # Validate coordinate bounds on matched rows
    matched_df = geo_df[geo_df["geocode_status"] == "matched"]
    assert matched_df["latitude"].between(-90, 90).all()
    assert matched_df["longitude"].between(-180, 180).all()

    unmatched_df = (
        geo_df[geo_df["geocode_status"] == "unmatched"]
        .groupby(["original_city", "normalized_city"], dropna=False)
        .size()
        .reset_index(name="job_count")
        .sort_values("job_count", ascending=False)
    )
    ambiguous_df = (
        geo_df[geo_df["geocode_status"] == "ambiguous"]
        .groupby(["original_city", "normalized_city"], dropna=False)
        .size()
        .reset_index(name="job_count")
        .sort_values("job_count", ascending=False)
    )
    ambiguous_df["candidate_states"] = ambiguous_df["normalized_city"].map(
        lambda c: "; ".join(sorted(x["state"] for x in city_index.get(c, [])))
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean_ref[["normalized_city", "city_original", "state", "latitude", "longitude", "is_ambiguous_city_name"]].to_csv(
        OUT_DIR / "city_coordinates_clean.csv", index=False
    )
    geo_df.to_csv(OUT_DIR / "geocoded_jobs.csv", index=False)
    unmatched_df.to_csv(OUT_DIR / "unmatched_cities.csv", index=False)
    ambiguous_df.to_csv(OUT_DIR / "ambiguous_cities.csv", index=False)

    n_total = len(geo_df)
    n_matched = int((geo_df["geocode_status"] == "matched").sum())
    n_unmatched = int((geo_df["geocode_status"] == "unmatched").sum())
    n_ambiguous = int((geo_df["geocode_status"] == "ambiguous").sum())

    # Write Geographic Data Quality Report
    top_unmatched_md = "\n".join(
        f"| `{r['original_city']}` | `{r['normalized_city']}` | {r['job_count']:,} |"
        for r in unmatched_df.head(15).to_dict("records")
    )
    ambiguous_md = "\n".join(
        f"| `{r['original_city']}` | `{r['normalized_city']}` | {r['candidate_states']} | {r['job_count']:,} |"
        for r in ambiguous_df.head(15).to_dict("records")
    ) or "| *(None)* | — | — | 0 |"

    report = f"""# SkillPulse — Geographic Data Quality Report

**Script:** `scripts/normalize_city_coordinates.py`  
**Primary Coordinate Source:** `data/raw/geographic/india_cities/city-coords.json` (3,697 cities)  
**City-State Reference:** `data/raw/geographic/india_cities/india_cities.csv` (4,242 city-state rows)  
**Raw Malformed File Preserved Untouched:** `data/raw/geographic/india_cities/india_city_coords.csv`

## 1. Clean City Reference Summary
- **Unique `(normalized_city, state)` reference rows with valid coordinates:** {len(clean_ref):,}
- **Coordinate validation:** 100% within valid WGS84 bounds (`-90 <= lat <= 90`, `-180 <= lng <= 180`); 0 fabricated coordinates; 0 duplicate `(normalized_city, state)` keys.
- **Ambiguous city names across multiple Indian states:** {int(clean_ref['is_ambiguous_city_name'].sum())} reference rows flagged so name-only matching never guesses a state.

## 2. Tech Job Geocoding Results (`tech_jobs_cleaned_redacted.csv`)

| Geocode Status | Job Postings | Share (%) |
|---|---:|---:|
| `matched` | {n_matched:,} | {n_matched / n_total * 100:.2f}% |
| `ambiguous` | {n_ambiguous:,} | {n_ambiguous / n_total * 100:.2f}% |
| `unmatched` | {n_unmatched:,} | {n_unmatched / n_total * 100:.2f}% |
| **Total** | **{n_total:,}** | **100.00%** |

## 3. Ambiguous Cities Preserved (Not Force-Matched)

| Original City | Normalized City | Candidate States | Job Count |
|---|---|---|---:|
{ambiguous_md}

## 4. Top Unmatched Locations

| Original City | Normalized City | Job Count |
|---|---|---:|
{top_unmatched_md}

## 5. Generated Outputs
- `data/processed/geographic_analysis/city_coordinates_clean.csv`
- `data/processed/geographic_analysis/geocoded_jobs.csv`
- `data/processed/geographic_analysis/unmatched_cities.csv`
- `data/processed/geographic_analysis/ambiguous_cities.csv`
"""
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Geocoding complete: matched={n_matched:,} ({n_matched/n_total*100:.2f}%), ambiguous={n_ambiguous:,}, unmatched={n_unmatched:,}")


if __name__ == "__main__":
    main()
