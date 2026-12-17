import { useEffect, useState } from 'react';
import { getStockDetails, type StockDetails as StockDetailsData } from '../api';
import { money, percent, shares } from '../lib/format';
import { PriceChart } from './PriceChart';

interface StockDetailsProps {
  symbol: string;
  onClose: () => void;
  onTrade: (type: 'BUY' | 'SELL', symbol: string) => void;
}

export function StockDetails({ symbol, onClose, onTrade }: StockDetailsProps) {
  const [details, setDetails] = useState<StockDetailsData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setDetails(null);
    setError(null);
    getStockDetails(symbol)
      .then((data) => {
        if (!cancelled) setDetails(data);
      })
      .catch((reason: unknown) => {
        if (!cancelled) setError(reason instanceof Error ? reason.message : 'Could not load the stock.');
      });
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => {
      cancelled = true;
      window.removeEventListener('keydown', onKeyDown);
    };
  }, [symbol, onClose]);

  const positive = (details?.change ?? 0) >= 0;

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center p-4">
      <button
        type="button"
        aria-label="Close stock details"
        onClick={onClose}
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
      />
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="stock-details-title"
        className="relative w-full max-w-md rounded-2xl border border-slate-700 bg-[#0f1524] p-6 shadow-2xl"
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Stock details</p>
            <h2 id="stock-details-title" className="mt-1 text-xl font-semibold">
              {symbol}
            </h2>
            <p className="text-sm text-slate-400">{details?.name ?? ' '}</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-slate-700 px-2 py-1 text-xs text-slate-400 hover:text-slate-200"
          >
            Close
          </button>
        </div>

        {!details && !error && <p className="mt-6 text-sm text-slate-500">Loading…</p>}
        {error && <p className="mt-6 rounded-lg bg-red-500/10 px-3 py-2 text-sm text-red-300">{error}</p>}

        {details && (
          <>
            <dl className="mt-5 grid grid-cols-2 gap-3 text-sm">
              <div className="rounded-lg bg-slate-900/70 px-3 py-2">
                <dt className="text-xs text-slate-500">Current price</dt>
                <dd className="mt-1 text-lg font-semibold">{money(details.price)}</dd>
              </div>
              <div className="rounded-lg bg-slate-900/70 px-3 py-2">
                <dt className="text-xs text-slate-500">Daily change</dt>
                <dd className={`mt-1 text-lg font-semibold ${positive ? 'text-emerald-400' : 'text-red-400'}`}>
                  {percent(details.changePercent)}
                </dd>
                <dd className={`text-xs ${positive ? 'text-emerald-400' : 'text-red-400'}`}>{money(details.change)}</dd>
              </div>
              <div className="rounded-lg bg-slate-900/70 px-3 py-2">
                <dt className="text-xs text-slate-500">Previous close</dt>
                <dd className="mt-1 font-medium">{money(details.previousClose)}</dd>
              </div>
              <div className="rounded-lg bg-slate-900/70 px-3 py-2">
                <dt className="text-xs text-slate-500">Sector</dt>
                <dd className="mt-1 font-medium">{details.sector}</dd>
              </div>
              <div className="col-span-2 rounded-lg bg-slate-900/70 px-3 py-2">
                <dt className="text-xs text-slate-500">My position</dt>
                <dd className="mt-1 font-medium">
                  {details.ownedShares > 0
                    ? `${shares(details.ownedShares)} shares · ${money(details.positionValue)}`
                    : 'You do not own this stock yet.'}
                </dd>
              </div>
            </dl>

            <PriceChart symbol={symbol} />

            <div className="mt-5 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => onTrade('BUY', symbol)}
                disabled={!details.isActive}
                className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-emerald-950 hover:bg-emerald-400 disabled:opacity-50"
              >
                Buy
              </button>
              <button
                type="button"
                onClick={() => onTrade('SELL', symbol)}
                disabled={!details.isActive || details.ownedShares <= 0}
                className="rounded-lg bg-red-500 px-4 py-2 text-sm font-semibold text-red-950 hover:bg-red-400 disabled:opacity-50"
              >
                Sell
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
