from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any

import requests

from app.config import settings


def _headers(write: bool = False) -> dict[str, str]:
    key = settings.supabase_service_role_key
    schema = settings.supabase_schema
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Accept-Profile": schema,
    }
    if write:
        headers["Content-Type"] = "application/json"
        headers["Content-Profile"] = schema
        headers["Prefer"] = "resolution=merge-duplicates,return=representation"
    return headers


def _table_url(table_name: str | None = None) -> str:
    table = table_name or settings.supabase_table
    return f"{settings.supabase_url}/rest/v1/{table}"


def upsert_orders(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not rows:
        return []

    response = requests.post(
        _table_url(),
        headers=_headers(write=True),
        params={"on_conflict": "external_id"},
        json=rows,
        timeout=30,
    )

    if response.status_code >= 400:
        raise RuntimeError(f"Supabase upsert error {response.status_code}: {response.text}")
    return response.json() if response.text.strip() else []


def fetch_dashboard_aggregates() -> dict[str, Any]:
    response = requests.get(
        _table_url(),
        headers=_headers(),
        params={
            "select": "external_id,total_sum,created_at,status",
            "order": "created_at.desc",
            "limit": 1000,
        },
        timeout=30,
    )

    if response.status_code >= 400:
        raise RuntimeError(f"Supabase fetch error {response.status_code}: {response.text}")

    rows = response.json()

    total_orders = len(rows)
    total_revenue = sum(float(r.get("total_sum") or 0) for r in rows)
    high_value_count = sum(1 for r in rows if float(r.get("total_sum") or 0) > settings.high_value_threshold)

    by_status: dict[str, int] = defaultdict(int)
    daily_map: dict[str, dict[str, float]] = defaultdict(lambda: {"orders_count": 0, "revenue": 0.0})

    for r in rows:
        status = r.get("status") or "unknown"
        by_status[status] += 1
        created_at = r.get("created_at")
        date_key = "unknown"
        if created_at:
            try:
                date_key = datetime.fromisoformat(created_at.replace("Z", "+00:00")).date().isoformat()
            except ValueError:
                date_key = str(created_at)[:10]
        daily_map[date_key]["orders_count"] += 1
        daily_map[date_key]["revenue"] += float(r.get("total_sum") or 0)

    daily = [
        {"date": date, "orders_count": int(values["orders_count"]), "revenue": round(values["revenue"], 2)}
        for date, values in sorted(daily_map.items())
    ]

    return {
        "summary": {
            "orders_count": total_orders,
            "total_revenue": round(total_revenue, 2),
            "high_value_count": high_value_count,
        },
        "by_status": dict(by_status),
        "daily": daily,
        "recent_orders": rows[:10],
    }
