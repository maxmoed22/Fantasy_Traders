from dataclasses import dataclass

from app.nba_features import GameFeatures
from app.nba_market import NbaMoneylineSnapshot
from app.nba_paper_bets import (
    PaperBet,
    evaluate_paper_bet,
    settle_paper_bet,
)


@dataclass(frozen=True)
class PaperBacktestResult:
    starting_bankroll: float
    ending_bankroll: float
    profit_loss: float
    bets: int
    wins: int
    losses: int
    settled_bets: tuple[PaperBet, ...]


def run_paper_backtest(
    snapshots: list[NbaMoneylineSnapshot],
    probabilities: list[tuple[GameFeatures, float]],
    starting_bankroll: float = 50.0,
    minimum_edge: float = 0.03,
    stake_fraction: float = 0.01,
) -> PaperBacktestResult:
    if starting_bankroll < 0:
        raise ValueError("starting bankroll cannot be negative")

    snapshots_by_id = {
        snapshot.game_id: snapshot
        for snapshot in snapshots
    }

    bankroll = starting_bankroll
    settled_bets = []

    for feature, model_probability in probabilities:
        snapshot = snapshots_by_id.get(feature.game_id)
        if snapshot is None or snapshot.winner is None:
            continue

        bet = evaluate_paper_bet(
            snapshot,
            model_probability,
            bankroll,
            minimum_edge=minimum_edge,
            stake_fraction=stake_fraction,
        )
        if bet is None:
            continue

        settled_bet, profit = settle_paper_bet(bet, snapshot.winner)
        settled_bets.append(settled_bet)
        bankroll += profit

        if bankroll < 0:
            raise ValueError("paper bankroll cannot be negative")

    wins = sum(bet.status == "won" for bet in settled_bets)
    losses = sum(bet.status == "lost" for bet in settled_bets)

    return PaperBacktestResult(
        starting_bankroll=starting_bankroll,
        ending_bankroll=round(bankroll, 10),
        profit_loss=round(bankroll - starting_bankroll, 10),
        bets=len(settled_bets),
        wins=wins,
        losses=losses,
        settled_bets=tuple(settled_bets),
    )
