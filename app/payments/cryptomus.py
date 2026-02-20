from __future__ import annotations

import uuid
from typing import Any

import httpx

from app.core.config import get_settings
from app.db.models import Plan, User
from app.payments.base import PaymentProvider
from app.payments.schemas import PaymentSession, WebhookResult
from app.payments.signature import verify_cryptomus_signature


class CryptomusProvider(PaymentProvider):
    name = "cryptomus"

    def __init__(self) -> None:
        self.settings = get_settings()

    def _interval(self, plan: Plan) -> str:
        if plan.code == "m1":
            return "monthly"
        if plan.code == "m3":
            return "three_month"
        return "three_month"

    async def create_subscription_payment(self, user: User, plan: Plan) -> PaymentSession:
        order_id = f"{user.tg_id}:{plan.code}:{uuid.uuid4().hex[:8]}"
        payload: dict[str, Any] = {
            "amount": str(plan.price_usdt),
            "currency": "USDT",
            "order_id": order_id,
            "url_callback": f"{self.settings.webhook_base_url}/webhooks/cryptomus",
            "is_payment_multiple": False,
            "to_currency": "USDT",
            "lifetime": 900,
            "subtract": 0,
            "accuracy_payment_percent": 0.0,
        }
        async with httpx.AsyncClient(base_url=self.settings.cryptomus_base_url, timeout=30) as client:
            resp = await client.post(
                "/payment",
                headers={"merchant": self.settings.cryptomus_merchant_id},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()["result"]
        return PaymentSession(
            external_payment_id=str(data["uuid"]),
            checkout_url=data["url"],
            provider_subscription_id=f"{user.tg_id}:{self._interval(plan)}",
        )

    async def parse_webhook(self, body: bytes, headers: dict[str, str]) -> WebhookResult:
        sign = headers.get("sign", "")
        if not verify_cryptomus_signature(body, sign, self.settings.cryptomus_api_key):
            raise ValueError("Invalid Cryptomus signature")
        import json

        payload = json.loads(body)
        return WebhookResult(
            event_key=str(payload["uuid"]),
            external_payment_id=str(payload["uuid"]),
            subscription_id=str(payload.get("order_id", "")),
            status=str(payload.get("status", "")),
            amount=float(payload.get("amount", 0)),
            currency=str(payload.get("currency", "")).lower(),
            user_ref=str(payload.get("order_id", "")),
        )
