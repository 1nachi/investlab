-- Sprint 1 (AB#143): data model for the sell quantity check.
-- Run this in the Supabase SQL Editor after 001_schema.sql and 002_seed.sql.
-- The view exposes how many shares each user owns of each symbol, so the
-- backend can check a sell order against the owned quantity.

create or replace view owned_shares as
select user_id, symbol, shares
from holdings
where shares > 0;

grant select on owned_shares to service_role;
