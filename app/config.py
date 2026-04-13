from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(slots=True)
class Settings:
    retailcrm_base_url: str = os.getenv("RETAILCRM_BASE_URL", "https://zairov5991.retailcrm.ru").rstrip("/")
    retailcrm_api_key: str = os.getenv("RETAILCRM_API_KEY", "")
    retailcrm_site: str = os.getenv("RETAILCRM_SITE", "")
    retailcrm_page_limit: int = int(os.getenv("RETAILCRM_PAGE_LIMIT", "100"))

    supabase_url: str = os.getenv("SUPABASE_URL", "https://vupmawyffxwijcrclbbt.supabase.co").rstrip("/")
    supabase_service_role_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    supabase_schema: str = os.getenv("SUPABASE_SCHEMA", "public")
    supabase_table: str = os.getenv("SUPABASE_TABLE", "orders")

    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")
    high_value_threshold: float = float(os.getenv("HIGH_VALUE_THRESHOLD", os.getenv("ORDER_THRESHOLD", "50000")))
    poll_interval_seconds: int = int(os.getenv("POLL_INTERVAL_SECONDS", os.getenv("POLL_INTERVAL", "60")))

    mock_orders_path: str = os.getenv("MOCK_ORDERS_PATH", "data/mock_orders.json")

    def validate_retailcrm(self) -> None:
        if not self.retailcrm_api_key:
            raise ValueError("Не заполнен RETAILCRM_API_KEY")

    def validate_supabase(self) -> None:
        if not self.supabase_service_role_key:
            raise ValueError("Не заполнен SUPABASE_SERVICE_ROLE_KEY")

    def validate_telegram(self) -> None:
        if not self.telegram_bot_token:
            raise ValueError("Не заполнен TELEGRAM_BOT_TOKEN")
        if not self.telegram_chat_id:
            raise ValueError("Не заполнен TELEGRAM_CHAT_ID")


settings = Settings()
