import { money } from '../lib/format';
import type { AllocationSlice } from '../types';

// Fixed palette: holdings get these colours in order, cash is always grey.
const COLORS = ['#34d399', '#60a5fa', '#f472b6', '#fbbf24', '#a78bfa', '#f87171', '#2dd4bf', '#fb923c'];
const CASH_COLOR = '#64748b';

interface AllocationChartProps {
  allocation: AllocationSlice[];
}

export function AllocationChart({ allocation }: AllocationChartProps) {
  const colored = allocation.map((slice, index) => ({
    ...slice,
    color: slice.label === 'CASH' ? CASH_COLOR : COLORS[index % COLORS.length],
  }));

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60">
      <div className="border-b border-slate-800 px-6 py-5">
        <h2 className="text-lg font-semibold">Portfolio allocation</h2>
        <p className="mt-1 text-sm text-slate-400">
          Each holding and the cash as a percentage of the total value.
        </p>
      </div>

      <div className="space-y-5 px-6 py-5">
        <div
          className="flex h-5 w-full overflow-hidden rounded-full bg-slate-800"
          role="img"
          aria-label={colored.map((s) => `${s.label} ${s.percent.toFixed(1)}%`).join(', ')}
        >
          {colored.map((slice) => (
            <div
              key={slice.label}
              title={`${slice.label}: ${slice.percent.toFixed(2)}%`}
              style={{ width: `${slice.percent}%`, backgroundColor: slice.color }}
            />
          ))}
        </div>

        <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {colored.map((slice) => (
            <li key={slice.label} className="flex items-center justify-between gap-3 text-sm">
              <span className="flex items-center gap-2">
                <span className="h-3 w-3 rounded-sm" style={{ backgroundColor: slice.color }} />
                <span className="font-medium">{slice.label}</span>
                <span className="text-xs text-slate-500">{slice.name}</span>
              </span>
              <span className="text-right">
                <span className="font-semibold">{slice.percent.toFixed(1)}%</span>
                <span className="ml-2 text-xs text-slate-500">{money(slice.value)}</span>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
