import datetime as dt

import httpx

from app.dunkapi_date_loader import load_dunkapi_date, load_dunkapi_window



class FakeDunkApiClient:
    def __init__(self, response):
        self.response = response
        self.requested_date = None

    def get_odds_for_date(self, date: str):
        self.requested_date = date
        return self.response

def test_load_dunkapi_date(monkeypatch):
    response = {
        "data": {
            "games": [
                {
                    "game_id": "401585601",
                    "starts_at": "2024-03-17T00:30:00.000Z",
                    "home": {"name": "Los Angeles Lakers", "score": 121},
                    "away": {"name": "Golden State Warriors", "score": 128},
                    "books": [
                        {
                            "provider": "DraftKings",
                            "home_ml_close": -122,
                            "away_ml_close": 102,
                            "captured_at": "2024-03-17T00:25:38.000Z",
                        }
                    ],
                }
            ]
        }
    }
    saved_snapshots = []

    monkeypatch.setattr(
        "app.dunkapi_date_loader.save_snapshot",
        saved_snapshots.append,
    )

    client = FakeDunkApiClient(response)
    snapshots = load_dunkapi_date(client, "2024-03-16")

    assert client.requested_date == "2024-03-16"
    assert len(snapshots) == 1
    assert snapshots[0].game_id == "401585601"
    assert snapshots[0].sportsbook == "DraftKings"
    assert saved_snapshots == snapshots


def make_game(game_id: str) -> dict:
    return {
        "game_id": game_id,
        "status": "final",
        "starts_at": "2024-03-17T00:30:00.000Z",
        "home": {"name": "Los Angeles Lakers", "score": 121},
        "away": {"name": "Golden State Warriors", "score": 128},
        "books": [
            {
                "provider": "DraftKings",
                "home_ml_close": -122,
                "away_ml_close": 102,
                "captured_at": "2024-03-17T00:25:38.000Z",
            }
        ],
    }


class FakeWindowClient:
    def __init__(self, pages, credits=500, cost=10):
        self.pages = pages
        self.credits_remaining = credits
        self.cost = cost
        self.requests = []

    def get_odds_for_date(self, date, end_date=None, offset=0):
        self.requests.append((date, end_date, offset))
        self.credits_remaining -= self.cost
        return self.pages[(date, offset)]


def test_window_loader_follows_next_offset(monkeypatch):
    saved = []
    monkeypatch.setattr("app.dunkapi_date_loader.save_snapshot", saved.append)
    client = FakeWindowClient(
        {
            ("2024-03-10", 0): {"data": {"games": [make_game("a")], "next_offset": 40}},
            ("2024-03-10", 40): {"data": {"games": [make_game("b")], "next_offset": None}},
        }
    )

    summary = load_dunkapi_window(client, dt.date(2024, 3, 10), dt.date(2024, 3, 10))

    assert client.requests == [("2024-03-10", None, 0), ("2024-03-10", None, 40)]
    assert summary == {"calls": 2, "games": 2, "saved": 2}
    assert [snapshot.game_id for snapshot in saved] == ["a", "b"]


def test_window_loader_splits_the_window_into_chunks(monkeypatch):
    monkeypatch.setattr("app.dunkapi_date_loader.save_snapshot", lambda snapshot: None)
    empty = {"data": {"games": []}}
    client = FakeWindowClient({("2024-03-01", 0): empty, ("2024-03-08", 0): empty})

    load_dunkapi_window(
        client, dt.date(2024, 3, 1), dt.date(2024, 3, 10), chunk_days=7
    )

    assert client.requests == [
        ("2024-03-01", "2024-03-07", 0),
        ("2024-03-08", "2024-03-10", 0),
    ]


def test_window_loader_waits_out_a_rate_limit(monkeypatch):
    monkeypatch.setattr("app.dunkapi_date_loader.save_snapshot", lambda snapshot: None)
    sleeps = []
    monkeypatch.setattr("app.dunkapi_date_loader.time.sleep", sleeps.append)

    request = httpx.Request("POST", "https://example.test")
    limited = httpx.HTTPStatusError(
        "429", request=request, response=httpx.Response(429, request=request)
    )

    class RateLimitedOnceClient(FakeWindowClient):
        def get_odds_for_date(self, date, end_date=None, offset=0):
            if not self.requests:
                self.requests.append((date, end_date, offset))
                raise limited
            return super().get_odds_for_date(date, end_date, offset)

    client = RateLimitedOnceClient({("2024-03-01", 0): {"data": {"games": [make_game("a")]}}})

    summary = load_dunkapi_window(client, dt.date(2024, 3, 1), dt.date(2024, 3, 1))

    assert summary == {"calls": 1, "games": 1, "saved": 1}
    assert len(client.requests) == 2
    assert sleeps == [65.0]


def test_window_loader_stops_before_dipping_into_the_reserve(monkeypatch):
    monkeypatch.setattr("app.dunkapi_date_loader.save_snapshot", lambda snapshot: None)
    monkeypatch.setattr("app.dunkapi_date_loader.time.sleep", lambda seconds: None)
    empty = {"data": {"games": []}}
    client = FakeWindowClient(
        {(f"2024-03-0{day}", 0): empty for day in range(1, 6)},
        credits=50,
    )

    summary = load_dunkapi_window(
        client, dt.date(2024, 3, 1), dt.date(2024, 3, 5), reserve_credits=20
    )

    assert summary["calls"] == 3
    assert client.credits_remaining == 20
