import os

from dotenv import load_dotenv

from app.dunkapi_client import DunkApiClient
from app.dunkapi_mapper import DunkApiMapper


def main() -> None:
    load_dotenv()

    api_key = os.getenv("DUNKAPI_API_KEY")
    if not api_key:
        raise ValueError("DUNKAPI_API_KEY is not set in the environment")

    print("DUNKAPI_API_KEY is set and not empty")

    client = DunkApiClient(api_key=api_key)
    print("DunkApiClient initialized successfully")

    response = client.get_odds(game_id="401585601")

    snapshots = DunkApiMapper().map_response_for_sportsbook(
        response,
        "DraftKings",
    )

    for snapshot in snapshots:
        print(snapshot)


if __name__ == "__main__":
    main()

