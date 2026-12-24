from datetime import datetime, timezone

from app.nba_market import NbaMoneylineSnapshot
from app import nba_snapshot_store

snapshot = NbaMoneylineSnapshot(
    game_id="401585601",
    home_team="Los Angeles Lakers",
    away_team="Golden State Warriors",
    sportsbook="DraftKings",
    tip_off_at=datetime(2024, 3, 17, 0, 30, tzinfo=timezone.utc),
    observed_at=datetime(2024, 3, 17, 0, 25, 38, tzinfo=timezone.utc),
    home_moneyline=-122,
    away_moneyline=102,
    home_score=121,
    away_score=128,
    winner="Golden State Warriors",
)
def test_save_and_get_snapshot(tmp_path, monkeypatch):
    monkeypatch.setattr(
        nba_snapshot_store,
        "DATABASE_PATH",
        tmp_path / "test.db",
    )

    nba_snapshot_store.save_snapshot(snapshot)
    retrieved = nba_snapshot_store.get_snapshot(
        "401585601",
        "DraftKings",
    )

    assert retrieved is not None
    assert retrieved.game_id == "401585601"
    assert retrieved.home_team == "Los Angeles Lakers"
    assert retrieved.away_team == "Golden State Warriors"
    assert retrieved.sportsbook == "DraftKings"
    assert retrieved.home_moneyline == -122
    assert retrieved.away_moneyline == 102


def test_returns_latest_capture_and_allows_missing_outcome(tmp_path, monkeypatch):
    monkeypatch.setattr(
        nba_snapshot_store,
        "DATABASE_PATH",
        tmp_path / "test.db",
    )
    earlier = snapshot.model_copy(
        update={"observed_at": datetime(2024, 3, 16, 12, 0, tzinfo=timezone.utc)}
    )
    latest = snapshot.model_copy(
        update={"home_score": None, "away_score": None, "winner": None}
    )

    nba_snapshot_store.save_snapshot(earlier)
    nba_snapshot_store.save_snapshot(latest)

    assert nba_snapshot_store.get_snapshot("401585601", "DraftKings") == latest


def test_get_snapshot_returns_none_when_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(
        nba_snapshot_store,
        "DATABASE_PATH",
        tmp_path / "test.db",
    )

    assert nba_snapshot_store.get_snapshot("missing", "DraftKings") is None


def test_list_snapshots(tmp_path, monkeypatch):
    monkeypatch.setattr(
        nba_snapshot_store,
        "DATABASE_PATH",
        tmp_path / "test.db",
    )

    nba_snapshot_store.save_snapshot(snapshot)
    snapshots = nba_snapshot_store.list_snapshots()

    assert len(snapshots) == 1
    assert snapshots[0].game_id == "401585601"


def test_save_snapshot_replaces_duplicate(tmp_path, monkeypatch):
    monkeypatch.setattr(
        nba_snapshot_store,
        "DATABASE_PATH",
        tmp_path / "test.db",
    )

    nba_snapshot_store.save_snapshot(snapshot)
    nba_snapshot_store.save_snapshot(snapshot)

    snapshots = nba_snapshot_store.list_snapshots()

    assert len(snapshots) == 1
