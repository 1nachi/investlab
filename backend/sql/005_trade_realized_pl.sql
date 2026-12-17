-- Sprint 2 (AB#138): data model for sell orders.
-- Run this in the Supabase SQL Editor after 004_cash_not_negative.sql.
-- A sell order stores its realised profit/loss: (sell price - average buy price) x shares.
-- Buy orders leave the column empty.

alter table trades add column if not exists realized_pl numeric(14, 2);
