import math

import numpy as np
from sklearn.linear_model import LogisticRegression

from app.nba_features import GameFeatures
from app.nba_market import NbaMoneylineSnapshot


def evaluate_logistic_model(
    features: list[GameFeatures],
    train_size: int = 100,
) -> dict[str, int | float]:
    rows = [
        feature
        for feature in features
        if feature.home_won is not None
    ]
    if len(rows) <= train_size:
        return {"predictions": 0, "accuracy": 0.0, "brier_score": 0.0, "log_loss": 0.0}

    def vector(feature: GameFeatures) -> list[float]:
        values = [
            feature.market_home_probability,
            feature.home_rest_days,
            feature.away_rest_days,
            feature.home_win_pct,
            feature.away_win_pct,
            feature.home_avg_margin,
            feature.away_avg_margin,
            feature.elo_difference,
            feature.head_to_head_win_pct,
        ]
        return [0.0 if value is None else float(value) for value in values]

    correct = 0
    brier_total = 0.0
    log_loss_total = 0.0
    predictions = 0

    for index in range(train_size, len(rows)):
        training = rows[:index]
        x_train = [vector(row) for row in training]
        y_train = [1 if row.home_won else 0 for row in training]

        if len(set(y_train)) < 2:
            continue

        model = LogisticRegression(max_iter=1000)
        model.fit(np.asarray(x_train), np.asarray(y_train))

        probability = float(
            model.predict_proba(np.asarray([vector(rows[index])]))[0][1]
        )
        actual = 1.0 if rows[index].home_won else 0.0

        correct += (probability >= 0.5) == actual
        brier_total += (probability - actual) ** 2
        safe_probability = max(min(probability, 1 - 1e-12), 1e-12)
        log_loss_total += -math.log(
            safe_probability if actual else 1 - safe_probability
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


def chronological_home_win_probability(
    snapshots: list[NbaMoneylineSnapshot],
) -> dict[str, int | float]:
    completed = [
        snapshot
        for snapshot in snapshots
        if snapshot.winner is not None
    ]
    ordered = sorted(completed, key=lambda snapshot: snapshot.tip_off_at)

    if len(ordered) < 2:
        return {
            "predictions": 0,
            "correct": 0,
            "accuracy": 0.0,
            "brier_score": 0.0,
        }

    correct = 0
    brier_total = 0.0

    for index, snapshot in enumerate(ordered):
        if index == 0:
            continue

        training = ordered[:index]
        home_wins = sum(
            previous.winner == previous.home_team
            for previous in training
        )
        home_probability = home_wins / len(training)
        actual_home_win = 1.0 if snapshot.winner == snapshot.home_team else 0.0

        predicted_team = (
            snapshot.home_team
            if home_probability >= 0.5
            else snapshot.away_team
        )
        correct += predicted_team == snapshot.winner
        brier_total += (home_probability - actual_home_win) ** 2

    predictions = len(ordered) - 1

    return {
        "predictions": predictions,
        "correct": correct,
        "accuracy": correct / predictions if predictions else 0.0,
        "brier_score": brier_total / predictions if predictions else 0.0,
    }

def walk_forward_probabilities(
    features: list[GameFeatures],
    train_size: int = 100,
) -> list[tuple[GameFeatures, float]]:
    rows = [
        feature
        for feature in features
        if feature.home_won is not None
    ]
    if len(rows) <= train_size:
        return []

    def vector(feature: GameFeatures) -> list[float]:
        values = [
            feature.market_home_probability,
            feature.home_rest_days,
            feature.away_rest_days,
            feature.home_win_pct,
            feature.away_win_pct,
            feature.home_avg_margin,
            feature.away_avg_margin,
            feature.elo_difference,
            feature.head_to_head_win_pct,
        ]
        return [0.0 if value is None else float(value) for value in values]

    probabilities = []

    for index in range(train_size, len(rows)):
        training = rows[:index]
        x_train = [vector(row) for row in training]
        y_train = [1 if row.home_won else 0 for row in training]

        if len(set(y_train)) < 2:
            continue

        model = LogisticRegression(max_iter=1000)
        model.fit(np.asarray(x_train), np.asarray(y_train))

        probability = float(
            model.predict_proba(np.asarray([vector(rows[index])]))[0][1]
        )
        probabilities.append((rows[index], probability))

    return probabilities


