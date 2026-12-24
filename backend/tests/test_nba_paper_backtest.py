from datetime import datetime, timezone

import pytest

from app.nba_features import GameFeatures
from app.nba_market import NbaMoneylineSnapshot
from app.nba_paper_backtest import run_paper_backtest


def snapshot(game_id: str, winner: str) -> NbaMoneylineSnapshot:
    return NbaMoneylineSnapshot(
        game_id=game_id,
        home_team="Home Team",
        away_team="Away Team",
        sportsbook="DraftKings",
        tip_off_at=datetime(2025, 1, 15, 19, 0, tzinfo=timezone.utc),
        observed_at=datetime(2025, 1, 15, 18, 54, tzinfo=timezone.utc),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=110 if winner == "Home Team" else 105,
        away_score=105 if winner == "Home Team" else 110,
        winner=winner,
    )


def feature(game_id: str) -> GameFeatures:
    return GameFeatures(
        game_id=game_id,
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
        home_won=True,
    )


def test_paper_backtest_sets_up_winning_and_losing_bets():
    won = snapshot("game-1", "Home Team")
    lost = snapshot("game-2", "Away Team")

    result = run_paper_backtest(
        [won, lost],
        [(feature("game-1"), 0.75), (feature("game-2"), 0.75)],
        starting_bankroll=50,
    )

    assert result.bets == 2
    assert result.wins == 1
    assert result.losses == 1
    assert result.profit_loss != 0


def test_paper_backtest_skips_missing_outcomes():
    unfinished = snapshot("game-1", "Home Team").model_copy(
        update={"winner": None, "home_score": None, "away_score": None}
    )

    result = run_paper_backtest(
        [unfinished],
        [(feature("game-1"), 0.75)],
    )

    assert result.bets == 0
    assert result.ending_bankroll == 50


def test_paper_backtest_skips_low_edge():
    result = run_paper_backtest(
        [snapshot("game-1", "Home Team")],
        [(feature("game-1"), 0.55)],
        minimum_edge=0.10,
    )

    assert result.bets == 0


def test_paper_backtest_rejects_negative_bankroll():
    with pytest.raises(ValueError, match="starting bankroll cannot be negative"):
        run_paper_backtest([], [], starting_bankroll=-1)
