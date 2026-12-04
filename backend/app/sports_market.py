from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator


class SportsMarketQuote(BaseModel):
    market_id: str = Field(min_length=1)
    event_name: str = Field(min_length=1)
    outcome: str = Field(min_length=1)
    price: float = Field(ge=0, le=1)
    observed_at: datetime

    @field_validator("observed_at")
    @classmethod
    def normalize_observed_at_to_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("observed_at must include a timezone")
        return value.astimezone(timezone.utc)