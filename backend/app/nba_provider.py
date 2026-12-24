from typing import Protocol

from .nba_market import NbaMoneylineSnapshot


class NbaMoneylineProvider(Protocol):
    def get_moneyline_snapshot(
        self,
        game_id: str,
    ) -> NbaMoneylineSnapshot | None:
        ...