from collections.abc import Callable

import numpy as np
from sklearn.linear_model import LogisticRegression

from app.nba_features import GameFeatures

FeatureVector = Callable[[GameFeatures], list[float]]


def market_only(feature: GameFeatures) -> list[float]:
    return [feature.market_home_probability]


def market_rest_form(feature: GameFeatures) -> list[float]:
    return [
        feature.market_home_probability,
        0.0 if feature.home_rest_days is None else float(feature.home_rest_days),
        0.0 if feature.away_rest_days is None else float(feature.away_rest_days),
        0.0 if feature.home_win_pct is None else feature.home_win_pct,
        0.0 if feature.away_win_pct is None else feature.away_win_pct,
        0.0 if feature.home_avg_margin is None else feature.home_avg_margin,
        0.0 if feature.away_avg_margin is None else feature.away_avg_margin,
        float(feature.home_back_to_back),
        float(feature.away_back_to_back),
    ]


def market_elo_h2h(feature: GameFeatures) -> list[float]:
    return [
        feature.market_home_probability,
        feature.elo_difference,
        0.0 if feature.head_to_head_win_pct is None else feature.head_to_head_win_pct,
    ]


def all_features(feature: GameFeatures) -> list[float]:
    return market_rest_form(feature) + [
        feature.elo_difference,
        0.0 if feature.head_to_head_win_pct is None else feature.head_to_head_win_pct,
    ]


def compare_train_sizes(
    features: list[GameFeatures],
    vector: FeatureVector,
    train_sizes: tuple[int, ...] = (100, 200, 400, 800),
) -> dict[int, dict[str, int | float]]:
    return {
        train_size: evaluate_feature_set(features, vector, train_size=train_size)
        for train_size in train_sizes
    }


def evaluate_feature_set(
    features: list[GameFeatures],
    vector: FeatureVector,
    train_size: int = 100,
) -> dict[str, int | float]:
    rows = [feature for feature in features if feature.home_won is not None]
    if len(rows) <= train_size:
        return {"predictions": 0, "accuracy": 0.0, "brier_score": 0.0, "log_loss": 0.0}

    correct = 0
    brier_total = 0.0
    log_loss_total = 0.0
    predictions = 0

    for index in range(train_size, len(rows)):
        training = rows[:index]
        y_train = [1 if row.home_won else 0 for row in training]
        if len(set(y_train)) < 2:
            continue

        model = LogisticRegression(max_iter=1000)
        model.fit(
            np.asarray([vector(row) for row in training]),
            np.asarray(y_train),
        )
        probability = float(
            model.predict_proba(np.asarray([vector(rows[index])]))[0][1]
        )
        actual = 1.0 if rows[index].home_won else 0.0

        correct += (probability >= 0.5) == actual
        brier_total += (probability - actual) ** 2
        log_loss_total += -float(
            np.log(probability if actual else 1 - probability)
        )
        predictions += 1

    if predictions == 0:
        return {"predictions": 0, "accuracy": 0.0, "brier_score": 0.0, "log_loss": 0.0}

    return {
        "predictions": predictions,
        "accuracy": correct / predictions,
        "brier_score": brier_total / predictions,
        "log_loss": log_loss_total / predictions,
    }
