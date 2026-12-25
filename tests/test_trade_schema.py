import pytest
from pydantic import ValidationError

from app.schemas.trade import TradeCreate

def test_valid_trade(valid_trade):
    trade = TradeCreate(**valid_trade)
    assert trade.symbol == "XAUUSD"


def test_invalid_buy_prices(valid_trade):
    valid_trade["entry_price"] = 4800
    valid_trade["stop_loss"] = 4850
    valid_trade["take_profit"] = 4750

    with pytest.raises(ValidationError, match="Invalid BUY trade prices"):
        TradeCreate(**valid_trade)


def test_invalid_sell_prices(valid_trade):
    valid_trade["direction"] = "SELL"
    valid_trade["entry_price"] = 4700
    valid_trade["stop_loss"] = 4650
    valid_trade["take_profit"] = 4750

    with pytest.raises(ValidationError, match="Invalid SELL trade prices"):
        TradeCreate(**valid_trade)


def test_missing_exit_price(valid_trade):
    valid_trade["exit_time"] = "2026-12-16T17:00:00+05:30"
    with pytest.raises(ValidationError, match="Invalid Trade Exit"):
        TradeCreate(**valid_trade)


def test_missing_exit_time(valid_trade):
    valid_trade["exit_price"] = 4800

    with pytest.raises(ValidationError, match="Invalid Trade Exit"):
        TradeCreate(**valid_trade)


@pytest.mark.parametrize("lot_size", [-1, -10, 0, -0.5])
def test_invalid_lot_size(valid_trade, lot_size):
    valid_trade["lot_size"] = lot_size

    with pytest.raises(ValidationError):
        TradeCreate(**valid_trade)


@pytest.mark.parametrize("direction", ["HOLD", "buy", "sell", "LONG", "SHORT"])
def test_invalid_direction(valid_trade, direction):
    valid_trade["direction"] = direction

    with pytest.raises(ValidationError):
        TradeCreate(**valid_trade)


def test_exit_before_entry(valid_trade):
    valid_trade["exit_time"] = "2026-12-16T12:00:00+05:30"
    valid_trade["exit_price"] = 4800

    with pytest.raises(ValidationError, match="Exit time cannot be before entry time"):
        TradeCreate(**valid_trade)


def test_missing_timezone(valid_trade):
    valid_trade["entry_time"] = "2026-12-16T14:00:00"

    with pytest.raises(ValidationError, match="Input should have timezone info"):
        TradeCreate(**valid_trade)


def test_valid_sell(valid_trade):
    valid_trade["direction"] = "SELL"
    valid_trade["stop_loss"] = 4750
    valid_trade["take_profit"] = 4650

    trade = TradeCreate(**valid_trade)
    assert trade.direction == "SELL"


def test_valid_closed_trade(valid_trade):
    valid_trade["exit_price"] = 4730
    valid_trade["exit_time"] = "2026-12-16T15:00:00+05:30"

    trade = TradeCreate(**valid_trade)
    assert trade.exit_price == 4730
    assert trade.exit_time > trade.entry_time


def test_zero_entry_price(valid_trade):
    valid_trade["entry_price"] = 0

    with pytest.raises(ValidationError, match="entry_price"):
        TradeCreate(**valid_trade)


def test_negative_commission(valid_trade):
    valid_trade["commission"] = -1

    with pytest.raises(ValidationError, match="commission"):
        TradeCreate(**valid_trade)


def test_equal_timestamps(valid_trade):
    valid_trade["exit_price"] = 4701
    valid_trade["exit_time"] = valid_trade["entry_time"]

    trade = TradeCreate(**valid_trade)
    assert trade.exit_time == trade.entry_time
