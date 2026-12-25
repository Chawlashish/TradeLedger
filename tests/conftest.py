import pytest
@pytest.fixture
def valid_trade():
    return {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "lot_size": 0.1,
        "entry_price": 4700,
        "stop_loss": 4650,
        "take_profit": 4750,
        "strategy": "ICT",
        "entry_time": "2026-12-16T14:00:00+05:30",
    }