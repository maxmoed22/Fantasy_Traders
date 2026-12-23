from datetime import datetime, timezone
from typing import Any

from .nba_market import NbaMoneylineSnapshot


def _parse_aware_datetime(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None

    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


class DunkApiMapper:
    def map_to_moneyline_snapshot(
        self,
        game: dict[str, Any],
        book: dict[str, Any],
    ) -> NbaMoneylineSnapshot | None:
        home = game.get("home")
        away = game.get("away")
        if not isinstance(home, dict) or not isinstance(away, dict):
            return None

        game_id = game.get("game_id")
        home_team = home.get("name")
        away_team = away.get("name")
        sportsbook = book.get("provider")
        home_moneyline = book.get("home_ml_close")
        away_moneyline = book.get("away_ml_close")
        tip_off_at = _parse_aware_datetime(game.get("starts_at"))
        observed_at = _parse_aware_datetime(book.get("captured_at"))

        if not isinstance(game_id, str) or not game_id:
            return None
        if not isinstance(home_team, str) or not home_team:
            return None
        if not isinstance(away_team, str) or not away_team:
            return None
        if not isinstance(sportsbook, str) or not sportsbook:
            return None
        if not isinstance(home_moneyline, int) or not isinstance(away_moneyline, int):
            return None
        if tip_off_at is None or observed_at is None or observed_at > tip_off_at:
            return None

        return NbaMoneylineSnapshot(
            game_id=game_id,
            home_team=home_team,
            away_team=away_team,
            sportsbook=sportsbook,
            home_moneyline=home_moneyline,
            away_moneyline=away_moneyline,
            observed_at=observed_at,
            tip_off_at=tip_off_at,
        )

    def map_game_for_sportsbook(
        self,
        game: dict[str, Any],
        preferred_sportsbook: str,
    ) -> NbaMoneylineSnapshot | None:
        books = game.get("books")
        if not isinstance(books, list):
            return None

        for book in books:
            if not isinstance(book, dict):
                continue
            provider = book.get("provider")
            if (
                isinstance(provider, str)
                and provider.casefold() == preferred_sportsbook.casefold()
            ):
                return self.map_to_moneyline_snapshot(game, book)

        return None

    def map_games_for_sportsbook(
        self,
        games: list[dict[str, Any]],
        preferred_sportsbook: str,
    ) -> list[NbaMoneylineSnapshot]:
        snapshots = []
        for game in games:
            snapshot = self.map_game_for_sportsbook(game, preferred_sportsbook)
            if snapshot is not None:
                snapshots.append(snapshot)
        return snapshots

    def map_response_for_sportsbook(
        self,
        response: dict[str, Any],
        preferred_sportsbook: str,
    ) -> list[NbaMoneylineSnapshot]:
        data = response.get("data")
        if not isinstance(data, dict):
            return []

        games = data.get("games")
        if not isinstance(games, list):
            return []

        return self.map_games_for_sportsbook(games, preferred_sportsbook)