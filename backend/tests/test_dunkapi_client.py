import pytest

from backend.app.dunkapi_client import DunkApiClient


def test_get_odds_sends_request_and_returns_json(monkeypatch):
    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"odds": "some_odds"}

    def mock_post(url, headers, json, timeout):
        assert url == "https://mcp.dunkapi.com/v1/get_odds"
        assert headers == {
            "Content-Type": "application/json",
            "x-api-key": "test_api_key",
        }
        assert json == {"game_id": "test_game_id"}
        assert timeout == 10.0
        return MockResponse()

    monkeypatch.setattr("httpx.post", mock_post)

    client = DunkApiClient(api_key="test_api_key")
    response = client.get_odds(game_id="test_game_id")

    assert response == {"odds": "some_odds"}


def test_get_odds_rejects_missing_game_id():
    client = DunkApiClient(api_key="test_api_key")

    with pytest.raises(ValueError, match="game_id is required"):
        client.get_odds(game_id="")


def test_get_odds_for_date_sends_request_and_returns_json(monkeypatch):
    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"odds": "some_odds"}

    def mock_post(url, headers, json, timeout):
        assert url == "https://mcp.dunkapi.com/v1/get_odds"
        assert headers == {
            "Content-Type": "application/json",
            "x-api-key": "test_api_key",
        }
        assert json == {"date": "2024-03-16", "league": "nba"}
        assert timeout == 10.0
        return MockResponse()

    monkeypatch.setattr("httpx.post", mock_post)

    client = DunkApiClient(api_key="test_api_key")
    response = client.get_odds_for_date(date="2024-03-16")

    assert response == {"odds": "some_odds"}

def test_get_odds_for_date_rejects_missing_date():
    client = DunkApiClient(api_key="test_api_key")

    with pytest.raises(ValueError, match="date is required"):
        client.get_odds_for_date(date="")