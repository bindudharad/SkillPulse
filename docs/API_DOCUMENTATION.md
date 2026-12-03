# SkillPulse — Flask REST API Documentation

**Base URL (Local Development):** `http://127.0.0.1:5000`  
**CORS Policy:** Restricted to `http://localhost:5173` and `http://127.0.0.1:5173` (configurable via `SKILLPULSE_ALLOWED_ORIGINS`).  
**Privacy Guarantee:** All endpoints read exclusively from PII-redacted curated tables under `data/processed/` and aggregate benchmarks under `data/raw/`. Zero raw job descriptions, emails, or phone numbers are ever exposed.

| Method | Endpoint | Key Query Params | Description |
|---|---|---|---|
| `GET` | `/api/health` | — | Service health, loaded dataset row counts, privacy mode |
| `GET` | `/api/metadata` | — | Project metadata, source datasets, licences, limitations |
| `GET` | `/api/overview` | `city`, `state`, `role`, `work_mode` | Market KPIs, top skills, domain distribution, top cities, top roles, experience distribution |
| `GET` | `/api/filters` | — | Dynamic dropdown options (cities, states, roles, domains, work modes, experience bands) |
| `GET` | `/api/skills/top` | `limit`, `city`, `role`, `domain`, `source` | Top demanded canonical skills with accurate denominator |
| `GET` | `/api/skills/trends` | `limit` | Jobspiq 2-snapshot share comparison (`2026-10-18` vs `2026-11-01`) + honest forecast status |
| `GET` | `/api/skills/emerging` | `limit` | Indicative 14-day share movers (min 500 postings guard, CC BY 4.0) |
| `GET` | `/api/skills/profile` | `skill` (required) | Full skill profile: demand, domain, ESCO source, salary quartiles, co-occurring skills, top roles & cities |
| `GET` | `/api/geography/overview` | `limit`, `state` | Geocoded city & state job totals, validated WGS84 coordinates, median disclosed LPA, fresher % |
| `GET` | `/api/geography/skills` | `city`, `state`, `limit` | Skill demand within a city or state using city/state-specific denominator |
| `GET` | `/api/roles` | — | 19 standardized tech roles with job count, share %, median LPA, avg experience, fresher % |
| `GET` | `/api/roles/skills` | `role`, `limit` | Top skills required for a specific role using role-specific denominator |
| `GET` | `/api/roles/matrix` | — | Tidy role × top-30 skills demand matrix |
| `GET` | `/api/salaries` | `limit`, `min_disclosed` | Disclosed-only salary summaries by skill, role, city, experience + Jobspiq CC BY 4.0 quartiles |
| `GET` | `/api/clusters` | `cluster_id`, `domain` | K-Means cluster evaluation (`K=2..8` silhouette/inertia), centroids, and 1,350 clustered skills |
| `GET` | `/api/forecast/status` | — | Scientific readiness gate (`available: false`, `observations_available: 2`, `required_observations: 18`) |
| `GET` | `/api/forecast` | — | Returns readiness status and empty `forecasts: []` until ≥18 monthly snapshots exist |
