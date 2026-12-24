from datetime import datetime, timezone

import httpx
import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.main import app
from app.nba_market import NbaMoneylineSnapshot

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_health_allows_frontend_origin():
    response = client.get(
        "/health",
        headers={"Origin": "http://localhost:3000"}
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"

def test_sample_sports_quote_endpoint_returns_synthetic_quote():
    response = client.get("/sports/quotes/sample")
    assert response.status_code == 200
    data = response.json()
    assert data["market_id"] == "synthetic-market-001"
    assert data["event_name"] == "Synthetic example event (not live market data)"
    assert data["outcome"] == "Example outcome"
    assert data["price"] == 0.54
    assert "observed_at" in data
    assert data["observed_at"].endswith("Z")


def test_nba_moneyline_endpoint_returns_snapshot(monkeypatch):
    monkeypatch.setenv("DUNKAPI_API_KEY", "test-key")

    snapshot = NbaMoneylineSnapshot(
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

    class FakeClient:
        def __init__(self, api_key: str):
            assert api_key == "test-key"

    class FakeProvider:
        def __init__(self, client):
            pass

        def get_moneyline_snapshot(self, game_id: str):
            assert game_id == "game-1"
            return snapshot

    monkeypatch.setattr(main_module, "get_snapshot", lambda game_id, sportsbook: None)
    monkeypatch.setattr(main_module, "save_snapshot", lambda snapshot: None)
    monkeypatch.setattr(main_module, "DunkApiClient", FakeClient)
    monkeypatch.setattr(main_module, "DunkApiNbaProvider", FakeProvider)

    response = client.get("/nba/moneyline/game-1")

    assert response.status_code == 200
    assert response.json()["game_id"] == "game-1"
    assert response.json()["sportsbook"] == "DraftKings"


def test_nba_moneyline_endpoint_returns_404(monkeypatch):
    monkeypatch.setenv("DUNKAPI_API_KEY", "test-key")

    class FakeClient:
        def __init__(self, api_key: str):
            pass

    class FakeProvider:
        def __init__(self, client):
            pass

        def get_moneyline_snapshot(self, game_id: str):
            return None

    monkeypatch.setattr(main_module, "get_snapshot", lambda game_id, sportsbook: None)
    monkeypatch.setattr(main_module, "save_snapshot", lambda snapshot: None)
    monkeypatch.setattr(main_module, "DunkApiClient", FakeClient)
    monkeypatch.setattr(main_module, "DunkApiNbaProvider", FakeProvider)

    response = client.get("/nba/moneyline/game-missing")

    assert response.status_code == 404

def test_nba_moneyline_endpoint_returns_cached_snapshot(monkeypatch):
    snapshot = NbaMoneylineSnapshot(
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
    monkeypatch.setattr(main_module, "get_snapshot", lambda game_id, sportsbook: snapshot)
    monkeypatch.setattr(main_module, "save_snapshot", lambda snapshot: None)

    response = client.get("/nba/moneyline/game-1")
    assert response.status_code == 200
    assert response.json()["game_id"] == "game-1"
    assert response.json()["sportsbook"] == "DraftKings"


def make_snapshot(tip_off_year, winner=None):
    return NbaMoneylineSnapshot(
        game_id="game-1",
        home_team="Boston Celtics",
        away_team="New York Knicks",
        sportsbook="DraftKings",
        tip_off_at=datetime(tip_off_year, 1, 15, 19, 0, tzinfo=timezone.utc),
        observed_at=datetime(tip_off_year, 1, 15, 18, 54, tzinfo=timezone.utc),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=110 if winner else None,
        away_score=105 if winner else None,
        winner=winner,
    )


def fake_dunkapi(monkeypatch, cached, fetched):
    saved = []

    class FakeProvider:
        def __init__(self, client):
            pass

        def get_moneyline_snapshot(self, game_id: str):
            if isinstance(fetched, Exception):
                raise fetched
            return fetched

    monkeypatch.setenv("DUNKAPI_API_KEY", "test-key")
    monkeypatch.setattr(main_module, "get_snapshot", lambda game_id, sportsbook: cached)
    monkeypatch.setattr(main_module, "save_snapshot", saved.append)
    monkeypatch.setattr(main_module, "DunkApiNbaProvider", FakeProvider)
    return saved


@pytest.mark.parametrize("error", [httpx.ConnectError("down"), ValueError("bad body")])
def test_nba_moneyline_returns_502_when_dunkapi_fails(monkeypatch, error):
    fake_dunkapi(monkeypatch, cached=None, fetched=error)

    assert client.get("/nba/moneyline/game-1").status_code == 502


def test_nba_moneyline_refreshes_cached_game_missing_its_result(monkeypatch):
    finished = make_snapshot(2025, winner="Boston Celtics")
    saved = fake_dunkapi(monkeypatch, cached=make_snapshot(2025), fetched=finished)

    response = client.get("/nba/moneyline/game-1")

    assert response.json()["winner"] == "Boston Celtics"
    assert saved == [finished]


@pytest.mark.parametrize("fetched", [httpx.ConnectError("down"), None])
def test_nba_moneyline_keeps_cached_game_when_refresh_fails(monkeypatch, fetched):
    saved = fake_dunkapi(monkeypatch, cached=make_snapshot(2025), fetched=fetched)

    response = client.get("/nba/moneyline/game-1")

    assert response.status_code == 200
    assert response.json()["winner"] is None
    assert saved == []


def test_nba_moneyline_does_not_refresh_upcoming_game(monkeypatch):
    unexpected = AssertionError("DunkAPI should not be called")
    fake_dunkapi(monkeypatch, cached=make_snapshot(2999), fetched=unexpected)

    assert client.get("/nba/moneyline/game-1").status_code == 200
