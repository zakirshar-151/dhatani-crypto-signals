# Railway HTTP 404 fix

The mobile/web client calls `GET /api/signals` and `POST /api/signals/import`. The previous V11 backend contained `/api/bot/*` routes but omitted these signal-history routes, so the client received HTTP 404.

## Apply to the existing Railway FastAPI service

1. Copy `backend/signals_router.py` into the backend repository.
2. In the existing FastAPI app module, add:
   `from backend.signals_router import router as signals_router`
   `app.include_router(signals_router)`
3. Deploy the updated backend to the Railway service currently configured in the app.
4. Attach a Railway Volume mounted at `/data` and set `DHATANI_DB_PATH=/data/dhatani.sqlite3` to persist history.
5. Verify `/api/signals` returns HTTP 200 and `/api/signals/import` accepts a JSON body with a `signals` array.

This is an additive router: it does not replace or alter existing Binance bot routes. Keep exchange secrets in Railway environment variables only.
