import { useState, type FormEvent } from 'react';
import { askCoach } from '../api';

interface ChatMessage {
  role: 'user' | 'coach';
  text: string;
  tip?: string;
}

const EXAMPLES = ['What is a P/E ratio?', 'What is diversification?', 'What is an ETF?'];

// Concept Q&A chat with the AI coach (AB#470). The chat lives only in this page view.
export function AskCoach() {
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [busy, setBusy] = useState(false);

  async function send(text: string) {
    const q = text.trim();
    if (!q || busy) return;
    setMessages((m) => [...m, { role: 'user', text: q }]);
    setQuestion('');
    setBusy(true);
    try {
      const reply = await askCoach(q);
      setMessages((m) => [...m, { role: 'coach', text: reply.answer, tip: reply.tip }]);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'The AI coach could not answer.';
      setMessages((m) => [...m, { role: 'coach', text: msg }]);
    } finally {
      setBusy(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void send(question);
  }

  return (
    <section
      aria-label="Ask the AI coach"
      className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 text-sm"
    >
      <p className="text-xs font-semibold uppercase tracking-wide text-sky-300">Ask the AI coach</p>
      <p className="mt-1 text-slate-400">
        Ask about an investing concept. Answers are for learning only, not investment advice.
      </p>

      {messages.length > 0 && (
        <ul className="mt-4 max-h-72 space-y-3 overflow-y-auto" aria-live="polite">
          {messages.map((m, i) => (
            <li
              key={i}
              className={
                m.role === 'user'
                  ? 'ml-auto w-fit max-w-[85%] rounded-xl bg-sky-500/15 px-3 py-2 text-sky-100'
                  : 'w-fit max-w-[85%] rounded-xl border border-slate-700 px-3 py-2 text-slate-200'
              }
            >
              {m.text}
              {m.tip && <p className="mt-2 text-xs text-slate-400">{m.tip}</p>}
            </li>
          ))}
          {busy && <li className="text-slate-500">Thinking…</li>}
        </ul>
      )}

      <form onSubmit={onSubmit} className="mt-4 flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          maxLength={300}
          placeholder="e.g. What is a P/E ratio?"
          aria-label="Question for the AI coach"
          className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100 placeholder:text-slate-600 focus:border-sky-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={busy || !question.trim()}
          className="rounded-lg bg-sky-500 px-4 py-2 font-medium text-slate-950 hover:bg-sky-400 disabled:opacity-50"
        >
          Ask
        </button>
      </form>

      {messages.length === 0 && (
        <div className="mt-3 flex flex-wrap gap-2">
          {EXAMPLES.map((e) => (
            <button
              key={e}
              type="button"
              onClick={() => void send(e)}
              className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-400 hover:text-slate-200"
            >
              {e}
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
