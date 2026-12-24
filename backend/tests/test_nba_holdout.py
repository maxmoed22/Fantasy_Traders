from datetime import date, datetime, timezone

from app.nba_features import GameFeatures
from app.nba_holdout import run_edge_holdout
from app.nba_market import NbaMoneylineSnapshot
from app.nba_snapshot_store import DATABASE_PATH


def snapshot(game_id: str, year: int, month: int, day: int) -> NbaMoneylineSnapshot:
    return NbaMoneylineSnapshot(
        game_id=game_id,
        home_team="Home Team",
        away_team="Away Team",
        sportsbook="DraftKings",
        tip_off_at=datetime(year, month, day, 19, 0, tzinfo=timezone.utc),
        observed_at=datetime(year, month, day, 18, 54, tzinfo=timezone.utc),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=110,
        away_score=105,
        winner="Home Team",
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


def test_holdout_filters_by_start_date(monkeypatch, tmp_path):
    from app import nba_snapshot_store

    monkeypatch.setattr(nba_snapshot_store, "DATABASE_PATH", tmp_path / "test.db")
    nba_snapshot_store.save_snapshot(snapshot("old", 2024, 3, 1))
    nba_snapshot_store.save_snapshot(snapshot("new", 2024, 4, 10))

    probabilities = [(feature("old"), 0.75), (feature("new"), 0.75)]
    results = run_edge_holdout(date(2024, 4, 9), probabilities)

    assert 0.02 in results
    assert results[0.02].bets == 1
