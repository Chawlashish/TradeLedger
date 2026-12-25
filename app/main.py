from fastapi import FastAPI, HTTPException, Depends
from app.schemas.trade import TradeCreate , TradeResponse , TradeUpdate
from itertools import count
from pydantic import ValidationError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Trade
from sqlalchemy import select



app = FastAPI(title="TradeLedger")

trades: list[TradeResponse] = []
trade_ids = count(1)

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/trades", status_code = 201)
def create_trade(trade: TradeCreate, db: Session = Depends(get_db)):
    new_trade = Trade(**trade.model_dump())
    db.add(new_trade)
    db.commit()
    db.refresh(new_trade)

    return new_trade

@app.get("/trades")
def get_trades(db: Session = Depends(get_db)):
    return trades

@app.get("/trades/{trade_id}")
def get_trade(trade_id: int):
    for trade in trades:
        if trade.id == trade_id:
            return trade
    
    raise HTTPException(status_code=404,detail="Trade not found")
@app.delete("/trades/{trade_id}",status_code = 204)
def delete_trade(trade_id: int):
    trades.remove(get_trade(trade_id))
@app.patch("/trades/{trade_id}")
def update_trade(trade_id: int, trade_update:TradeUpdate):
    trade= get_trade(trade_id)
    data = trade.model_dump()
    changes = trade_update.model_dump(exclude_unset= True)

    data.update(changes)
    try :
        updated_trade = TradeResponse(**data)
    except ValidationError as error:
        raise HTTPException(
            status_code = 422,
            detail = str(error)
        )
    index = trades.index(trade)
    trades[index] = updated_trade
    return updated_trade

    