# Telegram VIP Subscription Bot (USDT)

Production-ready repository for Telegram VIP access automation with crypto recurring subscriptions.

## Stack
- Python 3.11, aiogram v3, FastAPI
- PostgreSQL, SQLAlchemy async 2.0, Alembic
- APScheduler worker for grace/expiry notifications
- NOWPayments + Cryptomus providers with signature validation and webhook idempotency

## Quick start (PowerShell)
1. `./scripts/bootstrap.ps1`
2. Set secrets in `.env`
3. `./scripts/dev_up.ps1`
4. Run services locally if needed:
   - `./scripts/run_api.ps1`
   - `./scripts/run_bot.ps1`
   - `./scripts/run_worker.ps1`

## Webhooks
- NOWPayments: `/webhooks/nowpayments` with `x-nowpayments-sig`
- Cryptomus: `/webhooks/cryptomus` with `sign`

## Business rules
- Plans m1/m3/y1 are upserted from env.
- Grace period after failed renewal: 2 days.
- Invite links are one-time, 15 minutes TTL.
- Expiry uses ban + unban kick pattern.
