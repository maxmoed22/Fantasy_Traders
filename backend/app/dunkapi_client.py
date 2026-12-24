from typing import Any

import httpx

API_URL = "https://mcp.dunkapi.com/v1/get_odds"


class DunkApiClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.credits_remaining: int | None = None

    def get_odds(self, game_id: str) -> dict[str, Any]:
        if not game_id:
            raise ValueError("game_id is required")
        return self._post({"game_id": game_id})

    def get_odds_for_date(
        self,
        date: str,
        end_date: str | None = None,
        offset: int = 0,
    ) -> dict[str, Any]:
        if not date:
            raise ValueError("date is required")

        payload: dict[str, Any] = {"date": date, "league": "nba"}
        if end_date:
            payload["end_date"] = end_date
        if offset:
            payload["offset"] = offset

        return self._post(payload, timeout=30.0 if end_date else 10.0)

    def _post(self, payload: dict[str, Any], timeout: float = 10.0) -> dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
        }
        response = httpx.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=timeout,
        )
        response.raise_for_status()

        remaining = response.headers.get("x-credits-remaining")
        if remaining is not None and remaining.isdigit():
            self.credits_remaining = int(remaining)

        response_data = response.json()
        if not isinstance(response_data, dict):
            raise ValueError("DunkAPI response must be a dictionary")

        return response_data
