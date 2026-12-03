# SkillPulse — Security & Privacy QA Report

**Audit Date:** `2026-11-30`  
**Scope:** Application-level code review, live API PII scan, input validation, CORS, debug mode, and error-leakage testing. *(Note: This is an engineering QA security review, not a formal third-party penetration test or security certification.)*

| Test ID | Category | Test Scenario | Expected Result | Actual Result | Status | Severity |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| SEC-01 | Privacy / PII | Scan all 19 live Flask API responses for emails & Indian mobile numbers | `0` PII matches | `0` emails and `0` Indian phone numbers across all 19 endpoints | **PASS** | Critical |
| SEC-02 | Privacy / PII | Verify `data/interim/pii_redacted/` redaction completeness | `0` remaining emails/phones | `6,662` emails & `11,172` phones redacted; `0` remaining (`test_03_pii_redaction_emails_and_indian_phones`) | **PASS** | Critical |
| SEC-03 | Debug & Secrets | Inspect `backend/` & `frontend/` for hardcoded secrets & debug mode | No secrets; `FLASK_DEBUG=false` | No hardcoded credentials/API keys; Flask runs with `FLASK_DEBUG=false` | **PASS** | High |
| SEC-04 | Input Validation | Query `/api/skills/profile?skill=__NONEXISTENT__` & invalid inference inputs | Safe 404 / `ValueError`, no stack trace | Returns clean JSON 404 / `ValueError` without internal stack trace leakage | **PASS** | High |
| SEC-05 | CORS | Verify restricted CORS configuration in `backend/app.py` | Only configured localhost origins allowed | Restricted CORS header applied (`test_09_all_17_flask_endpoints_cors_and_privacy`) | **PASS** | Medium |
| SEC-06 | File Integrity | Verify raw datasets under `sources/` remain read-only / unmodified | `166` original files intact | `scripts/verify_storage.py` PASSED (`166` files, `39/39` SHA-256 hashes verified) | **PASS** | High |
