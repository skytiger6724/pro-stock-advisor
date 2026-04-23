"""Data models for Pro Stock Advisor."""
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class TaiwanPrice:
    """Daily OHLCV price data."""
    open: float
    close: float
    high: float
    low: float
    volume: int
    time: str  # YYYY-MM-DD


@dataclass
class TechnicalIndicators:
    """Computed technical indicators."""
    rsi_14: float
    k_value: float
    d_value: float
    macd: float
    macd_signal: float
    macd_histogram: float
    sma_20: Optional[float]
    sma_60: Optional[float]
    sma_240: Optional[float]
    current_price: float
    price_change_5d: float
    price_change_20d: float


@dataclass
class AnalystSignal:
    """Signal from a single analyst agent."""
    signal: str  # "bullish" | "bearish" | "neutral"
    confidence: float  # 0-100
    reasoning: str


@dataclass
class InstitutionTrade:
    """Three major investors trading data."""
    ticker: str
    date: str
    foreign_net: float
    trust_net: float
    dealer_net: float
    total_net: float


@dataclass
class StockAnalysis:
    """Complete analysis result for a stock."""
    ticker: str
    name: str
    current_price: float
    change_1d: float
    technical_signal: AnalystSignal
    institution_signal: AnalystSignal
    indicators: TechnicalIndicators
    patterns: list[str]
    tags: list[str]
    ai_summary: str
