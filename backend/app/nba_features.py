from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.nba_baselines import normalized_implied_probabilities
from app.nba_market import NbaMoneylineSnapshot

EASTERN = ZoneInfo("America/New_York")
# Games run about 2.5 hours, so earlier results are unknown until this long after tip-off.
RESULT_DELAY = timedelta(hours=3)
FORM_WINDOW = 10


@dataclass(frozen=True)
class GameFeatures:
    game_id: str
    market_home_probability: float
    home_rest_days: int | None
    away_rest_days: int | None
    home_win_pct: float | None
    away_win_pct: float | None
    home_avg_margin: float | None
    away_avg_margin: float | None
    home_won: bool | None


def _latest_per_game(
    snapshots: list[NbaMoneylineSnapshot],
) -> list[NbaMoneylineSnapshot]:
    latest: dict[str, NbaMoneylineSnapshot] = {}
    for snapshot in snapshots:
        current = latest.get(snapshot.game_id)
        if current is None or snapshot.observed_at > current.observed_at:
            latest[snapshot.game_id] = snapshot
    return list(latest.values())


def _results_before(
    games: list[NbaMoneylineSnapshot],
    team: str,
    cutoff: datetime,
) -> list[tuple[datetime, int]]:
    results = []
    for game in games:
        if game.home_score is None or game.away_score is None:
            continue
        if game.tip_off_at + RESULT_DELAY > cutoff:
            continue
        if game.home_team == team:
            margin = game.home_score - game.away_score
        elif game.away_team == team:
            margin = game.away_score - game.home_score
        else:
            continue
        results.append((game.tip_off_at, margin))
    return sorted(results)


def _team_features(
    games: list[NbaMoneylineSnapshot],
    team: str,
    tip_off_at: datetime,
) -> tuple[int | None, float | None, float | None]:
    results = _results_before(games, team, tip_off_at)
    if not results:
        return None, None, None

    last_game_date = results[-1][0].astimezone(EASTERN).date()
    game_date = tip_off_at.astimezone(EASTERN).date()
    rest_days = (game_date - last_game_date).days - 1

    recent = results[-FORM_WINDOW:]
    win_pct = sum(margin > 0 for _, margin in recent) / len(recent)
    avg_margin = sum(margin for _, margin in recent) / len(recent)
    return rest_days, win_pct, avg_margin


def build_features(snapshots: list[NbaMoneylineSnapshot]) -> list[GameFeatures]:
    games = _latest_per_game(snapshots)
    features = []

    for game in sorted(games, key=lambda item: item.tip_off_at):
        market_home_probability, _ = normalized_implied_probabilities(game)
        home_rest, home_pct, home_margin = _team_features(
            games, game.home_team, game.tip_off_at
        )
        away_rest, away_pct, away_margin = _team_features(
            games, game.away_team, game.tip_off_at
        )
        features.append(
            GameFeatures(
                game_id=game.game_id,
                market_home_probability=market_home_probability,
                home_rest_days=home_rest,
                away_rest_days=away_rest,
                home_win_pct=home_pct,
                away_win_pct=away_pct,
                home_avg_margin=home_margin,
                away_avg_margin=away_margin,
                home_won=None if game.winner is None else game.winner == game.home_team,
            )
        )

    return features
