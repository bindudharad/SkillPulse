# SkillPulse — Geographic Data Quality Report

**Script:** `scripts/normalize_city_coordinates.py`  
**Primary Coordinate Source:** `data/raw/geographic/india_cities/city-coords.json` (3,697 cities)  
**City-State Reference:** `data/raw/geographic/india_cities/india_cities.csv` (4,242 city-state rows)  
**Raw Malformed File Preserved Untouched:** `data/raw/geographic/india_cities/india_city_coords.csv`

## 1. Clean City Reference Summary
- **Unique `(normalized_city, state)` reference rows with valid coordinates:** 3,793
- **Coordinate validation:** 100% within valid WGS84 bounds (`-90 <= lat <= 90`, `-180 <= lng <= 180`); 0 fabricated coordinates; 0 duplicate `(normalized_city, state)` keys.
- **Ambiguous city names across multiple Indian states:** 220 reference rows flagged so name-only matching never guesses a state.

## 2. Tech Job Geocoding Results (`tech_jobs_cleaned_redacted.csv`)

| Geocode Status | Job Postings | Share (%) |
|---|---:|---:|
| `matched` | 30,841 | 95.08% |
| `ambiguous` | 161 | 0.50% |
| `unmatched` | 1,436 | 4.43% |
| **Total** | **32,438** | **100.00%** |

## 3. Ambiguous Cities Preserved (Not Force-Matched)

| Original City | Normalized City | Candidate States | Job Count |
|---|---|---|---:|
| `Aurangabad` | `aurangabad` | Bihar; Maharashtra | 73 |
| `Udaipur` | `udaipur` | Rajasthan; Tripura | 28 |
| `Raipur` | `raipur` | Chhattisgarh; Rajasthan; Uttarakhand | 17 |
| `Jodhpur` | `jodhpur` | Gujarat; Rajasthan | 11 |
| `Kota` | `kota` | Chhattisgarh; Rajasthan; Uttar Pradesh | 5 |
| `Sirsa` | `sirsa` | Haryana; Uttar Pradesh | 4 |
| `Bilaspur` | `bilaspur` | Chhattisgarh; Haryana; Himachal Pradesh; Uttar Pradesh | 4 |
| `Durgapur` | `durgapur` | Maharashtra; West Bengal | 3 |
| `Mandal` | `mandal` | Gujarat; Rajasthan | 3 |
| `Nagar` | `nagar` | Himachal Pradesh; Rajasthan | 2 |
| `Shahpura` | `shahpura` | Madhya Pradesh; Rajasthan | 2 |
| `Hamirpur` | `hamirpur` | Himachal Pradesh; Uttar Pradesh | 1 |
| `Khanapur` | `khanapur` | Karnataka; Maharashtra | 1 |
| `Kharagpur` | `kharagpur` | Bihar; West Bengal | 1 |
| `Banda` | `banda` | Madhya Pradesh; Uttar Pradesh | 1 |

## 4. Top Unmatched Locations

| Original City | Normalized City | Job Count |
|---|---|---:|
| `Not Specified` | `not specified` | 917 |
| `India` | `india` | 41 |
| `Bhubaneswar` | `bhubaneswar` | 35 |
| `Manesar` | `manesar` | 27 |
| `Purandhar` | `purandhar` | 20 |
| `Mawal` | `mawal` | 20 |
| `Mulshi` | `mulshi` | 20 |
| `Shirur` | `shirur` | 20 |
| `Velhe` | `velhe` | 20 |
| `Dahej` | `dahej` | 19 |
| `Tiruchirapalli` | `tiruchirapalli` | 14 |
| `Dubai` | `dubai` | 12 |
| `Mahabubnagar` | `mahabubnagar` | 12 |
| `Neemrana` | `neemrana` | 11 |
| `Gurgaon/Gurugram` | `gurgaon/gurugram` | 11 |

## 5. Generated Outputs
- `data/processed/geographic_analysis/city_coordinates_clean.csv`
- `data/processed/geographic_analysis/geocoded_jobs.csv`
- `data/processed/geographic_analysis/unmatched_cities.csv`
- `data/processed/geographic_analysis/ambiguous_cities.csv`
