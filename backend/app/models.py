from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class StrategyConfig(Base):
    __tablename__ = "strategy_config"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    timeframe: Mapped[str] = mapped_column(String(8), default="5m")
    max_combined_premium: Mapped[float] = mapped_column(Float, default=3.0)
    quantity: Mapped[int] = mapped_column(Integer, default=100)
    max_daily_loss: Mapped[float] = mapped_column(Float, default=25.0)
    max_trades_per_day: Mapped[int] = mapped_column(Integer, default=2)
    max_holding_minutes: Mapped[int] = mapped_column(Integer, default=240)
    entry_condition: Mapped[str] = mapped_column(String(32), default="manual_signal")
    exit_condition: Mapped[str] = mapped_column(String(32), default="target_or_stop")
    stop_loss_percent: Mapped[float] = mapped_column(Float, default=30.0)
    profit_target_percent: Mapped[float] = mapped_column(Float, default=30.0)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)


class TradeRecord(Base):
    __tablename__ = "trade_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    state: Mapped[str] = mapped_column(String(32), default="created")
    call_symbol: Mapped[str] = mapped_column(String(64))
    put_symbol: Mapped[str] = mapped_column(String(64))
    strike: Mapped[float] = mapped_column(Float)
    expiry: Mapped[str] = mapped_column(String(16))
    quantity: Mapped[int] = mapped_column(Integer)
    entry_premium: Mapped[float | None] = mapped_column(Float, nullable=True)
    exit_premium: Mapped[float | None] = mapped_column(Float, nullable=True)
    realised_pnl: Mapped[float | None] = mapped_column(Float, nullable=True)
    order_ids: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
