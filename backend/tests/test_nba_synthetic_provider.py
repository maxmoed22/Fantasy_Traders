from app.nba_synthetic_provider import SyntheticNbaProvider


def test_synthetic_nba_provider():
    snapshot = SyntheticNbaProvider().get_moneyline_snapshot("game-1")
    assert snapshot.observed_at < snapshot.tip_off_at
    assert snapshot.game_id == "game-1"