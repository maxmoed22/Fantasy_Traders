from app.nba_market import NbaMoneylineSnapshot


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
