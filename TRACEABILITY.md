# BizPilot (SA03) — Problem Statement Traceability Matrix

| SA03 Requirement | Implemented Capabilities | Backend Tools / Services | Flutter Screens | Proof (Tests) |
|---|---|---|---|---|
| **AI-Powered** | Gemini native tool calling, SSE streaming, voice/photo intake, memory | `orchestrator.py`, `gemini.py`, `remember` | `chat_screen.dart`, `home_screen.dart` | `test_phase3.py` |
| **Automate Billing** | Atomic GST invoices, multi-unit conversions, hold/resume, returns, PDF + UPI QR, payment guard | `services/billing.py`, `create_invoice_from_names` | `bills_screen.dart`, `chat_screen.dart` | `test_phase2.py`, `test_phase3.py` |
| **Inventory Tracking** | Auto stock deduction, low-stock/expiry/dead-stock alerts, POs, missed demand, local aliases | `services/inventory.py`, `check_stock`, `run_stock_watch` | `inventory_screen.dart` | `test_phase2.py`, `test_phase7_8.py` |
| **Customer Communication** | Real Meta WhatsApp / Telegram / SMTP adapters, consent & quiet hours, live-data bot, supplier loop, loyalty, self-order | `integrations/messaging.py`, `services/comms.py` | `customers_screen.dart`, `settings_screen.dart` | `test_phase5.py` |
| **Sales Reporting** | Dashboard summary, P&L, Money-Leak Detector, Health Score, Safe Text-to-SQL, GST CSV, Loan-Ready PDF, Accountant Links | `services/analytics.py`, `get_sales_summary` | `reports_screen.dart`, `home_screen.dart` | `test_phase6.py` |
| **Business Operations** | Daily briefing, weekly coach, tasks, expenses, day-end close + lock, promise reminders | `jobs/scheduler.py`, `api/v1/ops.py` | `home_screen.dart`, `settings_screen.dart` | `test_phase2.py`, `test_phase7_8.py` |
| **Agentic & Guardrails** | Risk gating, Approvals inbox, Audit Log, Undo, Prompt-Injection defence, Adaptive Autonomy, AI Pause kill switch | `guardrails/approvals.py`, `guardrails/injection.py` | `approvals_screen.dart`, `settings_screen.dart` | `test_phase4.py`, `test_security_qa.py` |
| **Small-Business Fit** | Shop-type onboarding (`kirana`/`pharmacy`/`salon`/`restaurant`/`boutique`), 4 languages (`en`/`hi`/`kn`/`ta`), Simple Mode, Low-Bandwidth Mode | `api/v1/auth.py`, `l10n/*.arb` | `onboarding_screen.dart`, `settings_screen.dart` | `test_phase2.py`, `widget_test.dart` |
