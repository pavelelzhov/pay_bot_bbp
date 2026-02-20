from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PaymentSession:
    external_payment_id: str
    checkout_url: str
    provider_subscription_id: str | None = None


@dataclass(slots=True)
class WebhookResult:
    event_key: str
    external_payment_id: str
    subscription_id: str | None
    status: str
    amount: float
    currency: str
    user_ref: str
