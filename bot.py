from __future__ import annotations

import logging
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from app.config import settings
from app.order_mapper import load_orders_from_json, row_to_retailcrm_order, retailcrm_order_to_supabase_row
from app.retailcrm import RetailCRMClient
from app.supabase_sync import fetch_dashboard_aggregates, upsert_orders


logging.basicConfig(format="%(asctime)s | %(levelname)s | %(name)s | %(message)s", level=logging.INFO)
logger = logging.getLogger("retailcrm_bot")
seen_high_value_orders: set[str] = set()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Привет. Я слежу за заказами из RetailCRM.\n"
        "Используй команды:\n"
        "/import_mock\n"
        "/sync\n"
        "/stats"
    )
    await update.message.reply_text(text)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)


async def import_mock(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings.validate_retailcrm()
    retail = RetailCRMClient()
    rows = load_orders_from_json(Path(settings.mock_orders_path))
    ok = failed = 0
    for row in rows:
        payload = row_to_retailcrm_order(row)
        try:
            retail.create_order(payload)
            ok += 1
        except Exception:
            failed += 1
            logger.exception("Ошибка импорта %s", payload["externalId"])
    await update.message.reply_text(f"Импорт завершён. Успешно: {ok}, ошибок: {failed}")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Unhandled exception:", exc_info=context.error)


async def sync_now(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    synced = sync_orders_to_supabase()
    await update.message.reply_text(f"Синхронизация завершена. Обработано заказов: {synced}")


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings.validate_supabase()
    data = fetch_dashboard_aggregates()
    summary = data["summary"]
    text = (
        f"Заказов: {summary['orders_count']}\n"
        f"Оборот: {summary['total_revenue']:.0f} ₸\n"
        f"Дорогих заказов (>{settings.high_value_threshold:.0f} ₸): {summary['high_value_count']}"
    )
    await update.message.reply_text(text)


def sync_orders_to_supabase() -> int:
    settings.validate_retailcrm()
    settings.validate_supabase()
    retail = RetailCRMClient()
    orders = retail.iter_orders()
    rows = [retailcrm_order_to_supabase_row(order) for order in orders]
    upsert_orders(rows)
    return len(rows)


async def monitor_high_value_orders(context: ContextTypes.DEFAULT_TYPE) -> None:
    settings.validate_retailcrm()
    retail = RetailCRMClient()
    orders = retail.iter_orders(limit=100)
    for order in orders:
        order_id = str(order.get("externalId") or order.get("id"))
        total_sum = float(order.get("totalSumm") or order.get("totalAmount") or order.get("summ") or 0)
        if total_sum < settings.high_value_threshold or order_id in seen_high_value_orders:
            continue
        seen_high_value_orders.add(order_id)
        text = (
            "🚨 Новый крупный заказ\n"
            f"ID: {order_id}\n"
            f"Сумма: {total_sum:.0f} ₸\n"
            f"Статус: {order.get('status')}\n"
            f"Клиент: {((order.get('firstName') or '') + ' ' + (order.get('lastName') or '')).strip()}"
        )
        await context.bot.send_message(chat_id=settings.telegram_chat_id, text=text)


def build_app() -> Application:
    settings.validate_telegram()
    app = Application.builder().token(settings.telegram_bot_token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("import_mock", import_mock))
    app.add_handler(CommandHandler("sync", sync_now))
    app.add_handler(CommandHandler("stats", stats))
    app.add_error_handler(error_handler)
    if app.job_queue:
        app.job_queue.run_repeating(monitor_high_value_orders, interval=settings.poll_interval_seconds, first=5)
    return app


if __name__ == "__main__":
    application = build_app()
    application.run_polling(allowed_updates=Update.ALL_TYPES)
