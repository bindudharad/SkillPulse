# SkillPulse — Master Test Cases Matrix

| TC ID | Journey / Category | Steps | Expected Result | Status |
|---|---|---|---|---|
| TC-01 | Journey 1: Dashboard Overview | Open `/`, inspect Hero, KPI cards, charts | Real API KPIs (`32,438` jobs, `18,468` skills, `19` roles, `304` cities) & charts load with 0 console errors | PASS |
| TC-02 | Global Filter & Reset | Select `City = Bangalore` on Overview, then click `Reset Filters` | Postings drop to `9,415`, Top 10 Skills re-rank for Bangalore, Reset restores `32,438` | PASS |
| TC-03 | Journey 2: Skill Explorer | Navigate to `/explorer`, select `Python` | Shows `4,959` jobs (`15.29%`), `₹18 LPA` median (`n=697`), co-occurring skills, top roles & cities | PASS |
| TC-04 | Journey 3: Geographic Analysis | Open `/geography`, inspect India map & Bangalore skills | Verified WGS84 map markers, non-overlapping anchor labels, city-denominator bar chart | PASS |
| TC-05 | Journey 4: Role Analysis | Open `/roles`, inspect `Software Engineer` & switch roles | 19 role pills, role KPIs (`16,676`, `₹5.88 LPA`), role-specific skill % chart | PASS |
| TC-06 | Journey 5: Salary Insights | Open `/salaries` | Disclosure caveat (`19.66%`), ascending experience bands, skill quartiles & Jobspiq CC BY 4.0 table | PASS |
| TC-07 | Journey 6: Skill Clustering | Open `/clustering` | `K=5`, final saved pipeline Silhouette `0.2549` (updated from earlier pre-pipeline prototype `0.2525`), Mean ARI `0.9755`, `1,350` skills scatter plot (all 5 clusters) & centroid table | PASS |
| TC-08 | Journey 7: Forecasting Gate | Open `/forecasting` | Displays `"Forecasting is currently unavailable because sufficient consistent historical data is not available."` (`2 / 18`) | PASS |
| TC-09 | Journey 8: Browser Print / Save as PDF | Inspect `@media print` stylesheet & topbar Print button | Hides `.no-print` chrome, renders clean browser-printable layout *(Note: dedicated downloadable PDF & Excel `.xlsx` exports are NOT IMPLEMENTED)* | PASS (Browser Print Only) |
| TC-10 | Journey 9: Mobile Navigation | Resize to `390×844` & `375×812`, open mobile drawer | Zero horizontal overflow, drawer exposes all 9 routes | PASS |
| TC-11 | Invalid Route 404 Fallback | Open `/nonexistent-page` | Renders `404 · Page Not Found` card with working `Back to Overview` link | PASS |
| TC-12 | Journey 10: Backend Unavailable | Verified `ErrorState` component with Retry button & Flask 503 guard | Friendly error panel renders when API fails; live manual server-stop test not separately captured in browser | PARTIAL / UNIT-VERIFIED |
