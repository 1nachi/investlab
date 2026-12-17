import { dateTime, money, percent, shares, signedMoney } from '../lib/format';
import type { Portfolio } from '../types';
import { AllocationChart } from './AllocationChart';

interface PortfolioSummaryProps {
  portfolio: Portfolio;
}

export function PortfolioSummary({ portfolio }: PortfolioSummaryProps) {
  const positiveReturn = portfolio.totalReturn >= 0;
  const positiveUnrealized = portfolio.unrealizedPl >= 0;
  const recentTrades = [...portfolio.trades]
    .sort((a, b) => new Date(b.executedAt).getTime() - new Date(a.executedAt).getTime())
    .slice(0, 8);

  const stats = [
    { label: 'Portfolio value', value: money(portfolio.totalValue), hint: 'Cash + holdings' },
    { label: 'Cash available', value: money(portfolio.cash), hint: 'Ready to invest' },
    {
      label: 'Total return',
      value: signedMoney(portfolio.totalReturn),
      hint: `${percent(portfolio.totalReturnPercent)} since start`,
      tone: positiveReturn ? 'positive' : 'negative',
    },
    {
      label: 'Unrealised P/L',
      value: signedMoney(portfolio.unrealizedPl),
      hint: `${percent(portfolio.unrealizedPlPercent)} on ${money(portfolio.costBasis)} invested`,
      tone: positiveUnrealized ? 'positive' : 'negative',
    },
    {
      label: 'Holdings',
      value: String(portfolio.holdings.length),
      hint: `Started with ${money(portfolio.startingCash)}`,
    },
  ];

  return (
    <section className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {stats.map((stat) => (
          <article
            key={stat.label}
            className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5"
          >
            <p className="text-xs uppercase tracking-wide text-slate-500">{stat.label}</p>
            <p
              className={`mt-2 text-2xl font-semibold ${
                stat.tone === 'positive'
                  ? 'text-emerald-400'
                  : stat.tone === 'negative'
                    ? 'text-red-400'
                    : 'text-slate-100'
              }`}
            >
              {stat.value}
            </p>
            <p className="mt-1 text-xs text-slate-500">{stat.hint}</p>
          </article>
        ))}
      </div>

      {portfolio.allocation?.length > 0 && <AllocationChart allocation={portfolio.allocation} />}

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60">
        <div className="border-b border-slate-800 px-6 py-5">
          <h2 className="text-lg font-semibold">My holdings</h2>
          <p className="mt-1 text-sm text-slate-400">
            Current value is calculated from the latest simulated prices.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="text-xs uppercase tracking-wide text-slate-500">
              <tr className="border-b border-slate-800">
                <th className="px-6 py-3 font-medium">Symbol</th>
                <th className="px-4 py-3 text-right font-medium">Shares</th>
                <th className="px-4 py-3 text-right font-medium">Avg. price</th>
                <th className="px-4 py-3 text-right font-medium">Current</th>
                <th className="px-4 py-3 text-right font-medium">Value</th>
                <th className="px-6 py-3 text-right font-medium">Unrealised P/L</th>
              </tr>
            </thead>
            <tbody>
              {portfolio.holdings.map((holding) => {
                const positive = holding.unrealizedPl >= 0;
                return (
                  <tr
                    key={holding.symbol}
                    className="border-b border-slate-800/70 last:border-0"
                  >
                    <td className="px-6 py-4">
                      <p className="font-semibold">{holding.symbol}</p>
                      <p className="text-xs text-slate-500">{holding.name}</p>
                    </td>
                    <td className="px-4 py-4 text-right">{shares(holding.shares)}</td>
                    <td className="px-4 py-4 text-right text-slate-300">
                      {money(holding.averagePrice)}
                    </td>
                    <td className="px-4 py-4 text-right text-slate-300">
                      {money(holding.currentPrice)}
                    </td>
                    <td className="px-4 py-4 text-right font-medium">
                      {money(holding.totalValue)}
                    </td>
                    <td
                      className={`px-6 py-4 text-right font-medium ${
                        positive ? 'text-emerald-400' : 'text-red-400'
                      }`}
                    >
                      <p>{signedMoney(holding.unrealizedPl)}</p>
                      <p className="text-xs">{percent(holding.unrealizedPlPercent)}</p>
                    </td>
                  </tr>
                );
              })}
            </tbody>
            {portfolio.holdings.length > 0 && (
              <tfoot>
                <tr className="border-t border-slate-700 text-sm font-semibold">
                  <td className="px-6 py-4" colSpan={4}>
                    Total holdings
                  </td>
                  <td className="px-4 py-4 text-right">{money(portfolio.investedValue)}</td>
                  <td
                    className={`px-6 py-4 text-right ${
                      positiveUnrealized ? 'text-emerald-400' : 'text-red-400'
                    }`}
                  >
                    <p>{signedMoney(portfolio.unrealizedPl)}</p>
                    <p className="text-xs">{percent(portfolio.unrealizedPlPercent)}</p>
                  </td>
                </tr>
              </tfoot>
            )}
          </table>
        </div>

        {portfolio.holdings.length === 0 && (
          <p className="px-6 py-10 text-center text-sm text-slate-500">
            No holdings yet. Buy your first stock from the market overview.
          </p>
        )}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60">
        <div className="border-b border-slate-800 px-6 py-5">
          <h2 className="text-lg font-semibold">Recent trades</h2>
          <p className="mt-1 text-sm text-slate-400">The latest virtual transactions.</p>
        </div>
        <ul className="divide-y divide-slate-800/70">
          {recentTrades.map((trade) => (
            <li
              key={trade.id}
              className="flex flex-wrap items-center justify-between gap-3 px-6 py-4 text-sm"
            >
              <div className="flex items-center gap-3">
                <span
                  className={`rounded-md px-2 py-1 text-xs font-semibold ${
                    trade.type === 'BUY'
                      ? 'bg-emerald-500/15 text-emerald-300'
                      : 'bg-red-500/10 text-red-300'
                  }`}
                >
                  {trade.type}
                </span>
                <span className="font-medium">{trade.symbol}</span>
                <span className="text-slate-500">{shares(trade.shares)} shares</span>
              </div>
              <div className="flex items-center gap-4 text-xs text-slate-500">
                {trade.type === 'SELL' && typeof trade.realizedPl === 'number' && (
                  <span
                    className={`font-semibold ${
                      trade.realizedPl >= 0 ? 'text-emerald-400' : 'text-red-400'
                    }`}
                    title="Realised profit/loss of this sale"
                  >
                    P/L {signedMoney(trade.realizedPl)}
                  </span>
                )}
                <span>{money(trade.total)}</span>
                <span>{dateTime(trade.executedAt)}</span>
              </div>
            </li>
          ))}
        </ul>
        {portfolio.trades.length === 0 && (
          <p className="px-6 py-10 text-center text-sm text-slate-500">No trades yet.</p>
        )}
      </div>
    </section>
  );
}
