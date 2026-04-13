from __future__ import annotations

import argparse

from app.config import settings
from app.order_mapper import retailcrm_order_to_supabase_row
from app.retailcrm import RetailCRMClient
from app.supabase_sync import upsert_orders


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Синхронизация заказов RetailCRM -> Supabase")
    parser.add_argument("--limit", type=int, default=None, help="Лимит заказов на страницу RetailCRM")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings.validate_retailcrm()
    settings.validate_supabase()
    retail = RetailCRMClient()
    orders = retail.iter_orders(limit=args.limit)
    rows = [retailcrm_order_to_supabase_row(order) for order in orders]
    upserted = upsert_orders(rows)
    print(f"Из RetailCRM получено: {len(orders)}")
    print(f"В Supabase upsert отправлено: {len(rows)}")
    print(f"Ответ Supabase rows: {len(upserted)}")


if __name__ == "__main__":
    main()
