import os

from dotenv import load_dotenv

from app.dunkapi_client import DunkApiClient
from app.dunkapi_mapper import DunkApiMapper
from app.nba_market import NbaMoneylineSnapshot
from app.nba_snapshot_store import save_snapshot


def load_dunkapi_date(
    client,
    date: str,
    sportsbook: str = "DraftKings",
) -> list[NbaMoneylineSnapshot]:
    response = client.get_odds_for_date(date)
    snapshots = DunkApiMapper().map_response_for_sportsbook(
        response,
        sportsbook,
    )

    for snapshot in snapshots:
        save_snapshot(snapshot)

    return snapshots


def main() -> None:
    load_dotenv()

    api_key = os.getenv("DUNKAPI_API_KEY")
    if not api_key:
        raise ValueError("DUNKAPI_API_KEY is not set in the environment")

    snapshots = load_dunkapi_date(
        DunkApiClient(api_key=api_key),
        "2024-03-16",
    )

    print(f"Loaded {len(snapshots)} DraftKings snapshots")


if __name__ == "__main__":
    main()
