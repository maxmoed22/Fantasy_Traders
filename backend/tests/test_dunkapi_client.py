import pytest

from backend.app.dunkapi_client import DunkApiClient


def test_get_odds_sends_request_and_returns_json(monkeypatch):
    class MockResponse:
        headers = {"x-credits-remaining": "490"}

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
        headers = {}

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


def test_get_odds_for_date_sends_range_and_offset_and_tracks_credits(monkeypatch):
    class MockResponse:
        headers = {"x-credits-remaining": "420"}

        def raise_for_status(self):
            pass

        def json(self):
            return {"data": {}}

    sent = {}

    def mock_post(url, headers, json, timeout):
        sent.update(json=json, timeout=timeout)
        return MockResponse()

    monkeypatch.setattr("httpx.post", mock_post)

    client = DunkApiClient(api_key="test_api_key")
    client.get_odds_for_date("2024-03-10", end_date="2024-03-16", offset=40)

    assert sent["json"] == {
        "date": "2024-03-10",
        "league": "nba",
        "end_date": "2024-03-16",
        "offset": 40,
    }
    assert sent["timeout"] == 30.0
    assert client.credits_remaining == 420
