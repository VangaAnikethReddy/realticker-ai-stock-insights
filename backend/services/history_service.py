"""
Historical stock price generation service.
Simulates 6 months of realistic daily OHLCV data using
geometric Brownian motion with configurable volatility and trend bias.
"""
import math
import random
from datetime import datetime, timedelta
from typing import List, Dict

# Use a fixed seed for consistent data across requests
random.seed(42)

# Cache generated history to ensure consistency
_history_cache: Dict[str, List[dict]] = {}


def generate_stock_history(
    ticker: str,
    base_price: float,
    volatility: float = 0.02,
    trend_bias: float = 0.0005,
    months: int = 6,
) -> List[dict]:
    """
    Generate simulated daily stock price history for the given number of months.

    Uses geometric Brownian motion:
        price(t+1) = price(t) * exp((bias - 0.5*vol^2)*dt + vol*sqrt(dt)*Z)

    Args:
        ticker: Stock ticker symbol (used as cache key).
        base_price: Starting price for the simulation.
        volatility: Daily volatility factor (e.g. 0.02 = 2%).
        trend_bias: Daily drift / trend bias.
        months: Number of months of history to generate.

    Returns:
        List of dicts with keys: date, open, high, low, close, volume.
    """
    if ticker in _history_cache:
        return _history_cache[ticker]

    # Reset seed per ticker for reproducibility
    rng = random.Random(hash(ticker) % (2**32))

    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)

    history = []
    current_price = base_price
    current_date = start_date

    while current_date <= end_date:
        # Skip weekends
        if current_date.weekday() >= 5:
            current_date += timedelta(days=1)
            continue

        # Geometric Brownian motion step
        dt = 1.0 / 252  # trading days in a year
        z = rng.gauss(0, 1)
        daily_return = math.exp(
            (trend_bias - 0.5 * volatility**2) * dt
            + volatility * math.sqrt(dt) * z
        )
        open_price = round(current_price, 2)
        close_price = round(current_price * daily_return, 2)

        # Generate intraday high/low
        intraday_range = abs(close_price - open_price) + round(
            rng.uniform(0.5, 2.5), 2
        )
        high_price = round(max(open_price, close_price) + intraday_range * 0.5, 2)
        low_price = round(min(open_price, close_price) - intraday_range * 0.5, 2)
        low_price = max(low_price, 0.01)  # prevent negative prices

        # Volume with some randomness (in thousands)
        base_volume = rng.randint(15_000_000, 80_000_000)
        volume_noise = rng.uniform(0.7, 1.3)
        volume = int(base_volume * volume_noise)

        history.append(
            {
                "date": current_date.strftime("%Y-%m-%d"),
                "open": open_price,
                "high": high_price,
                "low": low_price,
                "close": close_price,
                "volume": volume,
            }
        )

        current_price = close_price
        current_date += timedelta(days=1)

    _history_cache[ticker] = history
    return history
