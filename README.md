# BizPilot (SA03) — Agentic AI for Small Business Management

An AI-powered platform automating billing, inventory tracking, customer communication, sales reporting, and daily business operations for Indian small businesses (Kirana, Pharmacy, Salon, Restaurant, Boutique).

## Architecture

```mermaid
flowchart LR
  App["Flutter App (Android / Web)"] -->|HTTPS REST + SSE| API["FastAPI Backend"]
  API --> Agent["Orchestrator + 5 Specialists"]
  Agent --> Guard["Guardrails, Approvals & Audit"]
  Agent --> LLM["Gemini LLM (Swappable Interface)"]
  API --> DB["Supabase Postgres + RLS + pgvector"]
  API --> WA["WhatsApp / Telegram / SMTP"]
  API --> Pay["UPI QR + Razorpay"]
```

## Agent Loop

```mermaid
flowchart TD
  In["Owner Text / Voice / Bill Photo"] --> Plan["Plan & Select Tool"]
  Plan --> Val["Pydantic + RBAC + Untrusted Check"]
  Val -->|High Risk| App["Queue Approval Card"]
  Val -->|Low/Medium Risk| Exec["Execute Tool & Verify Totals"]
  Exec --> Ans["Reply in Owner Language + SSE"]
```

## Quick Start (One-Command Backend)

```bash
cp .env.example .env
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

Or with Docker:
```bash
cd backend && docker compose up --build
```

## 5-Minute Demo Script
1. **Onboard**: Open Flutter app (or `POST /api/v1/auth/onboard`), select **Hindi / English / Kannada / Tamil**, pick shop type (**Kirana** default, or Pharmacy/Salon/Restaurant/Boutique), load starter catalog.
2. **Connect Real WhatsApp**: In **Settings -> Connect WhatsApp Business**, enter your Phone Number ID & Access Token (stored encrypted at rest).
3. **AI Voice/Text Billing**: In **Ask AI**, say `"Bill Ramesh 5 kg rice and 2 oil"`. Watch SSE `step` chips stream live, invoice created, stock deducted, and UPI QR PDF ready (`GET /api/v1/invoices/{id}/pdf`).
4. **Human-in-the-Loop Approval**: Ask `"Remind everyone with unpaid bills"`. BizPilot pauses into **Approvals**; approve and verify the **Audit Log** entry.
5. **Money-Leak Detector & Health Score**: Open **Reports** to view the 0–100 Shop Health Score, detected below-cost sales, unusual discounts, and generate a read-only **Accountant Link**.

## Limitations & Future Scope
- Flutter SDK & Docker were not present on the build host; Flutter `analyze`/`test` and Docker builds run in CI (`.github/workflows/ci.yml`) or on a Flutter-equipped workstation.
- Future scope: GST portal direct e-filing, ONDC seller node integration, and regional language voice TTS packs.
