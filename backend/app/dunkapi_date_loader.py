import argparse
import datetime as dt
import os
import time
from collections.abc import Iterator

import httpx
from dotenv import load_dotenv

from app.dunkapi_client import DunkApiClient
from app.dunkapi_mapper import DunkApiMapper
from app.nba_market import NbaMoneylineSnapshot
from app.nba_snapshot_store import save_snapshot

COST_PER_DAY = 10
MAX_PAGES_PER_CHUNK = 10
# Below this balance DunkAPI allows only 10 requests a minute.
LOW_CREDITS = 100
LOW_CREDITS_PAUSE_SECONDS = 7.0
RATE_LIMIT_WAIT_SECONDS = 65.0
MAX_RATE_LIMIT_ATTEMPTS = 3


def _fetch_page(client, *args) -> dict:
    attempts = 0
    while True:
        try:
            return client.get_odds_for_date(*args)
        except httpx.HTTPStatusError as error:
            attempts += 1
            if error.response.status_code != 429 or attempts >= MAX_RATE_LIMIT_ATTEMPTS:
                raise
            print(f"Rate limited; waiting {RATE_LIMIT_WAIT_SECONDS:.0f}s.")
            time.sleep(RATE_LIMIT_WAIT_SECONDS)


def _map_and_save(response: dict, sportsbook: str) -> list[NbaMoneylineSnapshot]:
    snapshots = DunkApiMapper().map_response_for_sportsbook(response, sportsbook)
    for snapshot in snapshots:
        save_snapshot(snapshot)
    return snapshots


def load_dunkapi_date(
    client,
    date: str,
    sportsbook: str = "DraftKings",
) -> list[NbaMoneylineSnapshot]:
    return _map_and_save(client.get_odds_for_date(date), sportsbook)


def _chunks(
    start: dt.date,
    end: dt.date,
    chunk_days: int,
) -> Iterator[tuple[dt.date, dt.date]]:
    current = start
    while current <= end:
        last = min(current + dt.timedelta(days=chunk_days - 1), end)
        yield current, last
        current = last + dt.timedelta(days=1)


def load_dunkapi_window(
    client,
    start: dt.date,
    end: dt.date,
    chunk_days: int = 1,
    sportsbook: str = "DraftKings",
    reserve_credits: int = 20,
) -> dict[str, int]:
    summary = {"calls": 0, "games": 0, "saved": 0}
    chunk_cost = COST_PER_DAY * chunk_days

    for first, last in _chunks(start, end, chunk_days):
        before = client.credits_remaining
        if before is not None and before - chunk_cost < reserve_credits:
            print(f"Stopping before {first}: {before} credits left, reserve is {reserve_credits}.")
            break

        end_date = last.isoformat() if last != first else None
        games = saved = 0
        offset = 0

        try:
            for _ in range(MAX_PAGES_PER_CHUNK):
                response = _fetch_page(client, first.isoformat(), end_date, offset)
                summary["calls"] += 1

                data = response.get("data")
                page = data.get("games") if isinstance(data, dict) else None
                games += len(page) if isinstance(page, list) else 0
                saved += len(_map_and_save(response, sportsbook))

                next_offset = data.get("next_offset") if isinstance(data, dict) else None
                if not isinstance(next_offset, int) or next_offset <= offset:
                    break
                offset = next_offset
        except httpx.HTTPError as error:
            print(f"Stopping at {first}: {error}")
            break

        summary["games"] += games
        summary["saved"] += saved
        after = client.credits_remaining
        if before is not None and after is not None:
            chunk_cost = before - after
        print(f"{first}..{last}: games={games} saved={saved} credits_left={after}")

        if after is not None and after < LOW_CREDITS:
            time.sleep(LOW_CREDITS_PAUSE_SECONDS)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Load DunkAPI NBA odds into SQLite.")
    parser.add_argument("start", type=dt.date.fromisoformat)
    parser.add_argument("end", type=dt.date.fromisoformat)
    parser.add_argument("--chunk-days", type=int, default=1)
    parser.add_argument("--reserve", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    days = (args.end - args.start).days + 1
    print(f"{days} days; at {COST_PER_DAY} credits a day the worst case is {days * COST_PER_DAY}.")
    if args.dry_run:
        return

    load_dotenv()
    api_key = os.getenv("DUNKAPI_API_KEY")
    if not api_key:
        raise ValueError("DUNKAPI_API_KEY is not set in the environment")

    summary = load_dunkapi_window(
        DunkApiClient(api_key=api_key),
        args.start,
        args.end,
        chunk_days=args.chunk_days,
        reserve_credits=args.reserve,
    )
    print(summary)


if __name__ == "__main__":
    main()
