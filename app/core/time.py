from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

MSK = ZoneInfo("Europe/Moscow")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_msk(dt: datetime) -> datetime:
    return dt.astimezone(MSK)
