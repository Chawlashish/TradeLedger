from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Trade(Base):
    __tablename__ = "trades"
    __table_args__ = (
        CheckConstraint("length(symbol) BETWEEN 1 AND 15", name="check_symbol_length"),
        CheckConstraint(
            "length(strategy) BETWEEN 2 AND 50", name="check_strategy_length"
        ),
        CheckConstraint(
            "(direction = 'BUY' AND stop_loss < entry_price AND entry_price < take_profit) OR "
            "(direction = 'SELL' AND stop_loss > entry_price AND entry_price > take_profit)",
            name="check_trade_prices",
        ),
        CheckConstraint("lot_size > 0", name="check_lot_size"),
        CheckConstraint("entry_price > 0", name="check_entry_price"),
        CheckConstraint("stop_loss > 0", name="check_stop_loss"),
        CheckConstraint("take_profit > 0", name="check_take_profit"),
        CheckConstraint("direction IN ('BUY','SELL')", name="check_direction"),
        CheckConstraint("commission >= 0", name="check_commission"),
        CheckConstraint("exit_price > 0", name="check_exit_price"),
        CheckConstraint(
            "(exit_price IS NULL AND exit_time IS NULL) OR "
            "(exit_price IS NOT NULL AND exit_time IS NOT NULL)",
            name="check_trade_exit",
        ),
        CheckConstraint("exit_time >= entry_time", name="check_exit_time"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(15))
    direction: Mapped[str] = mapped_column(String(4))
    lot_size: Mapped[Decimal] = mapped_column(Numeric(10, 4))
    entry_price: Mapped[Decimal] = mapped_column(Numeric(12, 5))
    stop_loss: Mapped[Decimal] = mapped_column(Numeric(12, 5))
    take_profit: Mapped[Decimal] = mapped_column(Numeric(12, 5))
    strategy: Mapped[str] = mapped_column(String(50))
    notes: Mapped[str | None] = mapped_column(Text)
    commission: Mapped[Decimal | None] = mapped_column(Numeric(12, 5))
    entry_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    exit_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    exit_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 5))
