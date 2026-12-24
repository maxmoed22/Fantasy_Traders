from datetime import datetime, timezone

from app.nba_market import NbaMoneylineSnapshot
from app.nba_model import chronological_home_win_probability


def snapshot(game_id: str, hour: int, winner: str) -> NbaMoneylineSnapshot:
    return NbaMoneylineSnapshot(
        game_id=game_id,
        home_team="Home Team",
        away_team="Away Team",
        sportsbook="DraftKings",
        tip_off_at=datetime(2025, 1, 15, hour, 0, tzinfo=timezone.utc),
        observed_at=datetime(2025, 1, 15, hour - 1, 0, tzinfo=timezone.utc),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=110 if winner == "Home Team" else 105,
        away_score=105 if winner == "Home Team" else 110,
        winner=winner,
    )


def test_chronological_model_uses_only_previous_games():
    snapshots = [
        snapshot("game-1", 18, "Home Team"),
        snapshot("game-2", 19, "Home Team"),
        snapshot("game-3", 20, "Away Team"),
    ]

    result = chronological_home_win_probability(snapshots)

    assert result["predictions"] == 2
    assert result["correct"] == 1
    assert result["accuracy"] == 0.5


def test_chronological_model_needs_at_least_two_games():
    result = chronological_home_win_probability([
        snapshot("game-1", 18, "Home Team"),
    ])

    assert result == {
        "predictions": 0,
        "correct": 0,
        "accuracy": 0.0,
        "brier_score": 0.0,
    }
