from app.dunkapi_mapper import DunkApiMapper


def test_maps_game_and_sportsbook_to_snapshot():
    game = {
        "game_id": "game-1",
        "starts_at": "2025-01-15T19:00:00-05:00",
        "home": {"name": "Boston Celtics"},
        "away": {"name": "New York Knicks"},
    }
    book = {
        "provider": "DraftKings",
        "home_ml_close": -150,
        "away_ml_close": 130,
        "captured_at": "2025-01-15T18:55:00-05:00",
    }

    snapshot = DunkApiMapper().map_to_moneyline_snapshot(game, book)

    assert snapshot is not None
    assert snapshot.game_id == "game-1"
    assert snapshot.sportsbook == "DraftKings"
    assert snapshot.home_moneyline == -150
    assert snapshot.away_moneyline == 130
    assert snapshot.observed_at.isoformat() == "2025-01-15T23:55:00+00:00"


def test_skips_book_without_capture_time():
    game = {
        "game_id": "game-1",
        "starts_at": "2025-01-15T19:00:00Z",
        "home": {"name": "Boston Celtics"},
        "away": {"name": "New York Knicks"},
    }
    book = {
        "provider": "DraftKings",
        "home_ml_close": -150,
        "away_ml_close": 130,
        "captured_at": None,
    }

    assert DunkApiMapper().map_to_moneyline_snapshot(game, book) is None


def test_skips_capture_time_after_tipoff():
    game = {
        "game_id": "game-1",
        "starts_at": "2025-01-15T19:00:00Z",
        "home": {"name": "Boston Celtics"},
        "away": {"name": "New York Knicks"},
    }
    book = {
        "provider": "DraftKings",
        "home_ml_close": -150,
        "away_ml_close": 130,
        "captured_at": "2025-01-15T19:05:00Z",
    }

    assert DunkApiMapper().map_to_moneyline_snapshot(game, book) is None


def test_maps_requested_sportsbook_from_game():
    game = {
        "game_id": "game-2",
        "starts_at": "2025-01-15T19:00:00-05:00",
        "home": {"name": "Boston Celtics"},
        "away": {"name": "New York Knicks"},
        "books": [
            {
                "provider": "BetMGM",
                "home_ml_close": -145,
                "away_ml_close": 125,
                "captured_at": "2025-01-15T18:55:00-05:00",
            },
            {
                "provider": "DraftKings",
                "home_ml_close": -150,
                "away_ml_close": 130,
                "captured_at": "2025-01-15T18:54:00-05:00",
            },
        ],
    }

    snapshot = DunkApiMapper().map_game_for_sportsbook(game, "draftkings")

    assert snapshot is not None
    assert snapshot.sportsbook == "DraftKings"
    assert snapshot.home_moneyline == -150


def test_returns_none_when_requested_sportsbook_is_missing():
    game = {
        "game_id": "game-2",
        "starts_at": "2025-01-15T19:00:00-05:00",
        "home": {"name": "Boston Celtics"},
        "away": {"name": "New York Knicks"},
        "books": [
            {
                "provider": "BetMGM",
                "home_ml_close": -145,
                "away_ml_close": 125,
                "captured_at": "2025-01-15T18:55:00-05:00",
            },
        ],
    }

    assert DunkApiMapper().map_game_for_sportsbook(game, "DraftKings") is None

def test_maps_multiple_games_for_sportsbook():
    games = [
        {
            "game_id": "game-1",
            "starts_at": "2025-01-15T19:00:00-05:00",
            "home": {"name": "Boston Celtics"},
            "away": {"name": "New York Knicks"},
            "books": [
                {
                    "provider": "DraftKings",
                    "home_ml_close": -150,
                    "away_ml_close": 130,
                    "captured_at": "2025-01-15T18:54:00-05:00",
                }
            ],
        },
        {
            "game_id": "game-2",
            "starts_at": "2025-01-15T19:00:00-05:00",
            "home": {"name": "Boston Celtics"},
            "away": {"name": "New York Knicks"},
            "books": [
                {
                    "provider": "DraftKings",
                    "home_ml_close": -155,
                    "away_ml_close": 135,
                    "captured_at": "2025-01-15T18:54:00-05:00",
                }
            ],
        },
    ]

    snapshots = DunkApiMapper().map_games_for_sportsbook(games, "DraftKings")

    assert len(snapshots) == 2
    assert snapshots[0].sportsbook == "DraftKings"
    assert snapshots[0].home_moneyline == -150
    assert snapshots[0].away_moneyline == 130

    assert snapshots[1].sportsbook == "DraftKings"
    assert snapshots[1].home_moneyline == -155
    assert snapshots[1].away_moneyline == 135


def test_maps_valid_games_and_skips_invalid_games():
    games = [
        {
            "game_id": "game-1",
            "starts_at": "2025-01-15T19:00:00-05:00",
            "home": {"name": "Boston Celtics"},
            "away": {"name": "New York Knicks"},
            "books": [
                {
                    "provider": "DraftKings",
                    "home_ml_close": -150,
                    "away_ml_close": 130,
                    "captured_at": "2025-01-15T18:54:00-05:00",
                }
            ],
        },
        {
            "game_id": "game-2",
            "starts_at": "2025-01-15T19:00:00-05:00",
            "home": {"name": "Boston Celtics"},
            "away": {"name": "New York Knicks"},
            "books": [
                {
                    "provider": "DraftKings",
                    "home_ml_close": -145,
                    "away_ml_close": 125,
                    "captured_at": "2025-01-15T19:05:00-05:00",
                }
            ],
        },
    ]

    snapshots = DunkApiMapper().map_games_for_sportsbook(games, "DraftKings")

    assert len(snapshots) == 1
    assert snapshots[0].game_id == "game-1"


def test_maps_dunkapi_response_for_sportsbook():
    mapper = DunkApiMapper()
    response = {
        "data": {
            "games": [
                {
                    "game_id": "game-1",
                    "starts_at": "2025-01-15T19:00:00-05:00",
                    "home": {"name": "Boston Celtics"},
                    "away": {"name": "New York Knicks"},
                    "books": [
                        {
                            "provider": "DraftKings",
                            "home_ml_close": -150,
                            "away_ml_close": 130,
                            "captured_at": "2025-01-15T18:54:00-05:00",
                        }
                    ],
                }
            ]
        }
    }
    snapshots = mapper.map_response_for_sportsbook(
        response,
        "DraftKings",
    )

    assert len(snapshots) == 1
    assert snapshots[0].game_id == "game-1"


def test_returns_empty_list_for_missing_games():
    response = {"data": {}}

    assert DunkApiMapper().map_response_for_sportsbook(
        response,
        "DraftKings",
    ) == []
