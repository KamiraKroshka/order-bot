Описания процесса:
Промты:
Первый промт был Cloud чтоб он форматировал формат файла с заказами xlsx
После в gemini писал запрос как получить Api RetailCRM и Supabase 
После составил промт в gpt чтоб он создал телеграмм бота на языке phyton для загрузки заказов в RetailCRM и после передавал Supabase

Загвоздка была изначально, что RetailCRM не принимал все поля по api, решения было удалить след поля:
status
orderType
orderMethod
delivery
customFields
offer

И так же, через API не получалось создать базу данных в Supabase пришлось делать это на платформе Supabase

















# RetailCRM → Supabase → Dashboard → Telegram bot

Готовый Python-проект для:

1. загрузки тестовых заказов в RetailCRM;
2. синхронизации заказов из RetailCRM в Supabase;
3. показа дашборда с графиком заказов;
4. Telegram-уведомлений о заказах дороже 50 000 ₸.

## Что уже подготовлено

- `data/mock_orders.json` — JSON, собранный из вашего `mock_orders.xlsx`
- `scripts/retailcrm_import.py` — импорт заказов в RetailCRM
- `scripts/retailcrm_to_supabase.py` — синхронизация заказов в Supabase
- `bot.py` — Telegram-бот + мониторинг дорогих заказов
- `dashboard/api/index.py` — FastAPI-страница для Vercel
- `supabase/schema.sql` — таблица для Supabase

## 1) Установка

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

## 2) Заполнить `.env`

Обязательно укажите:

- `RETAILCRM_API_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

`SUPABASE_URL` уже подставлен по project ref `vupmawyffxwijcrclbbt`.

## 3) Создать таблицу в Supabase

Откройте SQL Editor и выполните `supabase/schema.sql`.

## 4) Загрузить mock-заказы в RetailCRM

```bash
python scripts/retailcrm_import.py
```

Если хотите грузить прямо из Excel:

```bash
python scripts/retailcrm_import.py --file /mnt/data/mock_orders.xlsx --format xlsx
```

## 5) Синхронизация RetailCRM → Supabase

```bash
python scripts/retailcrm_to_supabase.py
```

## 6) Запуск Telegram-бота

```bash
python bot.py
```

Команды:

- `/start`
- `/help`
- `/sync` — синк RetailCRM → Supabase вручную
- `/import_mock` — импорт mock заказов вручную
- `/stats` — короткая сводка по таблице Supabase

## 7) Дашборд на Vercel

1. Залейте папку проекта в GitHub.
2. В Vercel создайте новый проект.
3. В качестве Root Directory выберите `dashboard`.
4. Добавьте env:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `SUPABASE_TABLE`
5. Deploy.

## Важные замечания

- Секреты не зашиты в код.
- Токены, которые были отправлены в чат, лучше перевыпустить.
- Поля заказа в RetailCRM могут отличаться в зависимости от ваших справочников и настроек магазина. Если CRM требует дополнительные обязательные поля, добавьте их в `app/order_mapper.py`.
