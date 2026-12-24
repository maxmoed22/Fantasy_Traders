from app.dunkapi_nba_provider import DunkApiNbaProvider


class FakeDunkApiClient:
    def __init__(self, response):
        self.response = response
        self.requested_game_id = None

    def get_odds(self, game_id: str):
        self.requested_game_id = game_id
        return self.response


def test_provider_maps_requested_sportsbook_snapshot():
    response = {
        "data": {
            "games": [
                {
                    "game_id": "game-1",
                    "starts_at": "2025-01-15T19:00:00-05:00",
                    "home": {"name": "Boston Celtics", "score": 110},
                    "away": {"name": "New York Knicks", "score": 105},
                    "books": [
                        {
                            "provider": "DraftKings",
                            "home_ml_close": -150,
                            "away_ml_close": 130,
                            "captured_at": "2025-01-15T18:54:00-05:00",
                        }
                    ],
                }
            ]
        }
    }
    client = FakeDunkApiClient(response)
    provider = DunkApiNbaProvider(client)

    snapshot = provider.get_moneyline_snapshot("game-1")

    assert client.requested_game_id == "game-1"
    assert snapshot is not None
    assert snapshot.game_id == "game-1"
    assert snapshot.sportsbook == "DraftKings"
    assert snapshot.home_moneyline == -150
    assert snapshot.away_moneyline == 130


def test_provider_returns_none_when_sportsbook_is_missing():
    response = {
        "data": {
            "games": [
                {
                    "game_id": "game-2",
                    "starts_at": "2025-01-15T19:00:00-05:00",
                    "home": {"name": "Boston Celtics", "score": 110},
                    "away": {"name": "New York Knicks", "score": 105},
                    "books": [
                        {
                            "provider": "BetMGM",
                            "home_ml_close": -145,
                            "away_ml_close": 125,
                            "captured_at": "2025-01-15T18:54:00-05:00",
                        }
                    ],
                }
            ]
        }
    }
    client = FakeDunkApiClient(response)
    provider = DunkApiNbaProvider(client)

    assert provider.get_moneyline_snapshot("game-2") is None
