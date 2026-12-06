-- InvestLab minimal Stage 3 schema.
-- Run this in the Supabase SQL Editor before 002_seed.sql.

create extension if not exists pgcrypto;

create table if not exists stocks (
  symbol text primary key,
  name text not null,
  sector text not null,
  price numeric(12, 2) not null check (price > 0),
  previous_close numeric(12, 2) not null check (previous_close > 0),
  is_active boolean not null default true,
  updated_at timestamptz not null default now()
);

create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  email text not null unique,
  name text not null,
  role text not null default 'INVESTOR' check (role in ('INVESTOR', 'INSTRUCTOR', 'ADMIN')),
  status text not null default 'active' check (status in ('active', 'suspended')),
  created_at timestamptz not null default now()
);

create table if not exists portfolios (
  user_id uuid primary key references users(id) on delete cascade,
  cash numeric(14, 2) not null default 100000,
  starting_cash numeric(14, 2) not null default 100000,
  updated_at timestamptz not null default now()
);

create table if not exists holdings (
  user_id uuid not null references users(id) on delete cascade,
  symbol text not null references stocks(symbol),
  shares numeric(14, 4) not null check (shares >= 0),
  average_price numeric(14, 4) not null check (average_price > 0),
  primary key (user_id, symbol)
);

create table if not exists trades (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  executed_at timestamptz not null default now(),
  type text not null check (type in ('BUY', 'SELL')),
  symbol text not null references stocks(symbol),
  shares numeric(14, 4) not null check (shares > 0),
  price numeric(12, 2) not null check (price > 0),
  total numeric(14, 2) not null check (total > 0)
);

create index if not exists trades_user_time_idx on trades (user_id, executed_at desc);

-- The backend talks to PostgREST with the service-role key, so that role needs
-- table privileges even though it bypasses row-level security.
grant usage on schema public to service_role;
grant select, insert, update, delete on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;
alter default privileges in schema public
  grant select, insert, update, delete on tables to service_role;
alter default privileges in schema public
  grant usage, select on sequences to service_role;

