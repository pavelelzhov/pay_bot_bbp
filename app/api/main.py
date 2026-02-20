from __future__ import annotations

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.routers import health, webhooks_cryptomus, webhooks_nowpayments
from app.core.config import get_settings
from app.core.logging import setup_logging

setup_logging()
app = FastAPI(title="Pay Bot API")
app.include_router(health.router)
app.include_router(webhooks_nowpayments.router)
app.include_router(webhooks_cryptomus.router)
if get_settings().sentry_dsn:
    import sentry_sdk

    sentry_sdk.init(dsn=get_settings().sentry_dsn)
Instrumentator().instrument(app).expose(app, include_in_schema=False)
