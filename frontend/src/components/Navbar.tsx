interface NavbarProps {
  userName: string;
  dbMode: string;
  refreshing: boolean;
  onRefresh: () => void;
}

export function Navbar({ userName, dbMode, refreshing, onRefresh }: NavbarProps) {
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
          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-300">
            {userName}
          </span>
          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-400">
            DB: {dbMode}
          </span>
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
