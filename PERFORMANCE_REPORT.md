# Performance Report (`PERFORMANCE_REPORT.md`)

## Optimizations Applied
1. **GZip Compression**: `GZipMiddleware(minimum_size=500)` enabled in `backend/app/main.py` for all JSON and static Web UI payloads.
2. **Hot TTL Cache**: `TTLCache(ttl_seconds=15.0)` (`backend/app/core/cache.py`) caches `/api/v1/dashboard/summary` per business and invalidates automatically on invoice creation (`create_invoice_atomic`).
3. **Pagination & Indexed Queries**: All list endpoints (`/products`, `/customers`, `/invoices`) enforce `limit`/`offset` pagination and indexed `business_id` filters.
4. **LLM Fast-Model Routing**: Short single-step intents route to `LLM_MODEL_FAST` (`gemini-2.5-flash-lite`), reserving `LLM_MODEL_MAIN` for multi-step planning.

## Measured Live Latencies (`http://127.0.0.1:8000`)
| Endpoint | Measured Latency | Target Budget |
|---|---|---|
| `GET /` (UDYAM Web UI) | **279.4 ms** | < 300 ms |
| `POST /api/v1/auth/login` (bcrypt + JWT) | **313.4 ms** | < 500 ms |
| `GET /api/v1/dashboard/summary` (cached) | **3.0 ms** | < 300 ms |
| `GET /api/v1/products?limit=20` | **9.8 ms** | < 300 ms |

## Notes
- Flutter mobile frame-time profiling (`flutter run --profile`) requires the Flutter SDK and an Android device/emulator.
