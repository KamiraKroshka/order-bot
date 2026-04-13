CREATE SCHEMA IF NOT EXISTS api;

CREATE TABLE IF NOT EXISTS api.orders (
  id bigserial PRIMARY KEY,
  external_id text UNIQUE NOT NULL,
  retailcrm_id bigint,
  number text,
  status text,
  first_name text,
  last_name text,
  phone text,
  email text,
  total_sum numeric(12,2) DEFAULT 0,
  items_count integer DEFAULT 0,
  created_at timestamptz,
  uploaded_at timestamptz DEFAULT now()
);

CREATE UNIQUE INDEX IF NOT EXISTS api_orders_external_id_idx
  ON api.orders(external_id);

-- 1. Полные права на схему
GRANT USAGE  ON SCHEMA api TO anon, authenticated, service_role;
GRANT CREATE ON SCHEMA api TO service_role;

-- 2. Полные права на таблицу (явно)
GRANT ALL ON api.orders TO anon, authenticated, service_role;

-- 3. Права на последовательность id
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA api TO anon, authenticated, service_role;

-- 4. Дефолтные права на будущие объекты
ALTER DEFAULT PRIVILEGES IN SCHEMA api
  GRANT ALL ON TABLES TO anon, authenticated, service_role;

ALTER DEFAULT PRIVILEGES IN SCHEMA api
  GRANT USAGE, SELECT ON SEQUENCES TO anon, authenticated, service_role;

-- 5. Перезагрузить конфиг PostgREST

NOTIFY pgrst, 'reload schema';