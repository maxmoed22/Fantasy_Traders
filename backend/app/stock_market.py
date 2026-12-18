from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator


class StockQuote(BaseModel):
    symbol: str = Field(min_length=1)
    price: float = Field(gt=0)
    observed_at: datetime

    @field_validator("observed_at")
    @classmethod
    def normalize_observed_at_to_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("observed_at must include a timezone")
        return value.astimezone(timezone.utc)