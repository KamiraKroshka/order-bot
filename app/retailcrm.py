from __future__ import annotations

import json
from typing import Any

import requests

from app.config import settings


class RetailCRMClient:
    def __init__(self, base_url: str | None = None, api_key: str | None = None, site: str | None = None) -> None:
        self.base_url = (base_url or settings.retailcrm_base_url).rstrip("/")
        self.api_key = api_key or settings.retailcrm_api_key
        self.site = site or settings.retailcrm_site
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "retailcrm-supabase-bot/1.1"})

    def _url(self, path: str) -> str:
        return f"{self.base_url}/api/v5{path}"

    def create_order(self, order: dict[str, Any]) -> dict[str, Any]:
        payload = {
            "apiKey": self.api_key,
            "order": json.dumps(order, ensure_ascii=False),
        }

        # site передаем только если он реально задан
        if self.site:
            payload["site"] = self.site

        response = self.session.post(
            self._url("/orders/create"),
            data=payload,
            timeout=30,
        )

        # Показываем реальный текст ошибки RetailCRM
        if response.status_code >= 400:
            raise RuntimeError(
                f"RetailCRM create order error {response.status_code}: {response.text}"
            )

        data = response.json()
        if not data.get("success", False):
            raise RuntimeError(f"RetailCRM order create error: {data}")
        return data

    def list_orders(self, page: int = 1, limit: int | None = None) -> dict[str, Any]:
        params = {
            "apiKey": self.api_key,
            "page": page,
            "limit": limit or settings.retailcrm_page_limit,
        }
        response = self.session.get(self._url("/orders"), params=params, timeout=30)

        if response.status_code >= 400:
            raise RuntimeError(
                f"RetailCRM list orders error {response.status_code}: {response.text}"
            )

        data = response.json()
        if not data.get("success", False):
            raise RuntimeError(f"RetailCRM orders list error: {data}")
        return data

    def iter_orders(self, limit: int | None = None) -> list[dict[str, Any]]:
        page = 1
        all_orders: list[dict[str, Any]] = []

        while True:
            data = self.list_orders(page=page, limit=limit)
            orders = data.get("orders", [])
            if not orders:
                break

            all_orders.extend(orders)

            pagination = data.get("pagination") or {}
            total_pages = pagination.get("totalPageCount") or pagination.get("pagesCount") or page
            if page >= total_pages:
                break

            page += 1

        return all_orders