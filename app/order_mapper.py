from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_orders_from_json(path: str | Path) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_orders_from_xlsx(path: str | Path) -> list[dict[str, Any]]:
    """Читает заказы из .xlsx и возвращает список словарей (как в JSON)."""
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h else f"col_{i}" for i, h in enumerate(rows[0])]
    result: list[dict[str, Any]] = []
    for row in rows[1:]:
        record = {headers[i]: cell for i, cell in enumerate(row) if i < len(headers)}
        # Генерируем external_id если его нет
        if "external_id" not in record or not record["external_id"]:
            row_num = record.get("row_number") or (len(result) + 1)
            record["external_id"] = f"mock-{int(row_num):04d}"
        result.append(record)
    wb.close()
    return result


def _get(row: dict[str, Any], *keys: str, default: Any = "") -> Any:
    """Достаёт значение по первому найденному ключу (поддержка и RU, и EN ключей)."""
    for k in keys:
        val = row.get(k)
        if val is not None:
            return val
    return default


def row_to_retailcrm_order(row: dict[str, Any]) -> dict[str, Any]:
    """Преобразует строку (из JSON/XLSX) в payload для RetailCRM.

    Поддерживает как русские ключи (из mock_orders.json), так и английские.
    """
    return {
        "externalId": row.get("external_id", ""),
        "firstName": _get(row, "Имя", "first_name"),
        "lastName": _get(row, "Фамилия", "last_name"),
        "phone": _get(row, "Телефон", "phone"),
        "email": _get(row, "Email", "email"),
        "customerComment": f"UTM Source: {_get(row, 'UTM Source', 'utm_source')}",
        "items": [
            {
                "productName": _get(row, "Товар", "product_name", default="Товар"),
                "initialPrice": float(_get(row, "Цена", "price", default=0)),
                "quantity": int(_get(row, "Кол-во", "quantity", default=1)),
            }
        ],
    }


def retailcrm_order_to_supabase_row(order: dict[str, Any]) -> dict[str, Any]:
    customer = order.get("customer") or {}

    first_name = order.get("firstName") or customer.get("firstName") or ""
    last_name = order.get("lastName") or customer.get("lastName") or ""

    total_sum = (
        order.get("totalSumm")
        or order.get("totalAmount")
        or order.get("summ")
        or 0
    )

    retailcrm_id = order.get("id")
    external_id = order.get("externalId")

    phones = customer.get("phones") or []
    customer_phone = phones[0].get("number") if phones else None

    items = order.get("items") or []

    return {
        "external_id": external_id or f"retailcrm-{retailcrm_id}",
        "retailcrm_id": retailcrm_id,
        "number": order.get("number"),
        "status": order.get("status"),
        "first_name": first_name,
        "last_name": last_name,
        "phone": order.get("phone") or customer_phone,
        "email": order.get("email") or customer.get("email"),
        "total_sum": float(total_sum or 0),
        "items_count": len(items),
        "created_at": order.get("createdAt"),
    }
