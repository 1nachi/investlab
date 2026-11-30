import { useEffect, useState } from 'react';
import { getHealth } from './api';
import type { Health } from './types';

const tasks = [
  { branch: 'nachman/initial-screen', owner: 'Nachman', task: 'Initial screen' },
  { branch: 'akiva/get-stocks', owner: 'Akiva', task: 'GET /api/stocks' },
  { branch: 'yehouda/post-trades', owner: 'Yehouda', task: 'POST /api/trades' },
  { branch: 'avinoam/portfolio-schema', owner: 'Avinoam', task: 'GET /api/portfolio + schema' },
];

export default function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch((reason: unknown) => setError(String(reason)));
  }, []);

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100">
      <header className="border-b border-slate-800 bg-[#0f1524]">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-400">
              InvestLab
            </p>
            <h1 className="text-xl font-semibold">Smart Investment Simulator</h1>
          </div>
          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-400">
            Stage 3 infrastructure
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-8 px-6 py-10">
        <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <h2 className="text-lg font-semibold">Infrastructure status</h2>
          <p className="mt-2 text-sm text-slate-400">
            This screen talks to the FastAPI backend, which reports the database mode.
          </p>
          <div className="mt-5 flex flex-wrap items-center gap-3">
            {error && (
              <span className="rounded-lg bg-red-500/10 px-4 py-2 text-sm text-red-300">
                Could not reach API: {error}
              </span>
            )}
            {health && (
              <>
                <span
                  className={`rounded-lg px-4 py-2 text-sm font-medium ${
                    health.status === 'ok'
                      ? 'bg-emerald-500/10 text-emerald-300'
                      : 'bg-amber-500/10 text-amber-300'
                  }`}
                >
                  API {health.status}
                </span>
                <span className="rounded-lg bg-slate-800 px-4 py-2 text-sm">
                  Database: {health.db}
                </span>
                {health.stocks !== undefined && (
                  <span className="rounded-lg bg-slate-800 px-4 py-2 text-sm">
                    {health.stocks} stocks available
                  </span>
                )}
              </>
            )}
            {!health && !error && <span className="text-sm text-slate-500">Checking…</span>}
          </div>
          {health?.note && <p className="mt-4 text-xs text-slate-500">{health.note}</p>}
          {health?.error && (
            <p className="mt-4 text-xs text-red-300">Database error: {health.error}</p>
          )}
        </section>

        <section>
          <h2 className="text-lg font-semibold">Stage 3 tasks</h2>
          <p className="mt-2 text-sm text-slate-400">
            Each member owns one branch. Feature endpoints appear after the pull requests are merged.
          </p>
          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            {tasks.map((item) => (
              <article key={item.branch} className="rounded-xl border border-slate-800 bg-slate-900/40 p-5">
                <p className="text-xs text-slate-500">{item.owner}</p>
                <p className="mt-1 font-medium">{item.task}</p>
                <code className="mt-3 block text-xs text-indigo-300">{item.branch}</code>
              </article>
            ))}
          </div>
        </section>

        <footer className="border-t border-slate-800 pt-6 text-xs text-slate-500">
          Educational simulation only. No real money is used and no investment advice is given.
        </footer>
      </main>
    </div>
  );
}
