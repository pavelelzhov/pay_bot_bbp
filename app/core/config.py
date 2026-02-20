from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    database_url: str = Field(alias="DATABASE_URL")
    bot_token: str = Field(alias="BOT_TOKEN")
    bot_username: str = Field(alias="BOT_USERNAME")
    admin_tg_ids: str = Field(alias="ADMIN_TG_IDS")
    group_chat_id: int = Field(alias="GROUP_CHAT_ID")
    pay_provider: str = Field(alias="PAY_PROVIDER", default="nowpayments")

    nowpayments_api_key: str = Field(alias="NOWPAYMENTS_API_KEY", default="")
    nowpayments_ipn_secret: str = Field(alias="NOWPAYMENTS_IPN_SECRET", default="")
    nowpayments_base_url: str = Field(alias="NOWPAYMENTS_BASE_URL", default="https://api.nowpayments.io/v1")

    cryptomus_api_key: str = Field(alias="CRYPTOMUS_API_KEY", default="")
    cryptomus_merchant_id: str = Field(alias="CRYPTOMUS_MERCHANT_ID", default="")
    cryptomus_base_url: str = Field(alias="CRYPTOMUS_BASE_URL", default="https://api.cryptomus.com/v1")

    webhook_base_url: str = Field(alias="WEBHOOK_BASE_URL")
    sentry_dsn: str = Field(alias="SENTRY_DSN", default="")

    plan_m1_price: int = Field(alias="PLAN_M1_PRICE", default=29)
    plan_m3_price: int = Field(alias="PLAN_M3_PRICE", default=79)
    plan_y1_price: int = Field(alias="PLAN_Y1_PRICE", default=249)

    @property
    def admin_ids(self) -> set[int]:
        return {int(x.strip()) for x in self.admin_tg_ids.split(",") if x.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
