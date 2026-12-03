# SkillPulse — Security, Privacy & Performance QA Report

## 1. Security & Privacy Checks Performed
*(Note: This is an application-level QA audit, not a formal third-party penetration-test certification.)*

| Check | Result | Evidence / Control |
|---|---|---|
| Hardcoded secrets / credentials | **PASS** | Zero API keys, tokens, or passwords in `backend/` or `frontend/` |
| Flask debug mode | **PASS** | `Config.DEBUG` defaults to `False` (`FLASK_DEBUG=false`) |
| CORS restriction | **PASS** | Only `http://localhost:5173` and `http://127.0.0.1:5173` allowed; untrusted origins rejected (`test_09`) |
| Error traceback exposure | **PASS** | Custom 404/500 JSON handlers; 0 Python tracebacks across 15 invalid API fuzz requests |
| PII exposure in API / UI | **PASS** | 6,662 emails & 11,172 Indian phones scrubbed in `data/interim/pii_redacted/`; raw `jobDescription` never sent to React; 0 PII regex hits across all 41 live API responses |
| Path traversal / arbitrary file access | **PASS** | All dataset paths are static config constants in `backend/config.py`; zero user-controlled file paths |
| Raw source immutability | **PASS** | 39/39 canonical datasets still match `sources/` SHA-256 hashes |

## 2. Performance Measurements

- **Backend API Latency (41 live requests):**
  - Cold first request (loading CSVs into `@lru_cache`): `2,080.89 ms`
  - Warm cached average across all 41 requests: **`78.11 ms`** (typical warm endpoint `15–35 ms`)
  - No per-request disk reloads (`DataStore.load_all()` cached in memory).
- **Frontend Production Bundle (`vite build`, 8.30s):**
  - CSS: `18.82 kB` (`5.05 kB` gzipped)
  - Lazy-loaded per-page chunks: `NotFound` (`1.12 kB`), `DataSources` (`1.97 kB`), `GeographicAnalysis` (`4.35 kB`), `Forecasting` (`4.64 kB`), `RoleAnalysis` (`4.97 kB`), `SkillExplorer` (`5.38 kB`), `SalaryInsights` (`5.80 kB`), `SkillTrends` (`16.44 kB`), `Clustering` (`16.48 kB`).
  - Core vendor + Recharts chunk: `651.74 kB` (`194.35 kB` gzipped — optional future optimization: split `recharts` via `manualChunks`).
