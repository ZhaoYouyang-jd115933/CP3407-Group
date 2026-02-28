from datetime import datetime
from sqlalchemy import (
    String, Integer, Float, DateTime, Text, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column
from db import Base

class PriceBar(Base):
    __tablename__ = "price_bars"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    ticker: Mapped[str] = mapped_column(String(16), index=True)
    period: Mapped[str] = mapped_column(String(16))
    interval: Mapped[str] = mapped_column(String(16))

    # Store date as string to match your current API output
    date: Mapped[str] = mapped_column(String(40), index=True)

    open: Mapped[float | None] = mapped_column(Float, nullable=True)
    high: Mapped[float | None] = mapped_column(Float, nullable=True)
    low: Mapped[float | None] = mapped_column(Float, nullable=True)
    close: Mapped[float | None] = mapped_column(Float, nullable=True)
    volume: Mapped[float | None] = mapped_column(Float, nullable=True)

    __table_args__ = (
        UniqueConstraint("ticker", "period", "interval", "date", name="uq_bar"),
    )

class CacheMeta(Base):
    __tablename__ = "cache_meta"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    ticker: Mapped[str] = mapped_column(String(16), index=True)
    period: Mapped[str] = mapped_column(String(16))
    interval: Mapped[str] = mapped_column(String(16))

    last_fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    last_bar_date: Mapped[str | None] = mapped_column(String(40), nullable=True)

    __table_args__ = (
        UniqueConstraint("ticker", "period", "interval", name="uq_cache_meta"),
    )

class PredictionRun(Base):
    __tablename__ = "prediction_runs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    ticker: Mapped[str] = mapped_column(String(16), index=True)
    period: Mapped[str] = mapped_column(String(16))
    interval: Mapped[str] = mapped_column(String(16))

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    model_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(32), nullable=True)

    direction: Mapped[str | None] = mapped_column(String(8), nullable=True)
    up_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Store the full response JSON for auditability and future comparison
    payload_json: Mapped[str] = mapped_column(Text)

class IndicatorRow(Base):
    __tablename__ = "indicators"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    ticker: Mapped[str] = mapped_column(String(16), index=True)
    period: Mapped[str] = mapped_column(String(16))
    interval: Mapped[str] = mapped_column(String(16))
    date: Mapped[str] = mapped_column(String(40), index=True)

    sma_5: Mapped[float | None] = mapped_column(Float, nullable=True)
    sma_20: Mapped[float | None] = mapped_column(Float, nullable=True)
    rsi_14: Mapped[float | None] = mapped_column(Float, nullable=True)
    macd: Mapped[float | None] = mapped_column(Float, nullable=True)
    macd_signal: Mapped[float | None] = mapped_column(Float, nullable=True)
    drawdown: Mapped[float | None] = mapped_column(Float, nullable=True)

    __table_args__ = (
        UniqueConstraint("ticker", "period", "interval", "date", name="uq_ind"),
    )