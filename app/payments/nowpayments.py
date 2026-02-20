from __future__ import annotations

import json

import httpx

from app.core.config import get_settings
from app.db.models import Plan, User
from app.payments.base import PaymentProvider
from app.payments.schemas import PaymentSession, WebhookResult
from app.payments.signature import verify_nowpayments_signature


class NowPaymentsProvider(PaymentProvider):
    name = "nowpayments"

    def __init__(self) -> None:
        self.settings = get_settings()

    async def create_subscription_payment(self, user: User, plan: Plan) -> PaymentSession:
        payload = {
            "price_amount": float(plan.price_usdt),
            "price_currency": "usdttrc20",
            "order_id": f"{user.tg_id}:{plan.code}",
            "order_description": f"VIP {plan.code}",
            "is_fixed_rate": True,
            "ipn_callback_url": f"{self.settings.webhook_base_url}/webhooks/nowpayments",
            "success_url": self.settings.webhook_base_url,
        }
        headers = {"x-api-key": self.settings.nowpayments_api_key}
        async with httpx.AsyncClient(base_url=self.settings.nowpayments_base_url, timeout=30) as client:
            resp = await client.post("/invoice", json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        return PaymentSession(external_payment_id=str(data["id"]), checkout_url=data["invoice_url"])

    async def parse_webhook(self, body: bytes, headers: dict[str, str]) -> WebhookResult:
        payload = json.loads(body)
        sig = headers.get("x-nowpayments-sig", "")
        if not verify_nowpayments_signature(payload, sig, self.settings.nowpayments_ipn_secret):
            raise ValueError("Invalid NOWPayments signature")
        return WebhookResult(
            event_key=str(payload["payment_id"]),
            external_payment_id=str(payload["payment_id"]),
            subscription_id=payload.get("order_id"),
            status=str(payload.get("payment_status", "")),
            amount=float(payload.get("price_amount", 0)),
            currency=str(payload.get("price_currency", "")).lower(),
            user_ref=str(payload.get("order_id", "")),
        )
