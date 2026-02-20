from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import utc_now
from app.db.models import Payment, Plan, Subscription, SubscriptionStatus


def _extract_tgid(user_ref: str) -> int:
    token = user_ref.split(":", 1)[0]
    return int(token)


async def apply_payment_success(
    session: AsyncSession,
    provider: str,
    external_payment_id: str,
    user_ref: str,
    amount: float,
    currency: str,
) -> Subscription:
    tg_id = _extract_tgid(user_ref)
    sub = await session.scalar(select(Subscription).join(Subscription.user).where((Subscription.user.has(tg_id=tg_id))))
    if sub is None:
        raise ValueError("Subscription not found")
    plan = await session.get(Plan, sub.plan_id)
    if not plan:
        raise ValueError("Plan not found")
    if currency.lower() not in {"usdt", "usdttrc20"}:
        raise ValueError("Only USDT accepted")
    if float(plan.price_usdt) != float(amount):
        raise ValueError("Amount mismatch")
    session.add(
        Payment(
            user_id=sub.user_id,
            plan_id=sub.plan_id,
            provider=provider,
            external_payment_id=external_payment_id,
            amount_usdt=amount,
            currency=currency,
            status="paid",
            created_at=utc_now(),
        )
    )
    base = sub.current_period_end if sub.current_period_end and sub.current_period_end > utc_now() else utc_now()
    sub.current_period_end = base + timedelta(days=plan.interval_days)
    sub.status = SubscriptionStatus.active.value
    sub.grace_until = None
    if sub.plan.code == "y1" and provider == "cryptomus":
        sub.y1_cycle_counter += 1
        if sub.y1_cycle_counter >= 4:
            sub.auto_renew = False
    return sub


async def apply_payment_fail(session: AsyncSession, user_id: int) -> Subscription:
    sub = await session.scalar(select(Subscription).where(Subscription.user_id == user_id))
    if sub is None:
        raise ValueError("Subscription not found")
    sub.status = SubscriptionStatus.grace.value
    sub.grace_until = utc_now() + timedelta(days=2)
    return sub
