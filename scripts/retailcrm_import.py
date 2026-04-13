from __future__ import annotations

import argparse
from pathlib import Path

from app.config import settings
from app.order_mapper import load_orders_from_json, load_orders_from_xlsx, row_to_retailcrm_order
from app.retailcrm import RetailCRMClient


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Импорт mock-заказов в RetailCRM")
    parser.add_argument("--file", default=settings.mock_orders_path, help="Путь к JSON/XLSX файлу")
    parser.add_argument("--format", choices=["json", "xlsx"], default="json", help="Формат входного файла")
    parser.add_argument("--dry-run", action="store_true", help="Только показать первые 3 заказа без отправки")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings.validate_retailcrm()
    path = Path(args.file)
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")
    rows = load_orders_from_xlsx(path) if args.format == "xlsx" else load_orders_from_json(path)
    print(f"Найдено заказов: {len(rows)}")
    client = RetailCRMClient()
    if args.dry_run:
        for row in rows[:3]:
            print(row_to_retailcrm_order(row))
        return
    ok = 0
    failed = 0
    for row in rows:
        payload = row_to_retailcrm_order(row)
        try:
            result = client.create_order(payload)
            ok += 1
            print(f"OK: {payload['externalId']} -> id={result.get('id')}")
        except Exception as exc:
            failed += 1
            print(f"FAIL: {payload['externalId']} -> {exc}")
    print(f"Готово. Успешно: {ok}, ошибок: {failed}")


if __name__ == "__main__":
    main()
