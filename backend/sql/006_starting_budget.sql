-- Sprint 3 (AB#91): data model for the starting budget.
-- Run this in the Supabase SQL Editor after 005_trade_realized_pl.sql.
-- Every new investor gets a portfolio with exactly 100,000 virtual dollars,
-- created by the database itself when the user row is inserted.

alter table portfolios alter column cash set default 100000;
alter table portfolios alter column starting_cash set default 100000;

create or replace function create_starting_portfolio() returns trigger
language plpgsql as $$
begin
  insert into portfolios (user_id, cash, starting_cash)
  values (new.id, 100000, 100000)
  on conflict (user_id) do nothing;
  return new;
end;
$$;

drop trigger if exists users_starting_budget on users;
create trigger users_starting_budget
  after insert on users
  for each row execute function create_starting_portfolio();
