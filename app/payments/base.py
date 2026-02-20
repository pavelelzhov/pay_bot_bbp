from __future__ import annotations

from abc import ABC, abstractmethod

from app.db.models import Plan, User
from app.payments.schemas import PaymentSession, WebhookResult


class PaymentProvider(ABC):
    name: str

    @abstractmethod
    async def create_subscription_payment(self, user: User, plan: Plan) -> PaymentSession:
        raise NotImplementedError

    @abstractmethod
    async def parse_webhook(self, body: bytes, headers: dict[str, str]) -> WebhookResult:
        raise NotImplementedError
