from datetime import datetime, timezone

from pydantic import BaseModel, Field, ValidationInfo, field_validator, model_validator


class NbaMoneylineSnapshot(BaseModel):
    game_id: str = Field(min_length=1)
    home_team: str = Field(min_length=1)
    away_team: str = Field(min_length=1)
    sportsbook: str = Field(min_length=1)
    tip_off_at: datetime
    observed_at: datetime
    home_moneyline: int
    away_moneyline: int

    @field_validator("tip_off_at", "observed_at")
    @classmethod
    def normalize_to_utc(cls, value: datetime, info: ValidationInfo) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{info.field_name} must include a timezone")
        return value.astimezone(timezone.utc)

    @field_validator("home_moneyline", "away_moneyline")
    @classmethod
    def validate_moneyline(cls, value: int, info: ValidationInfo) -> int:
        if abs(value) < 100:
            raise ValueError(
                f"{info.field_name} must be at least 100 in magnitude"
            )
        return value

    @model_validator(mode="after")
    def validate_pregame_snapshot(self) -> "NbaMoneylineSnapshot":
        if self.home_team == self.away_team:
            raise ValueError("home_team and away_team must be different")
        if self.observed_at > self.tip_off_at:
            raise ValueError("observed_at must be at or before tip_off_at")
        return self

    