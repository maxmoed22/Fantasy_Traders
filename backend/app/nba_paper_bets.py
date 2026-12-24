from dataclasses import dataclass

from app.nba_baselines import normalized_implied_probabilities
from app.nba_market import NbaMoneylineSnapshot


@dataclass(frozen=True)
class PaperBet:
    game_id: str
    team: str
    stake: float
    american_odds: int
    model_probability: float
    market_probability: float
    edge: float
    status: str


def american_odds_profit(stake: float, american_odds: int) -> float:
    if stake < 0:
        raise ValueError("stake cannot be negative")
    if american_odds == 0:
        raise ValueError("American odds cannot be zero")
    if american_odds < 0:
        return stake * 100 / abs(american_odds)
    return stake * american_odds / 100


def evaluate_paper_bet(
    snapshot: NbaMoneylineSnapshot,
    model_home_probability: float,
    bankroll: float,
    minimum_edge: float = 0.03,
    stake_fraction: float = 0.01,
) -> PaperBet | None:
    if not 0 <= model_home_probability <= 1:
        raise ValueError("model probability must be between zero and one")
    if bankroll < 0:
        raise ValueError("bankroll cannot be negative")
    if not 0 <= minimum_edge <= 1:
        raise ValueError("minimum edge must be between zero and one")
    if not 0 < stake_fraction <= 1:
        raise ValueError("stake fraction must be between zero and one")

    market_home_probability, market_away_probability = normalized_implied_probabilities(snapshot)

    if model_home_probability >= 0.5:
        team = snapshot.home_team
        american_odds = snapshot.home_moneyline
        model_probability = model_home_probability
        market_probability = market_home_probability
    else:
        team = snapshot.away_team
        american_odds = snapshot.away_moneyline
        model_probability = 1 - model_home_probability
        market_probability = market_away_probability

    edge = model_probability - market_probability
    if edge < minimum_edge:
        return None

    return PaperBet(
        game_id=snapshot.game_id,
        team=team,
        stake=bankroll * stake_fraction,
        american_odds=american_odds,
        model_probability=model_probability,
        market_probability=market_probability,
        edge=edge,
        status="pending",
    )


def settle_paper_bet(bet: PaperBet, winner: str) -> tuple[PaperBet, float]:
    if bet.status != "pending":
        raise ValueError("paper bet is already settled")

    if winner == bet.team:
        status = "won"
        profit = american_odds_profit(bet.stake, bet.american_odds)
    else:
        status = "lost"
        profit = -bet.stake

    return (
        PaperBet(
            game_id=bet.game_id,
            team=bet.team,
            stake=bet.stake,
            american_odds=bet.american_odds,
            model_probability=bet.model_probability,
            market_probability=bet.market_probability,
            edge=bet.edge,
            status=status,
        ),
        profit,
    )
