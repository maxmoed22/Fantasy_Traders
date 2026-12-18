from datetime import datetime, timedelta

import pytest
from pydantic import ValidationError

from app.stock_market import StockQuote

def test_valid_stock_quote():
    quote = StockQuote(
        symbol="AAPL",
        price=150.25,
        observed_at=datetime.fromisoformat("2025-01-15T12:00:00-05:00")
    )
    assert quote.symbol == "AAPL"
    assert quote.price == 150.25
    assert quote.observed_at.isoformat() == "2025-01-15T17:00:00+00:00"

def test_stock_quote_rejects_non_positive_price():
    with pytest.raises(ValidationError):
        StockQuote(
            symbol="AAPL",
            price=0,
            observed_at=datetime.fromisoformat("2025-01-15T12:00:00-05:00")
        )
    with pytest.raises(ValidationError):
        StockQuote(
            symbol="AAPL",
            price=-10,
            observed_at=datetime.fromisoformat("2025-01-15T12:00:00-05:00")
        )
def test_stock_quote_rejects_timezone_free_timestamp():
    with pytest.raises(ValidationError):
        StockQuote(
            symbol="AAPL",
            price=150.25,
            observed_at=datetime(2025,1,15,12,0)
        )