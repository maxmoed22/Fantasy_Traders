from datetime import datetime, timezone

from app.nba_market import NbaMoneylineSnapshot
from app.nba_features import GameFeatures
from app.nba_model import (
    chronological_home_win_probability,
    evaluate_logistic_model,
)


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


def test_logistic_model_needs_enough_training_rows():
    features = [
        GameFeatures(
            game_id=f"game-{index}",
            market_home_probability=0.55,
            home_rest_days=2,
            away_rest_days=1,
            home_win_pct=0.6,
            away_win_pct=0.4,
            home_avg_margin=3.0,
            away_avg_margin=-2.0,
            elo_difference=25.0,
            head_to_head_win_pct=0.6,
            home_back_to_back=False,
            away_back_to_back=False,
            home_won=bool(index % 2),
        )
        for index in range(5)
    ]

    result = evaluate_logistic_model(features, train_size=4)

    assert result["predictions"] == 1
    assert 0.0 <= result["accuracy"] <= 1.0
    assert 0.0 <= result["brier_score"] <= 1.0
    assert result["log_loss"] > 0


def test_walk_forward_probabilities_returns_test_rows_only():
    features = [
        GameFeatures(
            game_id=f"game-{index}",
            market_home_probability=0.55,
            home_rest_days=2,
            away_rest_days=1,
            home_win_pct=0.6,
            away_win_pct=0.4,
            home_avg_margin=3.0,
            away_avg_margin=-2.0,
            elo_difference=25.0,
            head_to_head_win_pct=0.6,
            home_back_to_back=False,
            away_back_to_back=False,
            home_won=bool(index % 2),
        )
        for index in range(6)
    ]

    from app.nba_model import walk_forward_probabilities

    probabilities = walk_forward_probabilities(features, train_size=4)

    assert len(probabilities) == 2
    assert probabilities[0][0].game_id == "game-4"
    assert 0 <= probabilities[0][1] <= 1


def test_walk_forward_probabilities_skips_unfinished_rows():
    features = [
        GameFeatures(
            game_id=f"game-{index}",
            market_home_probability=0.55,
            home_rest_days=2,
            away_rest_days=1,
            home_win_pct=0.6,
            away_win_pct=0.4,
            home_avg_margin=3.0,
            away_avg_margin=-2.0,
            elo_difference=25.0,
            head_to_head_win_pct=0.6,
            home_back_to_back=False,
            away_back_to_back=False,
            home_won=None if index == 3 else bool(index % 2),
        )
        for index in range(6)
    ]

    from app.nba_model import walk_forward_probabilities

    probabilities = walk_forward_probabilities(features, train_size=3)

    assert all(feature.game_id != "game-3" for feature, _ in probabilities)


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


