from datetime import datetime, timedelta, timezone

from app.nba_features import build_features
from app.nba_market import NbaMoneylineSnapshot


def game(
    game_id: str,
    home: str,
    away: str,
    day: int,
    home_score: int,
    away_score: int,
    hour: int = 23,
) -> NbaMoneylineSnapshot:
    tip_off_at = datetime(2025, 1, day, hour, 0, tzinfo=timezone.utc)
    return NbaMoneylineSnapshot(
        game_id=game_id,
        home_team=home,
        away_team=away,
        sportsbook="DraftKings",
        tip_off_at=tip_off_at,
        observed_at=tip_off_at - timedelta(hours=1),
        home_moneyline=-150,
        away_moneyline=130,
        home_score=home_score,
        away_score=away_score,
        winner=home if home_score > away_score else away,
    )


def by_id(features):
    return {item.game_id: item for item in features}


def test_back_to_back_and_recent_form():
    features = by_id(
        build_features(
            [
                game("g1", "A", "B", 10, 110, 100),
                game("g2", "C", "A", 11, 90, 95),
            ]
        )
    )

    assert features["g2"].away_rest_days == 0
    assert features["g2"].away_win_pct == 1.0
    assert features["g2"].away_avg_margin == 10
    assert features["g2"].home_rest_days is None


def test_rest_days_counts_full_days_off():
    features = by_id(
        build_features(
            [
                game("g1", "A", "B", 10, 110, 100),
                game("g2", "A", "C", 13, 100, 90),
            ]
        )
    )

    assert features["g2"].home_rest_days == 2


def test_a_game_never_uses_its_own_result():
    features = build_features([game("g1", "A", "B", 10, 110, 100)])

    assert features[0].home_win_pct is None
    assert features[0].home_won is True


def test_results_before_they_could_be_final_are_ignored():
    features = by_id(
        build_features(
            [
                game("g1", "A", "B", 10, 110, 100, hour=20),
                game("g2", "C", "A", 10, 90, 95, hour=21),
            ]
        )
    )

    assert features["g2"].away_win_pct is None


def test_only_the_latest_capture_of_a_game_is_used():
    first = game("g1", "A", "B", 10, 110, 100)
    later = first.model_copy(
        update={
            "observed_at": first.observed_at + timedelta(minutes=30),
            "home_moneyline": -200,
            "away_moneyline": 170,
        }
    )

    features = build_features([first, later])

    assert len(features) == 1
    assert features[0].market_home_probability > 0.6
