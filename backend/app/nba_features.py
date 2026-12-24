from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.nba_baselines import normalized_implied_probabilities
from app.nba_market import NbaMoneylineSnapshot

EASTERN = ZoneInfo("America/New_York")
# Games run about 2.5 hours, so earlier results are unknown until this long after tip-off.
RESULT_DELAY = timedelta(hours=3)
FORM_WINDOW = 10
INITIAL_ELO = 1500.0
ELO_K_FACTOR = 20.0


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
    elo_difference: float
    head_to_head_win_pct: float | None
    home_back_to_back: bool
    away_back_to_back: bool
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


def _elo_expectation(rating: float, opponent_rating: float) -> float:
    return 1 / (1 + 10 ** ((opponent_rating - rating) / 400))


def _prior_head_to_head(
    games: list[NbaMoneylineSnapshot],
    home_team: str,
    away_team: str,
    cutoff: datetime,
) -> float | None:
    wins = 0
    games_played = 0

    for game in games:
        if game.tip_off_at + RESULT_DELAY > cutoff:
            continue
        if game.home_score is None or game.away_score is None:
            continue
        if not ({game.home_team, game.away_team} == {home_team, away_team}):
            continue
        if game.winner is None:
            continue

        games_played += 1
        if game.winner == home_team:
            wins += 1

    if games_played == 0:
        return None
    return wins / games_played


def _elo_ratings_before(
    games: list[NbaMoneylineSnapshot],
    cutoff: datetime,
) -> dict[str, float]:
    elo_ratings: dict[str, float] = {}

    for game in sorted(games, key=lambda item: item.tip_off_at):
        if game.tip_off_at + RESULT_DELAY > cutoff:
            break
        if game.home_score is None or game.away_score is None:
            continue

        home_elo = elo_ratings.get(game.home_team, INITIAL_ELO)
        away_elo = elo_ratings.get(game.away_team, INITIAL_ELO)
        home_expectation = _elo_expectation(home_elo, away_elo)
        actual_home = 1.0 if game.home_score > game.away_score else 0.0

        elo_ratings[game.home_team] = (
            home_elo + ELO_K_FACTOR * (actual_home - home_expectation)
        )
        elo_ratings[game.away_team] = (
            away_elo
            + ELO_K_FACTOR * ((1 - actual_home) - (1 - home_expectation))
        )

    return elo_ratings


def _is_back_to_back(
    games: list[NbaMoneylineSnapshot],
    team: str,
    tip_off_at: datetime,
) -> bool:
    results = _results_before(games, team, tip_off_at)
    if not results:
        return False

    previous_date = results[-1][0].astimezone(EASTERN).date()
    current_date = tip_off_at.astimezone(EASTERN).date()
    return (current_date - previous_date).days == 1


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

        elo_ratings = _elo_ratings_before(games, game.tip_off_at)
        home_elo = elo_ratings.get(game.home_team, INITIAL_ELO)
        away_elo = elo_ratings.get(game.away_team, INITIAL_ELO)
        head_to_head = _prior_head_to_head(
            games,
            game.home_team,
            game.away_team,
            game.tip_off_at,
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
                elo_difference=home_elo - away_elo,
                head_to_head_win_pct=head_to_head,
                home_back_to_back=_is_back_to_back(games, game.home_team, game.tip_off_at),
                away_back_to_back=_is_back_to_back(games, game.away_team, game.tip_off_at),
                home_won=None if game.winner is None else game.winner == game.home_team,
            )
        )

    return features
