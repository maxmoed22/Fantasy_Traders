import math

from app.nba_market import NbaMoneylineSnapshot


def american_odds_to_probability(american_odds: int) -> float:
    if american_odds == 0:
        raise ValueError("American odds cannot be zero")
    if american_odds < 0:
        return abs(american_odds) / (abs(american_odds) + 100)
    return 100 / (american_odds + 100)


def normalized_implied_probabilities(
    snapshot: NbaMoneylineSnapshot,
) -> tuple[float, float]:
    home_probability = american_odds_to_probability(snapshot.home_moneyline)
    away_probability = american_odds_to_probability(snapshot.away_moneyline)
    probability_total = home_probability + away_probability

    if probability_total == 0:
        raise ValueError("Moneyline probabilities cannot sum to zero")

    return (
        home_probability / probability_total,
        away_probability / probability_total,
    )


def evaluate_market_probability_metrics(
    snapshots: list[NbaMoneylineSnapshot],
) -> dict[str, int | float]:
    completed = [snapshot for snapshot in snapshots if snapshot.winner is not None]
    brier_total = 0.0
    log_loss_total = 0.0

    for snapshot in completed:
        home_probability, _ = normalized_implied_probabilities(snapshot)
        actual_home_win = 1.0 if snapshot.winner == snapshot.home_team else 0.0

        brier_total += (home_probability - actual_home_win) ** 2

        probability = max(min(home_probability, 1 - 1e-12), 1e-12)
        outcome_probability = probability if actual_home_win == 1.0 else 1 - probability
        log_loss_total += -math.log(outcome_probability)

    total = len(completed)
    if total == 0:
        return {"predictions": 0, "brier_score": 0.0, "log_loss": 0.0}

    return {
        "predictions": total,
        "brier_score": brier_total / total,
        "log_loss": log_loss_total / total,
    }


def evaluate_home_team_baseline(
    snapshots: list[NbaMoneylineSnapshot],
) -> dict[str, int | float]:
    completed = [snapshot for snapshot in snapshots if snapshot.winner is not None]
    correct = sum(
        snapshot.winner == snapshot.home_team
        for snapshot in completed
    )
    total = len(completed)

    return {
        "predictions": total,
        "correct": correct,
        "accuracy": correct / total if total else 0.0,
    }


def evaluate_implied_probability_baseline(
    snapshots: list[NbaMoneylineSnapshot],
) -> dict[str, int | float]:
    completed = [snapshot for snapshot in snapshots if snapshot.winner is not None]
    predictions = 0
    correct = 0

    for snapshot in completed:
        home_probability = american_odds_to_probability(snapshot.home_moneyline)
        away_probability = american_odds_to_probability(snapshot.away_moneyline)
        probability_total = home_probability + away_probability

        if probability_total == 0:
            continue

        normalized_home_probability = home_probability / probability_total
        predicted_team = (
            snapshot.home_team
            if normalized_home_probability >= 0.5
            else snapshot.away_team
        )
        predictions += 1
        correct += predicted_team == snapshot.winner

    return {
        "predictions": predictions,
        "correct": correct,
        "accuracy": correct / predictions if predictions else 0.0,
    }


def evaluate_sportsbook_favorite_baseline(
    snapshots: list[NbaMoneylineSnapshot],
) -> dict[str, int | float]:
    completed = [snapshot for snapshot in snapshots if snapshot.winner is not None]
    predictions = 0
    correct = 0

    for snapshot in completed:
        home_odds = snapshot.home_moneyline
        away_odds = snapshot.away_moneyline

        if home_odds < 0 and away_odds >= 0:
            favorite = snapshot.home_team
        elif away_odds < 0 and home_odds >= 0:
            favorite = snapshot.away_team
        elif home_odds < 0 and away_odds < 0:
            if abs(home_odds) == abs(away_odds):
                continue
            favorite = (
                snapshot.home_team
                if abs(home_odds) > abs(away_odds)
                else snapshot.away_team
            )
        else:
            continue

        predictions += 1
        correct += favorite == snapshot.winner

    return {
        "predictions": predictions,
        "correct": correct,
        "accuracy": correct / predictions if predictions else 0.0,
    }
