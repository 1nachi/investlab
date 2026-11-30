from pydantic import BaseModel, Field


class TradeRequest(BaseModel):
    type: str = Field(pattern="^(BUY|SELL)$")
    symbol: str = Field(min_length=1, max_length=10)
    shares: float = Field(gt=0)
