import { useMemo, useState } from 'react';
import { money, percent, shares } from '../lib/format';
import type { Stock } from '../types';

interface MarketOverviewProps {
  stocks: Stock[];
  ownedBySymbol: Record<string, number>;
  onTrade: (type: 'BUY' | 'SELL', symbol: string) => void;
}

export function MarketOverview({ stocks, ownedBySymbol, onTrade }: MarketOverviewProps) {
  const [search, setSearch] = useState('');

  const filteredStocks = useMemo(() => {
    const needle = search.trim().toLowerCase();
    if (!needle) return stocks;
    return stocks.filter(
      (stock) =>
        stock.symbol.toLowerCase().includes(needle) ||
        stock.name.toLowerCase().includes(needle) ||
        stock.sector.toLowerCase().includes(needle),
    );
  }, [search, stocks]);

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
            className="w-full bg-transparent text-sm text-slate-100 outline-none placeholder:text-slate-600"
          />
        </label>
      </div>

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
                    <p className="font-semibold text-slate-100">{stock.symbol}</p>
                    <p className="text-xs text-slate-500">{stock.name}</p>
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

      {filteredStocks.length === 0 && (
        <p className="px-6 py-10 text-center text-sm text-slate-500">
          No stocks match “{search}”.
        </p>
      )}
    </section>
  );
}
