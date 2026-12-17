-- Sprint 2 (AB#101): data model for the overspending check.
-- Run this in the Supabase SQL Editor after 003_owned_shares_view.sql.
-- The database itself refuses a negative cash balance, so even a bug in the
-- backend cannot let a user spend more virtual money than they have.

alter table portfolios drop constraint if exists portfolios_cash_not_negative;
alter table portfolios
  add constraint portfolios_cash_not_negative check (cash >= 0);
