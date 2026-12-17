import { useEffect, useState } from 'react';
import { getStockHistory, type PriceHistory } from '../api';
import { money, percent } from '../lib/format';

const PERIODS = [
  { value: '1w', label: '1 week' },
  { value: '1m', label: '1 month' },
  { value: '1y', label: '1 year' },
] as const;

type Period = (typeof PERIODS)[number]['value'];

const WIDTH = 360;
const HEIGHT = 120;

export function PriceChart({ symbol }: { symbol: string }) {
  const [period, setPeriod] = useState<Period>('1m');
  const [history, setHistory] = useState<PriceHistory | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setError(null);
    getStockHistory(symbol, period)
      .then((data) => {
        if (!cancelled) setHistory(data);
      })
      .catch((reason: unknown) => {
        if (!cancelled) setError(reason instanceof Error ? reason.message : 'Could not load the chart.');
      });
    return () => {
      cancelled = true;
    };
  }, [symbol, period]);

  let path = '';
  if (history && history.points.length > 1) {
    const range = history.high - history.low || 1;
    path = history.points
      .map((point, index) => {
        const x = (index / (history.points.length - 1)) * WIDTH;
        const y = HEIGHT - ((point.close - history.low) / range) * HEIGHT;
        return `${index === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(' ');
  }
  const up = (history?.changePercent ?? 0) >= 0;

  return (
    <div className="mt-5 rounded-lg bg-slate-900/70 p-3">
      <div className="flex items-center justify-between gap-2">
        <div className="flex gap-1" role="group" aria-label="Chart period">
          {PERIODS.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => setPeriod(item.value)}
              aria-pressed={period === item.value}
              className={`rounded-md px-2 py-1 text-xs ${
                period === item.value
                  ? 'bg-emerald-500/20 text-emerald-300'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
        {history && (
          <span className={`text-xs font-semibold ${up ? 'text-emerald-400' : 'text-red-400'}`}>
            {percent(history.changePercent)}
          </span>
        )}
      </div>

      {error && <p className="mt-3 text-xs text-red-300">{error}</p>}
      {!error && !history && <p className="mt-3 text-xs text-slate-500">Loading chart…</p>}
      {history && (
        <>
          <svg
            viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
            className="mt-3 h-28 w-full"
            role="img"
            aria-label={`${symbol} price chart for ${period}`}
            preserveAspectRatio="none"
          >
            <path d={path} fill="none" stroke={up ? '#34d399' : '#f87171'} strokeWidth="2" />
          </svg>
          <div className="mt-1 flex justify-between text-[11px] text-slate-500">
            <span>Low {money(history.low)}</span>
            <span>Simulated prices</span>
            <span>High {money(history.high)}</span>
          </div>
        </>
      )}
    </div>
  );
}
