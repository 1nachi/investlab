import { useState } from 'react';
import { resetBalance } from '../api';
import { money } from '../lib/format';

interface NavbarProps {
  userName: string;
  cash: number | null;
  dbMode: string;
  refreshing: boolean;
  onRefresh: () => void;
}

export function Navbar({ userName, cash, dbMode, refreshing, onRefresh }: NavbarProps) {
  return (
    <header className="border-b border-slate-800 bg-[#0f1524]">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 text-lg font-bold text-emerald-300">
            IL
          </div>
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-400">
              InvestLab
            </p>
            <h1 className="text-xl font-semibold">Smart Investment Simulator</h1>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span
            data-testid="cash-balance"
            title="Virtual cash available for trading"
            className="rounded-full border border-emerald-500/40 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300"
          >
            Cash: {cash === null ? '…' : money(cash)}
          </span>
          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-300">
            {userName}
          </span>
          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-400">
            DB: {dbMode}
          </span>
          <StartOverButton />
          <button
            type="button"
            onClick={onRefresh}
            disabled={refreshing}
            className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-emerald-500/60 hover:text-emerald-300 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {refreshing ? 'Refreshing…' : 'Refresh'}
          </button>
        </div>
      </div>
    </header>
  );
}

// Starting budget (AB#90): start the simulation over with $100,000 virtual dollars.
function StartOverButton() {
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const startOver = async () => {
    setBusy(true);
    setError(null);
    try {
      await resetBalance();
      window.location.reload();
    } catch (reason: unknown) {
      setError(reason instanceof Error ? reason.message : 'Could not start over.');
      setBusy(false);
      setConfirming(false);
    }
  };

  if (confirming) {
    return (
      <span className="flex items-center gap-2 rounded-lg border border-amber-500/40 px-2 py-1 text-xs text-amber-200">
        Start over with $100,000? Holdings and trades will be cleared.
        <button type="button" onClick={startOver} disabled={busy} className="font-semibold underline">
          {busy ? 'Resetting…' : 'Yes'}
        </button>
        <button type="button" onClick={() => setConfirming(false)} className="underline">
          No
        </button>
      </span>
    );
  }
  return (
    <>
      {error && <span className="text-xs text-red-300">{error}</span>}
      <button
        type="button"
        onClick={() => setConfirming(true)}
        className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-amber-500/60 hover:text-amber-300"
      >
        Start over
      </button>
    </>
  );
}
