from datetime import date

from app.nba_paper_backtest import PaperBacktestResult, run_paper_backtest
from app.nba_snapshot_store import list_snapshots


def run_edge_holdout(
    start_date: date,
    probabilities,
    starting_bankroll: float = 50,
    stake_fraction: float = 0.01,
    edges: tuple[float, ...] = (0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09),
) -> dict[float, PaperBacktestResult]:
    snapshots = list_snapshots()
    snapshot_by_id = {snapshot.game_id: snapshot for snapshot in snapshots}

    holdout_pairs = []
    for feature, probability in probabilities:
        snapshot = snapshot_by_id.get(feature.game_id)
        if snapshot is None:
            continue
        if snapshot.tip_off_at.date() >= start_date:
            holdout_pairs.append((feature, probability))

    results = {}
    for edge in edges:
        results[edge] = run_paper_backtest(
            snapshots,
            holdout_pairs,
            starting_bankroll=starting_bankroll,
            minimum_edge=edge,
            stake_fraction=stake_fraction,
        )
    return results
