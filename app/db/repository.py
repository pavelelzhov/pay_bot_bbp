from __future__ import annotations

import secrets
from datetime import timedelta

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import utc_now
from app.db.models import NotificationLog, Plan, Subscription, SubscriptionStatus, User, WebhookEvent


async def get_or_create_user(session: AsyncSession, tg_id: int, username: str | None, referrer: int | None = None) -> User:
    user = await session.scalar(select(User).where(User.tg_id == tg_id))
    if user:
        return user
    referrer_user_id = None
    if referrer:
        referrer_obj = await session.scalar(select(User).where(User.tg_id == referrer))
        referrer_user_id = referrer_obj.id if referrer_obj else None
    user = User(
        tg_id=tg_id,
        username=username,
        referrer_user_id=referrer_user_id,
        referral_code=secrets.token_urlsafe(6),
        created_at=utc_now(),
    )
    session.add(user)
    await session.flush()
    return user


async def get_subscription_for_user(session: AsyncSession, user_id: int) -> Subscription | None:
    return await session.scalar(select(Subscription).where(Subscription.user_id == user_id))


async def upsert_subscription(session: AsyncSession, user_id: int, plan_id: int, provider: str) -> Subscription:
    sub = await get_subscription_for_user(session, user_id)
    if sub:
        sub.plan_id = plan_id
        sub.provider = provider
        sub.status = SubscriptionStatus.pending_payment.value
        return sub
    sub = Subscription(user_id=user_id, plan_id=plan_id, provider=provider, status=SubscriptionStatus.pending_payment.value)
    session.add(sub)
    await session.flush()
    return sub


async def event_exists(session: AsyncSession, provider: str, event_key: str) -> bool:
    existing = await session.scalar(select(WebhookEvent.id).where(WebhookEvent.provider == provider, WebhookEvent.event_key == event_key))
    return existing is not None


async def persist_event(session: AsyncSession, provider: str, event_key: str, payload: str) -> None:
    session.add(WebhookEvent(provider=provider, event_key=event_key, payload=payload, processed_at=utc_now()))


async def set_grace(sub: Subscription, days: int = 2) -> None:
    sub.status = SubscriptionStatus.grace.value
    sub.grace_until = utc_now() + timedelta(days=days)


async def was_notified(session: AsyncSession, user_id: int, kind: str, dedupe_key: str) -> bool:
    return await session.scalar(
        select(NotificationLog.id).where(NotificationLog.user_id == user_id, NotificationLog.kind == kind, NotificationLog.dedupe_key == dedupe_key)
    ) is not None


async def mark_notified(session: AsyncSession, user_id: int, kind: str, dedupe_key: str) -> None:
    session.add(NotificationLog(user_id=user_id, kind=kind, dedupe_key=dedupe_key, sent_at=utc_now()))


def plans_query() -> Select[tuple[Plan]]:
    return select(Plan)
