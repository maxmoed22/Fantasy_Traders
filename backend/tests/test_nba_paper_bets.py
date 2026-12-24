from datetime import datetime, timezone

import pytest

from app.nba_market import NbaMoneylineSnapshot
from app.nba_paper_bets import (
    american_odds_profit,
    evaluate_paper_bet,
    settle_paper_bet,
)


def snapshot() -> NbaMoneylineSnapshot:
    return NbaMoneylineSnapshot(
        game_id="game-1",
        home_team="Boston Celtics",
        away_team="New York Knicks",
        sportsbook="DraftKings",
        tip_off_at=datetime(2025, 1, 15, 19, 0, tzinfo=timezone.utc),
        observed_at=datetime(2025, 1, 15, 18, 54, tzinfo=timezone.utc),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=110,
        away_score=105,
        winner="Boston Celtics",
    )


def test_american_odds_profit():
    assert american_odds_profit(10, -150) == 10 * 100 / 150
    assert american_odds_profit(10, 130) == 13


def test_american_odds_profit_rejects_invalid_stake_and_odds():
    with pytest.raises(ValueError, match="stake cannot be negative"):
        american_odds_profit(-1, -150)

    with pytest.raises(ValueError, match="American odds cannot be zero"):
        american_odds_profit(10, 0)


def test_evaluate_paper_bet_uses_model_edge_and_bankroll():
    bet = evaluate_paper_bet(
        snapshot(),
        model_home_probability=0.75,
        bankroll=50,
        minimum_edge=0.03,
        stake_fraction=0.01,
    )

    assert bet is not None
    assert bet.team == "Boston Celtics"
    assert bet.stake == 0.5
    assert bet.edge > 0.03


def test_evaluate_paper_bet_rejects_low_edge():
    bet = evaluate_paper_bet(
        snapshot(),
        model_home_probability=0.55,
        bankroll=50,
        minimum_edge=0.10,
    )

    assert bet is None


def test_settle_winning_and_losing_paper_bets():
    bet = evaluate_paper_bet(snapshot(), 0.75, 50)
    assert bet is not None

    winning_bet, winning_profit = settle_paper_bet(bet, "Boston Celtics")
    losing_bet, losing_profit = settle_paper_bet(bet, "New York Knicks")

    assert winning_bet.status == "won"
    assert winning_profit > 0
    assert losing_bet.status == "lost"
    assert losing_profit == -bet.stake
