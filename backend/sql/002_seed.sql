-- Seed data for Stage 3. Safe to re-run.

insert into stocks (symbol, name, sector, price, previous_close, is_active) values
  ('AAPL', 'Apple Inc.', 'Technology', 225.50, 223.10, true),
  ('MSFT', 'Microsoft Corp.', 'Technology', 420.75, 418.20, true),
  ('NVDA', 'NVIDIA Corp.', 'Technology', 138.20, 135.90, true),
  ('GOOGL', 'Alphabet Inc.', 'Communication Services', 176.30, 177.10, true),
  ('AMZN', 'Amazon.com Inc.', 'Consumer Discretionary', 201.40, 199.85, true),
  ('TSLA', 'Tesla Inc.', 'Automotive / Clean Energy', 248.90, 252.30, true),
  ('SPY', 'SPDR S&P 500 ETF', 'Index ETF', 590.10, 587.40, true),
  ('JNJ', 'Johnson & Johnson', 'Healthcare', 155.60, 154.95, true)
on conflict (symbol) do nothing;

insert into users (id, email, name, role, status) values
  ('00000000-0000-0000-0000-000000000001', 'demo@investlab.local', 'Demo Investor', 'INVESTOR', 'active')
on conflict (id) do nothing;

insert into portfolios (user_id, cash, starting_cash) values
  ('00000000-0000-0000-0000-000000000001', 85200.00, 100000.00)
on conflict (user_id) do nothing;

insert into holdings (user_id, symbol, shares, average_price) values
  ('00000000-0000-0000-0000-000000000001', 'AAPL', 10.0000, 190.0000),
  ('00000000-0000-0000-0000-000000000001', 'MSFT', 5.0000, 380.0000),
  ('00000000-0000-0000-0000-000000000001', 'SPY', 20.0000, 550.0000)
on conflict (user_id, symbol) do nothing;

insert into trades (id, user_id, executed_at, type, symbol, shares, price, total) values
  ('00000000-0000-0000-0000-000000000101', '00000000-0000-0000-0000-000000000001', now() - interval '6 days', 'BUY', 'AAPL', 10.0000, 190.00, 1900.00),
  ('00000000-0000-0000-0000-000000000102', '00000000-0000-0000-0000-000000000001', now() - interval '4 days', 'BUY', 'MSFT', 5.0000, 380.00, 1900.00),
  ('00000000-0000-0000-0000-000000000103', '00000000-0000-0000-0000-000000000001', now() - interval '2 days', 'BUY', 'SPY', 20.0000, 550.00, 11000.00)
on conflict (id) do nothing;
