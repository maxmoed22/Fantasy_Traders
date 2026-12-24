from app.dunkapi_date_loader import load_dunkapi_date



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
