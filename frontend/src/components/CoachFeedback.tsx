import type { CoachFeedback as Feedback } from '../api';

interface CoachFeedbackProps {
  feedback: Feedback | 'loading';
  onClose: () => void;
}

export function CoachFeedback({ feedback, onClose }: CoachFeedbackProps) {
  const loading = feedback === 'loading';
  const available = !loading && feedback.available;

  return (
    <section
      aria-live="polite"
      className={`rounded-2xl border px-5 py-4 text-sm ${
        available ? 'border-sky-500/30 bg-sky-500/10' : 'border-slate-700 bg-slate-900/60'
      }`}
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-sky-300">AI coach</p>
          {loading && <p className="mt-1 text-slate-400">Thinking about your trade…</p>}
          {!loading && <p className="mt-1 text-slate-200">{feedback.message}</p>}
          {!loading && !feedback.available && feedback.tip && (
            <p className="mt-2 text-xs text-slate-400">{feedback.tip}</p>
          )}
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded-lg border border-slate-700 px-2 py-1 text-xs text-slate-400 hover:text-slate-200"
        >
          Dismiss
        </button>
      </div>
    </section>
  );
}
