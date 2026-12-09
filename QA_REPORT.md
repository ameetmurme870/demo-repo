# QA Report (`QA_REPORT.md`)

## Test Coverage Summary
- **Backend Automated Suite**: 25 pytest cases across Phases 1–8 + Security QA (`test_phase1.py` .. `test_security_qa.py`).
- **Static Analysis**: `ruff check app tests` (0 errors), `mypy app` strict mode (0 errors across all 52+ backend source files).

## Findings & Fixes Log (Rounds 1 & 2)
| ID | Role | Severity | Finding | Fix Applied | Status |
|---|---|---|---|---|---|
| QA-01 | Tester | High | `safe_text_to_sql` returned 0 rows on SQLite due to hyphenated UUID vs 32-char hex storage | Added dialect-aware `business_id.hex` binding in `analytics.py` | Fixed & Verified |
| QA-02 | Tester | High | `ExpenseCreate.date: date \| None` shadowed `datetime.date` in Pydantic evaluation | Aliased `datetime.date` as `dt_date` in `ops.py` | Fixed & Verified |
| QA-03 | Tester | Medium | `python-multipart` missing for `/chat` file uploads | Added `python-multipart>=0.0.12` to `requirements.txt` | Fixed & Verified |
| QA-04 | Hacker | High | Verified cross-tenant IDOR, mass assignment, forged webhooks, and prompt injection | Enforced `business_id` scoping, `extra="forbid"`, HMAC-SHA256, and `allow_from_untrusted` | Verified (0 open) |
| QA-05 | Normal User | Medium | Needed clear shop-type & real WhatsApp onboarding | Added `business_type` selector + starter catalog + Settings WhatsApp connect | Fixed & Verified |

## Remaining Gaps
- Flutter widget/integration tests (`flutter_app/test/widget_test.dart`) could not be executed locally because `flutter` SDK is not installed on this machine; configured in `.github/workflows/ci.yml`.
