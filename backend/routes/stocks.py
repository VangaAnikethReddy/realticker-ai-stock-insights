"""
Stock API routes.
"""
from fastapi import APIRouter, HTTPException
from data.stock_data import stocks
from services.history_service import generate_stock_history
from services.ai_service import analyze_stock

router = APIRouter(prefix="/api/stocks", tags=["stocks"])


def _find_stock(ticker: str) -> dict:
    """Find a stock by ticker symbol (case-insensitive)."""
    ticker_upper = ticker.upper()
    for stock in stocks:
        if stock["ticker"] == ticker_upper:
            return stock
    return None


@router.get("/top10")
def get_top_stocks():
    """
    Get the top 10 stocks with basic information.
    Returns ticker, company, price, change, volume, and market_cap.
    """
    return {
        "stocks": [
            {
                "ticker": s["ticker"],
                "company": s["company"],
                "price": s["price"],
                "change": s["change"],
                "volume": s["volume"],
                "market_cap": s["market_cap"],
            }
            for s in stocks
        ],
        "total": len(stocks),
    }


@router.get("/{ticker}/history")
def get_stock_history(ticker: str):
    """
    Get 6 months of simulated daily OHLCV history for a stock.
    """
    stock = _find_stock(ticker)
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock '{ticker.upper()}' not found")

    history = generate_stock_history(
        ticker=stock["ticker"],
        base_price=stock["base_price"],
        volatility=stock["volatility"],
        trend_bias=stock["trend_bias"],
    )

    return {
        "ticker": stock["ticker"],
        "company": stock["company"],
        "history": history,
        "total_days": len(history),
    }


@router.post("/{ticker}/analyze")
def analyze(ticker: str):
    """
    Run AI analysis on a stock's 6-month history.
    Returns trend, risk level, suggested action, and detailed descriptions.
    """
    stock = _find_stock(ticker)
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock '{ticker.upper()}' not found")

    history = generate_stock_history(
        ticker=stock["ticker"],
        base_price=stock["base_price"],
        volatility=stock["volatility"],
        trend_bias=stock["trend_bias"],
    )

    analysis = analyze_stock(
        ticker=stock["ticker"],
        company=stock["company"],
        history=history,
    )

    return analysis
