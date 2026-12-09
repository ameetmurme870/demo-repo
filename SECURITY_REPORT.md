# Security Report (`SECURITY_REPORT.md`)

## 1. Threat Model (STRIDE Summary)
- **Spoofing**: Mitigated via Supabase/JWT verification (`decode_access_token`), password hashing (`bcrypt`), and HMAC-SHA256 webhook verification (`verify_hmac_signature`).
- **Tampering**: Mitigated via strict Pydantic v2 (`extra="forbid"`), atomic DB transactions for stock/invoices, immutable `audit_log`, and `DayClose` day locking.
- **Repudiation**: All approvals, rejections, undos, and accountant link accesses are recorded in `audit_log`.
- **Information Disclosure**: Phone numbers masked in JSON logs (`mask_pii`); integration credentials encrypted at rest via Fernet; `flutter_app/lib` verified free of any API secrets; Supabase RLS enabled on all 54 tables + private Storage buckets.
- **Denial of Service / Abuse**: `AGENT_MAX_STEPS=8`, 5 MB upload size limit, `LIMIT 100` on `safe_text_to_sql`.
- **Elevation of Privilege / LLM Risks**: Server-side RBAC (`owner`/`manager`/`cashier`), `allow_from_untrusted=False` on privileged tools, high-risk actions never auto-upgraded in `AutonomyRule`.

## 2. Automated Security Checks
- `test_phase1.py`: Anon denial (`401`), Cashier blocked from owner routes (`403`), tenant isolation, and `rls_policies.sql` coverage across all 54 tables.
- `test_phase4.py`: Prompt-injection detection & untrusted tool blocking.
- `test_phase5.py`: Forged WhatsApp webhook signature rejected (`401`).
- `test_phase6.py`: `safe_text_to_sql` rejects `DROP`, `DELETE`, non-whitelisted tables, and unscoped queries (`403`).
- `test_security_qa.py`: Cross-tenant IDOR blocked (`404`), mass assignment blocked (`422`), zero secrets in `flutter_app/lib`.

## 3. Residual Risks & Notes
- Live Supabase RLS execution against a hosted Postgres instance and APK decompilation scan (`apktool`/`jadx`) should be run when deploying to Supabase Cloud and building the release APK on a Flutter-equipped runner.
