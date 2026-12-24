from typing import Any

import httpx


class DunkApiClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_odds(self, game_id: str) -> dict[str, Any]:
        if not game_id:
            raise ValueError("game_id is required")
        url = "https://mcp.dunkapi.com/v1/get_odds"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
        }

        payload = {
            "game_id": game_id,
        }
        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=10.0,
        )
        response.raise_for_status()
        response_data = response.json()
        if not isinstance(response_data, dict):
            raise ValueError("DunkAPI response must be a dictionary")

        return response_data

    def get_odds_for_date(self, date: str) -> dict[str, Any]:
        if not date:
            raise ValueError("date is required")
        url = "https://mcp.dunkapi.com/v1/get_odds"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
        }

        payload = {
            "date": date,
            "league": "nba",
        }

        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=10.0,
        )
        
        response.raise_for_status()
        response_data = response.json()
        if not isinstance(response_data, dict):
            raise ValueError("DunkAPI response must be a dictionary")

        return response_data
