from __future__ import annotations

import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.bot.routers import admin, buy, menu, start, subscription
from app.core.config import get_settings
from app.core.logging import setup_logging


async def run_bot() -> None:
    setup_logging()
    settings = get_settings()
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_routers(start.router, menu.router, buy.router, subscription.router, admin.router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run_bot())
