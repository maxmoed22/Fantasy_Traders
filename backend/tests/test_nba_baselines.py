from datetime import datetime, timezone

import pytest

from app.nba_baselines import (
    american_odds_to_probability,
    evaluate_market_probability_metrics,
    evaluate_home_team_baseline,
    evaluate_implied_probability_baseline,
    evaluate_sportsbook_favorite_baseline,
)
from app.nba_market import NbaMoneylineSnapshot


def snapshot(game_id: str, winner: str) -> NbaMoneylineSnapshot:
    return NbaMoneylineSnapshot(
        game_id=game_id,
        home_team="Home Team",
        away_team="Away Team",
        sportsbook="DraftKings",
        tip_off_at=datetime(2025, 1, 15, 19, 0, tzinfo=timezone.utc),
        observed_at=datetime(2025, 1, 15, 18, 54, tzinfo=timezone.utc),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=110 if winner == "Home Team" else 105,
        away_score=105 if winner == "Home Team" else 110,
        winner=winner,
    )


def test_market_probability_metrics_for_one_home_win():
    game = snapshot("game-1", "Home Team")

    result = evaluate_market_probability_metrics([game])

    assert result["predictions"] == 1
    assert 0 < result["brier_score"] < 1
    assert result["log_loss"] > 0


def test_market_probability_metrics_ignore_unfinished_games():
    finished = snapshot("game-1", "Home Team")
    unfinished = finished.model_copy(update={"winner": None, "home_score": None, "away_score": None})

    result = evaluate_market_probability_metrics([finished, unfinished])

    assert result["predictions"] == 1


def test_negative_american_odds_probability():
    probability = american_odds_to_probability(-150)

    assert round(probability, 6) == 0.6


def test_positive_american_odds_probability():
    probability = american_odds_to_probability(130)

    assert round(probability, 6) == 0.434783


def test_zero_american_odds_is_invalid():
    with pytest.raises(ValueError, match="cannot be zero"):
        american_odds_to_probability(0)


def test_home_team_baseline_accuracy():
    snapshots = [
        snapshot("game-1", "Home Team"),
        snapshot("game-2", "Away Team"),
        snapshot("game-3", "Home Team"),
    ]

    result = evaluate_home_team_baseline(snapshots)

    assert result == {
        "predictions": 3,
        "correct": 2,
        "accuracy": 2 / 3,
    }


def test_implied_probability_baseline_predicts_home_when_home_probability_is_higher():
    game = snapshot("game-1", "Home Team")
    game = game.model_copy(
        update={"home_moneyline": -150, "away_moneyline": 130}
    )

    result = evaluate_implied_probability_baseline([game])

    assert result == {
        "predictions": 1,
        "correct": 1,
        "accuracy": 1.0,
    }


def test_implied_probability_baseline_predicts_away_when_away_probability_is_higher():
    game = snapshot("game-1", "Away Team")
    game = game.model_copy(
        update={"home_moneyline": 130, "away_moneyline": -150}
    )

    result = evaluate_implied_probability_baseline([game])

    assert result == {
        "predictions": 1,
        "correct": 1,
        "accuracy": 1.0,
    }


def test_sportsbook_favorite_baseline():
    home_favorite = snapshot("game-1", "Home Team")
    home_favorite = home_favorite.model_copy(
        update={"home_moneyline": -150, "away_moneyline": 130}
    )

    away_favorite = snapshot("game-2", "Away Team")
    away_favorite = away_favorite.model_copy(
        update={"home_moneyline": 130, "away_moneyline": -150}
    )

    result = evaluate_sportsbook_favorite_baseline(
        [home_favorite, away_favorite]
    )

    assert result == {
        "predictions": 2,
        "correct": 2,
        "accuracy": 1.0,
    }


def test_sportsbook_favorite_baseline_skips_equal_odds():
    equal_odds = snapshot("game-1", "Home Team")
    equal_odds = equal_odds.model_copy(
        update={"home_moneyline": -110, "away_moneyline": -110}
    )

    result = evaluate_sportsbook_favorite_baseline([equal_odds])

    assert result == {
        "predictions": 0,
        "correct": 0,
        "accuracy": 0.0,
    }


def test_home_team_baseline_ignores_unfinished_games():
    finished = snapshot("game-1", "Home Team")
    unfinished = finished.model_copy(update={"winner": None, "home_score": None, "away_score": None})

    result = evaluate_home_team_baseline([finished, unfinished])

    assert result["predictions"] == 1
    assert result["correct"] == 1
    assert result["accuracy"] == 1.0
