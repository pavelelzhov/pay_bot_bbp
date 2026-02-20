from __future__ import annotations

from aiogram import Router
from aiogram.types import Message
from sqlalchemy import select

from app.core.config import get_settings
from app.db.models import Plan, User
from app.db.repository import upsert_subscription
from app.db.session import AsyncSessionFactory
from app.payments.cryptomus import CryptomusProvider
from app.payments.nowpayments import NowPaymentsProvider

router = Router()


@router.message(lambda m: m.text == "Купить VIP")
async def buy(msg: Message) -> None:
    async with AsyncSessionFactory() as session:
        user = await session.scalar(select(User).where(User.tg_id == msg.from_user.id))
        if user is None:
            await msg.answer("Сначала /start")
            return
        plan = await session.scalar(select(Plan).where(Plan.code == "m1"))
        assert plan is not None
        provider = NowPaymentsProvider() if get_settings().pay_provider == "nowpayments" else CryptomusProvider()
        sub = await upsert_subscription(session, user.id, plan.id, provider.name)
        payment = await provider.create_subscription_payment(user, plan)
        sub.provider_subscription_id = payment.provider_subscription_id
        await session.commit()
    await msg.answer(f"Оплата: {payment.checkout_url}")
