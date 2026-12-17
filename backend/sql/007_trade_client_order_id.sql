-- Sprint 3 (AB#148): data model for reliable trade execution.
-- Run this in the Supabase SQL Editor after 006_starting_budget.sql.
-- Each trade can carry the id the browser generated for the order. The unique
-- index makes the database refuse the same order twice (for example a double
-- click or a retry after a network error).

alter table trades add column if not exists client_order_id text;

create unique index if not exists trades_user_client_order_idx
  on trades (user_id, client_order_id)
  where client_order_id is not null;
