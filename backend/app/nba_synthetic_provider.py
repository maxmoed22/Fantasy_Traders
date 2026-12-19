from datetime import datetime, timedelta, timezone

from .nba_market import NbaMoneylineSnapshot


class SyntheticNbaProvider:
    def get_moneyline_snapshot(self, game_id: str) -> NbaMoneylineSnapshot:
        # Generate a synthetic snapshot with dummy data
        observed_at = datetime.now(timezone.utc)
        tip_off_at = observed_at + timedelta(hours=1)
        return NbaMoneylineSnapshot(
            game_id=game_id,
            home_team="Boston Celtics",
            away_team="New York Knicks",
            home_moneyline=-150,
            away_moneyline=130,
            observed_at=observed_at,
            tip_off_at=tip_off_at,
            sportsbook="DraftKings",
        )