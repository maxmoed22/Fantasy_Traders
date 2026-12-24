import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .nba_market import NbaMoneylineSnapshot


DATABASE_PATH = Path(__file__).parent / "nba_snapshots.db"


def _initialize_database() -> None:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS nba_moneyline_snapshots (
            game_id TEXT NOT NULL,
            sportsbook TEXT NOT NULL,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            tip_off_at TEXT NOT NULL,
            observed_at TEXT NOT NULL,
            home_moneyline INTEGER NOT NULL,
            away_moneyline INTEGER NOT NULL,
            home_score INTEGER,
            away_score INTEGER,
            winner TEXT,
            PRIMARY KEY (game_id, sportsbook, observed_at)
        )
        """
    )

    cursor.execute("PRAGMA table_info(nba_moneyline_snapshots)")
    existing_columns = {row[1] for row in cursor.fetchall()}

    if "home_score" not in existing_columns:
        cursor.execute(
            "ALTER TABLE nba_moneyline_snapshots ADD COLUMN home_score INTEGER"
        )
    if "away_score" not in existing_columns:
        cursor.execute(
            "ALTER TABLE nba_moneyline_snapshots ADD COLUMN away_score INTEGER"
        )
    if "winner" not in existing_columns:
        cursor.execute(
            "ALTER TABLE nba_moneyline_snapshots ADD COLUMN winner TEXT"
        )

    conn.commit()
    conn.close()


_initialize_database()


def _to_iso_utc(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("snapshot datetime must include a timezone")
    return value.astimezone(timezone.utc).isoformat()


def _snapshot_from_row(row: sqlite3.Row) -> NbaMoneylineSnapshot:
    return NbaMoneylineSnapshot(
        game_id=row["game_id"],
        home_team=row["home_team"],
        away_team=row["away_team"],
        sportsbook=row["sportsbook"],
        tip_off_at=datetime.fromisoformat(row["tip_off_at"]),
        observed_at=datetime.fromisoformat(row["observed_at"]),
        home_moneyline=row["home_moneyline"],
        away_moneyline=row["away_moneyline"],
        home_score=row["home_score"],
        away_score=row["away_score"],
        winner=row["winner"],
    )


def get_snapshot(
    game_id: str,
    sportsbook: str,
) -> NbaMoneylineSnapshot | None:
        _initialize_database()
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * "
            "FROM nba_moneyline_snapshots "
            "WHERE game_id = ? AND sportsbook = ? "
            "ORDER BY observed_at DESC LIMIT 1",
            (game_id, sportsbook)
        )
        row = cursor.fetchone()
        conn.close()
        if row is None:
            return None
        return _snapshot_from_row(row)

def list_snapshots() -> list[NbaMoneylineSnapshot]:
    _initialize_database()
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
         "SELECT *"
         "FROM nba_moneyline_snapshots")
    rows = cursor.fetchall()
    conn.close()
    return [_snapshot_from_row(row) for row in rows]


def save_snapshot(snapshot: NbaMoneylineSnapshot) -> None:
    _initialize_database()
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT OR REPLACE INTO nba_moneyline_snapshots (game_id, sportsbook, home_team, away_team, tip_off_at, observed_at, home_moneyline, away_moneyline, home_score, away_score, winner) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            snapshot.game_id,
            snapshot.sportsbook,
            snapshot.home_team,
            snapshot.away_team,
            _to_iso_utc(snapshot.tip_off_at),
            _to_iso_utc(snapshot.observed_at),
            snapshot.home_moneyline,
            snapshot.away_moneyline,
            snapshot.home_score,
            snapshot.away_score,
            snapshot.winner,
        ),
    )
    conn.commit()
    conn.close()