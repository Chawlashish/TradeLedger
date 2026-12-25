
from typing import Literal, Self
from pydantic import BaseModel, Field, model_validator, AwareDatetime

class TradeCreate(BaseModel):
    symbol: str = Field(min_length=1, max_length=15)
    direction : Literal["BUY","SELL"]
    lot_size : float = Field(gt=0)
    entry_price : float = Field(gt=0)
    stop_loss : float = Field(gt=0)
    take_profit : float = Field(gt=0)
    strategy : str = Field(min_length=2,max_length=50)
    notes : str | None = None
    commission : float | None = Field(default=None,ge=0)
    entry_time : AwareDatetime 
    exit_time : AwareDatetime | None = None
    exit_price : float | None = Field(default=None,gt=0)
    
    @model_validator(mode="after")
    def check_prices(self) -> Self:

        if self.direction == "BUY":
            if not (self.stop_loss < self.entry_price < self.take_profit):
                raise ValueError("Invalid BUY trade prices")

        if self.direction =="SELL":
            if not (self.stop_loss > self.entry_price >self.take_profit):
                raise ValueError("Invalid SELL trade prices")
        if (self.exit_price is None) != (self.exit_time is None):
            raise ValueError("Invalid Trade Exit")
        if self.exit_time is not None:
            if self.exit_time < self.entry_time:
                raise ValueError("Exit time cannot be before entry time")

        return self

class TradeResponse(TradeCreate):
    id: int

class TradeUpdate(BaseModel):
    exit_price: float | None = Field(default=None, gt=0)
    exit_time: AwareDatetime | None = None
    notes: str | None = None
    commission: float | None = Field(default=None, ge=0)








