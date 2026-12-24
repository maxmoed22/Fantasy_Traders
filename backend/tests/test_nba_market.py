from datetime import datetime

import pytest

from pydantic import ValidationError

from app.nba_market import NbaMoneylineSnapshot


def test_valid_snapshot():
    snapshot = NbaMoneylineSnapshot(
        game_id="game-1",
        home_team="Boston Celtics",
        away_team="New York Knicks",
        tip_off_at=datetime.fromisoformat("2025-01-15T19:00:00-05:00"),
        observed_at=datetime.fromisoformat("2025-01-15T18:00:00-05:00"),
        home_moneyline=-150,
        away_moneyline=130,
        sportsbook="DraftKings",
        home_score=110,
        away_score=105,
        winner="Boston Celtics",
    )
    assert snapshot.tip_off_at.isoformat() == "2025-01-16T00:00:00+00:00"
    assert snapshot.observed_at.isoformat() == "2025-01-15T23:00:00+00:00"


def test_tip_off_at_rejects_timezone_free_datetime():
    with pytest.raises(ValidationError):
        NbaMoneylineSnapshot(
            game_id="game-2",
            home_team="Boston Celtics",
            away_team="New York Knicks",
            tip_off_at=datetime(2025, 1, 15, 19, 0),
            observed_at=datetime.fromisoformat("2025-01-15T18:00:00-05:00"),
            home_moneyline=-150,
            away_moneyline=130,
            sportsbook="DraftKings",
            home_score=110,
            away_score=105,
            winner="Boston Celtics",
        )


def test_moneyline_rejects_values_with_magnitude_below_100():
    with pytest.raises(ValidationError):
        NbaMoneylineSnapshot(
            game_id="game-3",
            home_team="Boston Celtics",
            away_team="New York Knicks",
            tip_off_at=datetime.fromisoformat("2025-01-15T19:00:00-05:00"),
            observed_at=datetime.fromisoformat("2025-01-15T18:00:00-05:00"),
            home_moneyline=50,
            away_moneyline=130,
            sportsbook="DraftKings",
            home_score=110,
            away_score=105,
            winner="Boston Celtics",
        )


def test_teams_must_be_different():
    with pytest.raises(ValidationError):
        NbaMoneylineSnapshot(
            game_id="game-4",
            home_team="Boston Celtics",
            away_team="Boston Celtics",
            tip_off_at=datetime.fromisoformat("2025-01-15T19:00:00-05:00"),
            observed_at=datetime.fromisoformat("2025-01-15T18:00:00-05:00"),
            home_moneyline=-150,
            away_moneyline=130,
            sportsbook="DraftKings",
            home_score=110,
            away_score=105,
            winner="Boston Celtics",
        )


def test_observed_at_must_be_before_tip_off():
    with pytest.raises(ValidationError):
        NbaMoneylineSnapshot(
            game_id="game-5",
            home_team="Boston Celtics",
            away_team="New York Knicks",
            tip_off_at=datetime.fromisoformat("2025-01-15T19:00:00-05:00"),
            observed_at=datetime.fromisoformat("2025-01-15T20:00:00-05:00"),
            home_moneyline=-150,
            away_moneyline=130,
            sportsbook="DraftKings",
            home_score=110,
            away_score=105,
            winner="Boston Celtics",
        )


