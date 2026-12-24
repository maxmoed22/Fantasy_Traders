from app.nba_feature_ablation import (
    all_features,
    compare_train_sizes,
    evaluate_feature_set,
    market_elo_h2h,
    market_only,
    market_rest_form,
)
from app.nba_features import GameFeatures


def feature(index: int) -> GameFeatures:
    return GameFeatures(
        game_id=f"game-{index}",
        market_home_probability=0.55,
        home_rest_days=index % 3,
        away_rest_days=(index + 1) % 3,
        home_win_pct=0.6,
        away_win_pct=0.4,
        home_avg_margin=3.0,
        away_avg_margin=-2.0,
        elo_difference=25.0,
        head_to_head_win_pct=0.6,
        home_back_to_back=index % 2 == 0,
        away_back_to_back=index % 3 == 0,
        home_won=bool(index % 2),
    )


def test_feature_ablation_vectors_return_numbers():
    row = feature(1)

    assert all(isinstance(value, float) for value in market_only(row))
    assert len(market_rest_form(row)) == 9
    assert len(market_elo_h2h(row)) == 3
    assert len(all_features(row)) == 11


def test_feature_ablation_needs_training_rows():
    result = evaluate_feature_set([feature(1), feature(2)], market_only, train_size=100)

    assert result == {
        "predictions": 0,
        "accuracy": 0.0,
        "brier_score": 0.0,
        "log_loss": 0.0,
    }


def test_compare_train_sizes_returns_each_size():
    rows = [feature(index) for index in range(120)]

    result = compare_train_sizes(
        rows,
        market_only,
        train_sizes=(100, 200),
    )

    assert set(result) == {100, 200}
