# SkillPulse — Regression Test Results

**Execution Date:** `2026-11-30`

| Test ID | Suite / Category | Command / Scope | Expected | Actual | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| REG-01 | ML & Backend Pytest | `python -m pytest -v tests/test_skill_clustering.py tests/test_skillpulse.py` | All 17 tests pass | **`17 passed in 10.53s`** | **PASS** |
| REG-02 | Storage & Raw Data Integrity | `python scripts/verify_storage.py` | `166` sources, `39/39` hashes, `30/30` artifacts | **PASSED** (`166`, `39/39`, `30/30`) | **PASS** |
| REG-03 | All 19 Flask API Routes + Concurrency | Live HTTP check on `127.0.0.1:5000` | 19/19 HTTP 200, 0 PII, 10/10 concurrent | **19/19 HTTP 200**, `4.0–102.2ms`, `0` PII, `10/10` concurrent | **PASS** |
| REG-04 | Frontend ESLint | `npm run lint` | `0` errors | `0` errors (`2` pre-existing react-refresh warnings) | **PASS** |
| REG-05 | Frontend Production Build | `npm run build` | Clean Vite build | `vite build` succeeded (`dist/` built cleanly) | **PASS** |
| REG-06 | Desktop & Tablet Visual Preservation | Browser check `1920×1080`, `1440×900`, `1280×800`, `768×1024` | 0 overflow, 0 console errors, 0 failed API | **PASS** across all 4 viewports | **PASS** |
| REG-07 | `/clustering` ML Integration (Desktop & Mobile) | Browser check `1440×900` & `375×812` | Live `K=5` model, 5 clusters in legend, 0 overflow | **PASS** (`5/5` clusters in legend, `0` overflow on both) | **PASS** |
| REG-08 | All 9 App Routes + `/skills` & `/cities` Aliases | Browser check at `1440×900` | 0 console errors, 0 failed API, interactive filters work | **PASS** across all 9 routes + 2 aliases | **PASS** |
| REG-09 | Mobile Overview (`430×932` & `375×812`) | Browser check after CSS fix | 0 overflow & 0 card overlap | `430×932` overflow **PASS**; `430px` card overlap & `375px` 16px right padding remain (BUG-07) | **PARTIAL** |


---

## Final 10-Viewport Remediation Retest (`2026-11-30`)

| Test ID | Scope | Expected | Actual | Status |
| :--- | :--- | :--- | :--- | :---: |
| REG-10 | All 10 Viewports (`320×640`, `360×800`, `375×812`, `390×844`, `414×896`, `430×932`, `768×1024`, `1280×800`, `1440×900`, `1920×1080`) | `0px` horizontal overflow, `0` card/pill overlap, both insight cards visible on mobile, identical desktop/tablet | **10/10 PASS** (`scrollDelta = 0`, `anyPillOverlap = false`, `0` console/network errors) | **PASS** |
