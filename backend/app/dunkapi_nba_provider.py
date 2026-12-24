from typing import Any, Protocol

from app.dunkapi_mapper import DunkApiMapper
from app.nba_market import NbaMoneylineSnapshot


class DunkApiClientProtocol(Protocol):
    def get_odds(self, game_id: str) -> dict[str, Any]:
        ...


class DunkApiNbaProvider:
    def __init__(
        self,
        client: DunkApiClientProtocol,
        preferred_sportsbook: str = "DraftKings",
    ):
        self.client = client
        self.preferred_sportsbook = preferred_sportsbook

    def get_moneyline_snapshot(
        self,
        game_id: str,
    ) -> NbaMoneylineSnapshot | None:
        response = self.client.get_odds(game_id=game_id)
        snapshots = DunkApiMapper().map_response_for_sportsbook(
            response,
            self.preferred_sportsbook,
        )

        if snapshots:
            return snapshots[0]
        return None
