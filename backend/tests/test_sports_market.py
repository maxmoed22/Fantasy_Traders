from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.sports_market import SportsMarketQuote


def test_observed_at_is_normalized_to_utc():
    quote = SportsMarketQuote(
        market_id="market-1",
        event_name="Example game",
        outcome="Home team wins",
        price=0.54,
        observed_at=datetime.fromisoformat("2025-01-15T12:00:00-05:00"),
    )

    assert quote.observed_at.isoformat() == "2025-01-15T17:00:00+00:00"
    assert quote.observed_at.utcoffset() == timedelta(0)


def test_observed_at_rejects_timezone_free_values():
    with pytest.raises(ValidationError):
        SportsMarketQuote(
            market_id="market-1",
            event_name="Example game",
            outcome="Home team wins",
            price=0.54,
            observed_at=datetime(2025, 1, 15, 12, 0),
        )

def test_price_must_be_between_0_and_1():
    with pytest.raises(ValidationError):
        SportsMarketQuote(
            market_id="market-1",
            event_name="Example game",
            outcome="Home team wins",
            price=1.01,
            observed_at=datetime.fromisoformat("2025-01-15T12:00:00Z"),
        )