from pydantic import BaseModel, Field


class TradeRequest(BaseModel):
    """Raw trade input. Domain validation happens in the trades router so that
    invalid trades consistently return HTTP 400 with a readable detail message.
    """

    type: str = Field(min_length=1, max_length=8)
    symbol: str = Field(min_length=1, max_length=10)
    shares: float
