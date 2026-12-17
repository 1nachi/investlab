export interface Stock {
  symbol: string;
  name: string;
  sector: string;
  price: number;
  previousClose: number;
  change: number;
  changePercent: number;
  isActive: boolean;
}

export interface Holding {
  symbol: string;
  name: string;
  shares: number;
  averagePrice: number;
  currentPrice: number;
  totalValue: number;
  unrealizedPl: number;
  unrealizedPlPercent: number;
}

export interface Trade {
  id: string;
  type: 'BUY' | 'SELL';
  symbol: string;
  shares: number;
  price: number;
  total: number;
  realizedPl?: number | null;
  executedAt: string;
}

export interface AllocationSlice {
  label: string;
  name: string;
  value: number;
  percent: number;
}

export interface Portfolio {
  user: { id: string; name: string; email: string; role: string };
  cash: number;
  startingCash: number;
  holdings: Holding[];
  investedValue: number;
  costBasis: number;
  unrealizedPl: number;
  unrealizedPlPercent: number;
  totalValue: number;
  allocation: AllocationSlice[];
  totalReturn: number;
  totalReturnPercent: number;
  trades: Trade[];
}

export interface Health {
  status: string;
  db: string;
  stocks?: number;
  note?: string;
  error?: string;
}

export interface TradeRequest {
  type: 'BUY' | 'SELL';
  symbol: string;
  shares: number;
  clientOrderId?: string;
}
