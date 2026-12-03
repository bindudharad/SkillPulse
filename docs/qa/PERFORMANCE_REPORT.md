# SkillPulse — Performance QA Report

**Audit Date:** `2026-11-30`  
**Environment:** Python `3.10.11` (Flask), Node `v24.22.3`, npm `11.19.1` (Vite `5.4.21`), Windows 11 localhost

## 1. Backend API Latency & Concurrency Measurements

Measured directly against live `http://127.0.0.1:5000` (warmed `DataStore` & `@lru_cache` `.joblib` pipeline):

| Endpoint | HTTP Status | Latency (ms) | Payload Size |
| :--- | :---: | ---: | ---: |
| `/api/health` | 200 | `4.0 ms` | 608 B |
| `/api/metadata` | 200 | `4.8 ms` | 1,743 B |
| `/api/forecast` | 200 | `5.1 ms` | 344 B |
| `/api/forecast/status` | 200 | `6.8 ms` | 254 B |
| `/api/roles/matrix` | 200 | `10.1 ms` | 23,373 B |
| `/api/skills/trends` | 200 | `13.9 ms` | 4,139 B |
| `/api/skills/emerging` | 200 | `16.0 ms` | 2,255 B |
| `/api/skills/top` | 200 | `23.9 ms` | 4,349 B |
| `/api/roles/skills?role=Software%20Engineer` | 200 | `26.6 ms` | 2,535 B |
| `/api/geography/skills` | 200 | `27.9 ms` | 2,514 B |
| `/api/salaries` | 200 | `42.1 ms` | 13,742 B |
| `/api/clusters` | 200 | `42.4 ms` | 257,354 B |
| `/api/filters` | 200 | `44.0 ms` | 3,362 B |
| `/api/ml/skill-clusters` | 200 | `48.3 ms` | 257,354 B |
| `/api/roles` | 200 | `60.7 ms` | 3,399 B |
| `/api/skills/profile?skill=Python` | 200 | `69.0 ms` | 2,752 B |
| `/api/geography` | 200 | `86.5 ms` | 6,888 B |
| `/api/overview` | 200 | `90.5 ms` | 5,538 B |
| `/api/geography/overview` | 200 | `102.2 ms` | 6,888 B |

- **10-Thread Concurrent Request Test (`/api/overview` + `/api/ml/skill-clusters` × 5):** `10/10` returned `HTTP 200`.
- **Cold-start vs Warm:** First `/api/health` / `/api/clusters` load initializes the cached DataStore & `.joblib` model (`~1.2s–1.6s`), after which all 19 routes respond in `4.0ms – 102.2ms`.

## 2. Frontend Production Bundle Metrics (`vite build` in `7.13s`)

- **Main entry chunk:** `index-Ba0CwACn.js` — `652.22 kB` (`194.47 kB` gzip) *(includes React, Router, Recharts, Lucide; Vite notes >500 kB chunk warning — acceptable for academic demo, candidate for future `manualChunks` splitting)*
- **CSS bundle:** `index-CkYK-OZe.css` — `19.13 kB` (`5.12 kB` gzip)
- **Lazy-loaded route chunks:** `Clustering` (`18.13 kB`), `SkillTrends` (`16.44 kB`), `SalaryInsights` (`5.80 kB`), `SkillExplorer` (`5.38 kB`), `RoleAnalysis` (`4.97 kB`), `Forecasting` (`4.64 kB`), `GeographicAnalysis` (`4.35 kB`), `DataSources` (`1.97 kB`), `NotFound` (`1.12 kB`).
