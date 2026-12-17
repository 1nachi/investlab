import { useEffect, useRef, useState, type FormEvent } from 'react';
import { postTrade } from '../api';
import { money, shares as formatShares } from '../lib/format';
import type { Portfolio, Stock } from '../types';

interface TradeModalProps {
  type: 'BUY' | 'SELL';
  stock: Stock;
  availableShares: number;
  cash: number;
  onClose: () => void;
  onSuccess: (portfolio: Portfolio) => void;
}

export function TradeModal({
  type,
  stock,
  availableShares,
  cash,
  onClose,
  onSuccess,
}: TradeModalProps) {
  const [quantity, setQuantity] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  // Reliable trade execution (AB#147): one id per order, so a retry is never executed twice.
  const orderIdRef = useRef<string>(
    typeof crypto !== 'undefined' && 'randomUUID' in crypto
      ? crypto.randomUUID()
      : `${Date.now()}-${Math.random().toString(16).slice(2)}`,
  );

  useEffect(() => {
    inputRef.current?.focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onClose]);

  const quantityNumber = Number(quantity);
  const estimatedTotal =
    Number.isFinite(quantityNumber) && quantityNumber > 0
      ? Math.round(quantityNumber * stock.price * 100) / 100
      : 0;

  // Whole shares the cash balance can pay for (AB#100).
  const maxAffordable = stock.price > 0 ? Math.floor(cash / stock.price + 1e-9) : 0;

  let validationError: string | null = null;
  if (quantity.trim() !== '' && (!Number.isFinite(quantityNumber) || quantityNumber <= 0)) {
    validationError = 'Enter a positive number of shares.';
  } else if (type === 'SELL' && availableShares <= 0) {
    validationError = `You do not own any ${stock.symbol} shares.`;
  } else if (type === 'SELL' && quantityNumber > availableShares) {
    validationError = `You own only ${formatShares(availableShares)} ${stock.symbol} shares — you cannot sell more.`;
  } else if (type === 'BUY' && estimatedTotal > cash) {
    validationError = `Not enough cash: this order costs ${money(estimatedTotal)} but your balance is ${money(cash)}.`;
  }

  const disabled =
    submitting || quantity.trim() === '' || quantityNumber <= 0 || validationError !== null;

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (disabled) return;

    setSubmitting(true);
    setError(null);
    try {
      const result = await postTrade({
        type,
        symbol: stock.symbol,
        shares: quantityNumber,
        clientOrderId: orderIdRef.current,
      });
      onSuccess(result.portfolio);
      onClose();
    } catch (reason: unknown) {
      if (reason instanceof Error) {
        setError(reason.message);
      } else {
        setError('Trade failed. Please try again.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <button
        type="button"
        aria-label="Close trade dialog"
        onClick={onClose}
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
      />
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="trade-title"
        className="relative w-full max-w-md rounded-2xl border border-slate-700 bg-[#0f1524] p-6 shadow-2xl"
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-xs uppercase tracking-[0.2em] text-slate-500">
              {type === 'BUY' ? 'Buy order' : 'Sell order'}
            </p>
            <h2 id="trade-title" className="mt-1 text-xl font-semibold">
              {stock.symbol}
            </h2>
            <p className="text-sm text-slate-400">{stock.name}</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-slate-700 px-2 py-1 text-xs text-slate-400 hover:text-slate-200"
          >
            Close
          </button>
        </div>

        <dl className="mt-5 grid grid-cols-2 gap-3 text-sm">
          <div className="rounded-lg bg-slate-900/70 px-3 py-2">
            <dt className="text-xs text-slate-500">Current price</dt>
            <dd className="mt-1 font-medium">{money(stock.price)}</dd>
          </div>
          <div className="rounded-lg bg-slate-900/70 px-3 py-2">
            <dt className="text-xs text-slate-500">
              {type === 'BUY' ? 'Cash available' : 'Shares owned'}
            </dt>
            <dd className="mt-1 font-medium">
              {type === 'BUY' ? money(cash) : formatShares(availableShares)}
            </dd>
          </div>
        </dl>

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div>
            <label htmlFor="trade-quantity" className="text-xs uppercase tracking-wide text-slate-500">
              Shares
            </label>
            <input
              id="trade-quantity"
              ref={inputRef}
              type="number"
              min="0"
              max={type === 'SELL' ? availableShares : undefined}
              step="any"
              inputMode="decimal"
              value={quantity}
              onChange={(event) => setQuantity(event.target.value)}
              placeholder="0"
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950/70 px-3 py-2 text-lg outline-none focus:border-emerald-500/70"
            />
            <div className="mt-2 flex gap-2">
              {[1, 5, 10].map((amount) => (
                <button
                  key={amount}
                  type="button"
                  onClick={() => setQuantity(String(amount))}
                  className="rounded-md border border-slate-700 px-2 py-1 text-xs text-slate-400 hover:text-slate-200"
                >
                  {amount}
                </button>
              ))}
              {type === 'BUY' && maxAffordable > 0 && (
                <button
                  type="button"
                  onClick={() => setQuantity(String(maxAffordable))}
                  className="rounded-md border border-emerald-500/40 px-2 py-1 text-xs text-emerald-300 hover:text-emerald-200"
                >
                  Max ({maxAffordable})
                </button>
              )}
              {type === 'SELL' && availableShares > 0 && (
                <button
                  type="button"
                  onClick={() => setQuantity(String(availableShares))}
                  className="rounded-md border border-red-500/40 px-2 py-1 text-xs text-red-300 hover:text-red-200"
                >
                  Sell all ({formatShares(availableShares)})
                </button>
              )}
            </div>
          </div>

          <div className="flex items-center justify-between rounded-lg bg-slate-900/70 px-3 py-3 text-sm">
            <span className="text-slate-400">Estimated total</span>
            <span className="text-lg font-semibold">{money(estimatedTotal)}</span>
          </div>

          {(validationError || error) && (
            <p className="rounded-lg bg-red-500/10 px-3 py-2 text-sm text-red-300">
              {validationError ?? error}
            </p>
          )}

          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:text-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={disabled}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${
                type === 'BUY'
                  ? 'bg-emerald-500 text-emerald-950 hover:bg-emerald-400'
                  : 'bg-red-500 text-red-950 hover:bg-red-400'
              }`}
            >
              {submitting ? 'Submitting…' : type === 'BUY' ? 'Confirm buy' : 'Confirm sell'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
