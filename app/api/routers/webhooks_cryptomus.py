from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import event_exists, persist_event
from app.db.session import get_db_session
from app.payments.cryptomus import CryptomusProvider
from app.services.subscriptions import apply_payment_success

router = APIRouter(prefix="/webhooks")


@router.post("/cryptomus")
async def cryptomus_webhook(
    request: Request,
    sign: str = Header(default=""),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, bool]:
    body = await request.body()
    provider = CryptomusProvider()
    try:
        result = await provider.parse_webhook(body, {"sign": sign})
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    if await event_exists(session, provider.name, result.event_key):
        return {"ok": True}
    await persist_event(session, provider.name, result.event_key, body.decode())
    if result.status in {"paid", "paid_over"}:
        await apply_payment_success(session, provider.name, result.external_payment_id, result.user_ref, result.amount, result.currency)
    await session.commit()
    return {"ok": True}
