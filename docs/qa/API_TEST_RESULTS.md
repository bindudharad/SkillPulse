# SkillPulse — Backend API Test Results

**Test Date:** `2026-11-30`  
**Base URL:** `http://127.0.0.1:5000`  
**Total Registered API Routes:** `19`

| Test ID | Endpoint | Method | Expected | Actual | Latency | PII Hits | Status |
| :--- | :--- | :---: | :--- | :--- | ---: | :---: | :---: |
| API-01 | `/api/health` | GET | HTTP 200 JSON | HTTP 200 (`608 B`) | 4.0 ms | 0 | **PASS** |
| API-02 | `/api/metadata` | GET | HTTP 200 JSON | HTTP 200 (`1,743 B`) | 4.8 ms | 0 | **PASS** |
| API-03 | `/api/overview` | GET | HTTP 200 (`total_tech_jobs=32438`) | HTTP 200 (`5,538 B`) | 90.5 ms | 0 | **PASS** |
| API-04 | `/api/filters` | GET | HTTP 200 filter lists | HTTP 200 (`3,362 B`) | 44.0 ms | 0 | **PASS** |
| API-05 | `/api/skills/top` | GET | HTTP 200 ranked skills | HTTP 200 (`4,349 B`) | 23.9 ms | 0 | **PASS** |
| API-06 | `/api/skills/trends` | GET | HTTP 200 Jobspiq snapshots | HTTP 200 (`4,139 B`) | 13.9 ms | 0 | **PASS** |
| API-07 | `/api/skills/emerging` | GET | HTTP 200 snapshot deltas | HTTP 200 (`2,255 B`) | 16.0 ms | 0 | **PASS** |
| API-08 | `/api/skills/profile?skill=Python` | GET | HTTP 200 Python profile | HTTP 200 (`2,752 B`) | 69.0 ms | 0 | **PASS** |
| API-09 | `/api/geography` | GET | HTTP 200 geocoded cities | HTTP 200 (`6,888 B`) | 86.5 ms | 0 | **PASS** |
| API-10 | `/api/geography/overview` | GET | HTTP 200 geo summary | HTTP 200 (`6,888 B`) | 102.2 ms | 0 | **PASS** |
| API-11 | `/api/geography/skills` | GET | HTTP 200 city-skill matrix | HTTP 200 (`2,514 B`) | 27.9 ms | 0 | **PASS** |
| API-12 | `/api/roles` | GET | HTTP 200 19 role groups | HTTP 200 (`3,399 B`) | 60.7 ms | 0 | **PASS** |
| API-13 | `/api/roles/matrix` | GET | HTTP 200 role-skill matrix | HTTP 200 (`23,373 B`) | 10.1 ms | 0 | **PASS** |
| API-14 | `/api/roles/skills?role=Software%20Engineer` | GET | HTTP 200 role skills | HTTP 200 (`2,535 B`) | 26.6 ms | 0 | **PASS** |
| API-15 | `/api/salaries` | GET | HTTP 200 disclosed salary stats | HTTP 200 (`13,742 B`) | 42.1 ms | 0 | **PASS** |
| API-16 | `/api/clusters` | GET | HTTP 200 backwards-compat ML clusters | HTTP 200 (`257,354 B`, 5 clusters) | 42.4 ms | 0 | **PASS** |
| API-17 | `/api/ml/skill-clusters` | GET | HTTP 200 live `.joblib` K-Means payload | HTTP 200 (`257,354 B`, `K=5`, `ARI=0.9755`, `[0,1,2,3,4]`) | 48.3 ms | 0 | **PASS** |
| API-18 | `/api/forecast` | GET | HTTP 200 honest unavailable state | HTTP 200 (`344 B`) | 5.1 ms | 0 | **PASS** |
| API-19 | `/api/forecast/status` | GET | HTTP 200 2-snapshot readiness | HTTP 200 (`254 B`) | 6.8 ms | 0 | **PASS** |
| API-20 | `/api/skills/profile?skill=__NONEXISTENT__` | GET | Graceful 404 JSON (no stack trace) | HTTP 404 (`14.9 ms`) | 14.9 ms | 0 | **PASS** |
| API-21 | 10 Concurrent Requests (`/api/overview` + `/api/ml/skill-clusters`) | GET | 10/10 HTTP 200 | `[200]*10` | — | 0 | **PASS** |
| API-22 | Missing ML Artifacts Fallback (`pytest`) | GET | HTTP 200 `{available: false}` + `/api/overview` healthy | Verified in `test_flask_graceful_fallback_when_model_artifacts_missing` | — | 0 | **PASS** |
