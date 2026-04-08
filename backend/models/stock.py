"""
Pydantic models for stock data validation and serialization.
"""
from pydantic import BaseModel
from typing import List, Optional


class StockBase(BaseModel):
    """Base stock information model."""
    ticker: str
    company: str
    price: float
    change: str
    volume: str
    market_cap: str


class HistoryPoint(BaseModel):
    """Single historical price data point."""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class StockWithHistory(StockBase):
    """Stock model including historical price data."""
    history: List[HistoryPoint]


class AIAnalysis(BaseModel):
    """AI analysis result model."""
    ticker: str
    company: str
    trend: str
    trend_description: str
    risk_level: str
    risk_description: str
    suggested_action: str
    action_description: str
    volatility: str
    six_month_return: str
    average_volume: str
    support_level: float
    resistance_level: float
    summary: str
    disclaimer: str = "This is AI-generated analysis and not financial advice."


class StockListResponse(BaseModel):
    """Response model for the top 10 stocks endpoint."""
    stocks: List[StockBase]
    total: int


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
