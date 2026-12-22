import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  getBalance,
  getCoachFeedback,
  getHealth,
  getPortfolio,
  getStocks,
  type Balance,
  type CoachFeedback as Feedback,
} from './api';
import { AskCoach } from './components/AskCoach';
import { CoachFeedback } from './components/CoachFeedback';
import { MarketOverview } from './components/MarketOverview';
import { Navbar } from './components/Navbar';
import { PortfolioSummary } from './components/PortfolioSummary';
import { TradeModal } from './components/TradeModal';
import type { Health, Portfolio, Stock } from './types';

type TradeIntent = { type: 'BUY' | 'SELL'; symbol: string };

export default function App() {
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [balance, setBalance] = useState<Balance | null>(null);
  const [health, setHealth] = useState<Health | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [intent, setIntent] = useState<TradeIntent | null>(null);
  const [feedback, setFeedback] = useState<Feedback | 'loading' | null>(null);

  const load = useCallback(async () => {
    try {
      const [stockData, portfolioData, healthData, balanceData] = await Promise.all([
        getStocks(),
        getPortfolio(),
        getHealth(),
        getBalance(),
      ]);
      setStocks(stockData);
      setPortfolio(portfolioData);
      setBalance(balanceData);
      setHealth(healthData);
      setError(null);
    } catch (reason: unknown) {
      setError(reason instanceof Error ? reason.message : 'Could not load the application.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    if (!notice) return;
    const timer = window.setTimeout(() => setNotice(null), 4000);
    return () => window.clearTimeout(timer);
  }, [notice]);

  const ownedBySymbol = useMemo(() => {
    const owned: Record<string, number> = {};
    for (const holding of portfolio?.holdings ?? []) {
      owned[holding.symbol] = holding.shares;
    }
    return owned;
  }, [portfolio]);

  const intentStock = intent ? stocks.find((stock) => stock.symbol === intent.symbol) : undefined;

  const handleTradeSuccess = (updated: Portfolio) => {
    setPortfolio(updated);
    setBalance((current) => (current ? { ...current, cash: updated.cash } : current));
    void getBalance()
      .then(setBalance)
      .catch(() => undefined);
    setNotice('Trade completed — your portfolio has been updated.');
    // AI coach (AB#191): the trade is already done; feedback or the fallback message follows.
    setFeedback('loading');
    getCoachFeedback()
      .then(setFeedback)
      .catch(() =>
        setFeedback({
          available: false,
          source: 'fallback',
          message: 'AI feedback is unavailable right now. Your trade was completed successfully.',
          tradeId: '',
        }),
      );
  };

  const handleRefresh = () => {
    setRefreshing(true);
    void load();
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100">
      <Navbar
        userName={portfolio?.user.name ?? 'Investor'}
        cash={balance?.cash ?? null}
        dbMode={health?.db ?? '…'}
        refreshing={refreshing}
        onRefresh={handleRefresh}
      />

      <main className="mx-auto max-w-7xl space-y-8 px-6 py-10">
        {notice && (
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-200">
            {notice}
          </div>
        )}

        {feedback && <CoachFeedback feedback={feedback} onClose={() => setFeedback(null)} />}

        {loading && (
          <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-10 text-center">
            <p className="text-sm text-slate-400">Loading market data and portfolio…</p>
          </section>
        )}

        {!loading && error && (
          <section className="rounded-2xl border border-red-500/30 bg-red-500/5 p-8 text-center">
            <h2 className="text-lg font-semibold text-red-200">Could not load InvestLab</h2>
            <p className="mt-2 text-sm text-red-300/80">{error}</p>
            <button
              type="button"
              onClick={handleRefresh}
              className="mt-5 rounded-lg border border-red-400/40 px-4 py-2 text-sm font-medium text-red-200 hover:bg-red-500/10"
            >
              Try again
            </button>
          </section>
        )}

        {!loading && !error && portfolio && (
          <>
            <section className="flex flex-wrap items-end justify-between gap-4">
              <div>
                <p className="text-sm text-slate-400">Welcome back</p>
                <h2 className="text-2xl font-semibold">{portfolio.user.name}</h2>
                <p className="mt-1 max-w-2xl text-sm text-slate-500">
                  Practise buying and selling stocks with virtual money. Every decision is safe to
                  try.
                </p>
              </div>
              <div className="flex flex-wrap gap-2 text-xs">
                <span className="rounded-full border border-slate-700 px-3 py-1 text-slate-400">
                  API: {health?.status ?? 'unknown'}
                </span>
                <span className="rounded-full border border-slate-700 px-3 py-1 text-slate-400">
                  {health?.stocks ?? stocks.length} stocks
                </span>
                {health?.db === 'memory' && (
                  <span className="rounded-full border border-amber-500/40 px-3 py-1 text-amber-300">
                    Demo data
                  </span>
                )}
              </div>
            </section>

            <PortfolioSummary portfolio={portfolio} />

            <MarketOverview
              stocks={stocks}
              ownedBySymbol={ownedBySymbol}
              onTrade={(type, symbol) => setIntent({ type, symbol })}
            />

            <AskCoach />
          </>
        )}

        <footer className="border-t border-slate-800 pt-6 text-xs text-slate-500">
          Educational simulation only. No real money is used and no investment advice is given.
        </footer>
      </main>

      {intent && intentStock && portfolio && (
        <TradeModal
          type={intent.type}
          stock={intentStock}
          availableShares={ownedBySymbol[intent.symbol] ?? 0}
          cash={portfolio.cash}
          onClose={() => setIntent(null)}
          onSuccess={handleTradeSuccess}
        />
      )}
    </div>
  );
}
