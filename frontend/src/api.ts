import type { Health, Portfolio, Stock, Trade, TradeRequest } from './types';

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, init);
  } catch {
    throw new ApiError('Cannot reach the API. Is the backend running?', 0);
  }

  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as {
      detail?: string | { msg?: string }[];
    } | null;
    const detail =
      typeof body?.detail === 'string'
        ? body.detail
        : body?.detail?.map((item) => item.msg ?? 'Invalid request').join('; ');
    throw new ApiError(detail ?? `Request failed with ${response.status}`, response.status);
  }

  return response.json() as Promise<T>;
}

export function getHealth(): Promise<Health> {
  return request<Health>('/api/health');
}

export function getStocks(query?: string): Promise<Stock[]> {
  const text = query?.trim() ?? '';
  const path = text ? `/api/stocks?q=${encodeURIComponent(text)}` : '/api/stocks';
  return request<{ stocks: Stock[] }>(path).then((data) => data.stocks);
}

export interface StockDetails extends Stock {
  ownedShares: number;
  positionValue: number;
}

export function getStockDetails(symbol: string): Promise<StockDetails> {
  return request<StockDetails>(`/api/stocks/${encodeURIComponent(symbol)}`);
}

export interface PriceHistory {
  symbol: string;
  period: string;
  simulated: boolean;
  points: { date: string; close: number }[];
  low: number;
  high: number;
  changePercent: number;
}

export function getStockHistory(symbol: string, period: string): Promise<PriceHistory> {
  return request<PriceHistory>(
    `/api/stocks/${encodeURIComponent(symbol)}/history?period=${encodeURIComponent(period)}`,
  );
}

export function getPortfolio(): Promise<Portfolio> {
  return request<Portfolio>('/api/portfolio');
}

export interface CoachFeedback {
  available: boolean;
  source: 'gemini' | 'fallback';
  message: string;
  tip?: string;
  tradeId: string;
}

export function getCoachFeedback(): Promise<CoachFeedback> {
  return request<CoachFeedback>('/api/coach/feedback');
}

export interface CoachAnswer {
  available: boolean;
  source: 'gemini' | 'fallback';
  answer: string;
  tip?: string;
}

// Concept Q&A chat (AB#470)
export function askCoach(question: string): Promise<CoachAnswer> {
  return request<CoachAnswer>('/api/coach/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  });
}

export function postTrade(trade: TradeRequest): Promise<{ trade: Trade; portfolio: Portfolio }> {
  return request<{ trade: Trade; portfolio: Portfolio }>('/api/trades', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(trade),
  });
}

export interface Balance {
  cash: number;
  startingCash: number;
  investedValue: number;
  cashPercent: number;
}

export function getBalance(): Promise<Balance> {
  return request<Balance>('/api/balance');
}

export function resetBalance(): Promise<{ message: string; portfolio: Portfolio }> {
  return request<{ message: string; portfolio: Portfolio }>('/api/balance/reset', { method: 'POST' });
}
