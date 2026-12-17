import { useEffect, useState } from 'react';
import { getStocks } from '../api';
import { money, percent, shares } from '../lib/format';
import { StockDetails } from './StockDetails';
import type { Stock } from '../types';

interface MarketOverviewProps {
  stocks: Stock[];
  ownedBySymbol: Record<string, number>;
  onTrade: (type: 'BUY' | 'SELL', symbol: string) => void;
}

export function MarketOverview({ stocks, ownedBySymbol, onTrade }: MarketOverviewProps) {
  const [search, setSearch] = useState('');

  const [detailsSymbol, setDetailsSymbol] = useState<string | null>(null);
  const [results, setResults] = useState<Stock[] | null>(null);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState<string | null>(null);

  // Search on the server (GET /api/stocks?q=...), 300 ms after the user stops typing.
  useEffect(() => {
    const text = search.trim();
    if (!text) {
      setResults(null);
      setSearchError(null);
      setSearching(false);
      return;
    }

    let cancelled = false;
    setSearching(true);
    const timer = window.setTimeout(() => {
      getStocks(text)
        .then((found) => {
          if (cancelled) return;
          setResults(found);
          setSearchError(null);
        })
        .catch((reason: unknown) => {
          if (cancelled) return;
          setResults([]);
          setSearchError(reason instanceof Error ? reason.message : 'Search failed.');
        })
        .finally(() => {
          if (!cancelled) setSearching(false);
        });
    }, 300);

    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [search]);

  // Keep prices and owned shares current after a trade by reading them from the latest list.
  const filteredStocks = results
    ? results.map((found) => stocks.find((stock) => stock.symbol === found.symbol) ?? found)
    : stocks;

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/60">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 px-6 py-5">
        <div>
          <h2 className="text-lg font-semibold">Market overview</h2>
          <p className="mt-1 text-sm text-slate-400">Virtual prices for practice trading.</p>
        </div>
        <label className="flex w-full max-w-xs items-center gap-2 rounded-lg border border-slate-700 bg-slate-950/60 px-3 py-2">
          <span className="text-xs text-slate-500">Search</span>
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="AAPL, Apple, Technology…"
            maxLength={50}
            aria-label="Search stocks"
            className="w-full bg-transparent text-sm text-slate-100 outline-none placeholder:text-slate-600"
          />
        </label>
      </div>

      {(searching || searchError) && (
        <p
          className={`px-6 pt-4 text-xs ${searchError ? 'text-red-300' : 'text-slate-500'}`}
          role="status"
        >
          {searchError ?? 'Searching…'}
        </p>
      )}

      <div className="overflow-x-auto">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="text-xs uppercase tracking-wide text-slate-500">
            <tr className="border-b border-slate-800">
              <th className="px-6 py-3 font-medium">Stock</th>
              <th className="px-4 py-3 font-medium">Sector</th>
              <th className="px-4 py-3 text-right font-medium">Price</th>
              <th className="px-4 py-3 text-right font-medium">Change</th>
              <th className="px-4 py-3 text-right font-medium">Owned</th>
              <th className="px-6 py-3 text-right font-medium">Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredStocks.map((stock) => {
              const positive = stock.change >= 0;
              const owned = ownedBySymbol[stock.symbol] ?? 0;
              return (
                <tr key={stock.symbol} className="border-b border-slate-800/70 last:border-0">
                  <td className="px-6 py-4">
                    <button
                      type="button"
                      onClick={() => setDetailsSymbol(stock.symbol)}
                      className="text-left hover:text-emerald-300"
                      title="Show stock details"
                    >
                      <p className="font-semibold text-slate-100 underline-offset-2 hover:underline">
                        {stock.symbol}
                      </p>
                      <p className="text-xs text-slate-500">{stock.name}</p>
                    </button>
                  </td>
                  <td className="px-4 py-4 text-xs text-slate-400">{stock.sector}</td>
                  <td className="px-4 py-4 text-right font-medium">{money(stock.price)}</td>
                  <td
                    className={`px-4 py-4 text-right font-medium ${
                      positive ? 'text-emerald-400' : 'text-red-400'
                    }`}
                  >
                    <p>{money(stock.change)}</p>
                    <p className="text-xs">{percent(stock.changePercent)}</p>
                  </td>
                  <td className="px-4 py-4 text-right text-slate-300">
                    {owned > 0 ? shares(owned) : '—'}
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => onTrade('BUY', stock.symbol)}
                        disabled={!stock.isActive}
                        className="rounded-lg bg-emerald-500/15 px-3 py-1.5 text-xs font-semibold text-emerald-300 transition hover:bg-emerald-500/25 disabled:cursor-not-allowed disabled:opacity-40"
                      >
                        Buy
                      </button>
                      <button
                        type="button"
                        onClick={() => onTrade('SELL', stock.symbol)}
                        disabled={!stock.isActive || owned <= 0}
                        className="rounded-lg bg-red-500/10 px-3 py-1.5 text-xs font-semibold text-red-300 transition hover:bg-red-500/20 disabled:cursor-not-allowed disabled:opacity-40"
                      >
                        Sell
                      </button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {filteredStocks.length === 0 && !searching && !searchError && (
        <p className="px-6 py-10 text-center text-sm text-slate-500">
          No stocks match “{search}”.
        </p>
      )}
      {detailsSymbol && (
        <StockDetails
          symbol={detailsSymbol}
          onClose={() => setDetailsSymbol(null)}
          onTrade={(type, symbol) => {
            setDetailsSymbol(null);
            onTrade(type, symbol);
          }}
        />
      )}
    </section>
  );
}
