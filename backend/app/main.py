import os
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .dunkapi_client import DunkApiClient
from .dunkapi_nba_provider import DunkApiNbaProvider
from .nba_market import NbaMoneylineSnapshot
from .sports_market import SportsMarketQuote

from .nba_snapshot_store import get_snapshot, save_snapshot

load_dotenv()

RESULT_DELAY = timedelta(hours=3)

app = FastAPI(title="Fantasy Traders API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/sports/quotes/sample", response_model=SportsMarketQuote)
def get_sample_sports_quote() -> SportsMarketQuote:
    return SportsMarketQuote(
        market_id="synthetic-market-001",
        event_name="Synthetic example event (not live market data)",
        outcome="Example outcome",
        price=0.54,
        observed_at=datetime.now(timezone.utc),
    )


@app.get("/nba/moneyline/{game_id}", response_model=NbaMoneylineSnapshot)
def get_nba_moneyline(game_id: str) -> NbaMoneylineSnapshot:
    cached = get_snapshot(game_id, "DraftKings")
    if cached is not None:
        result_due = datetime.now(timezone.utc) > cached.tip_off_at + RESULT_DELAY
        if cached.winner is not None or not result_due:
            return cached

    api_key = os.getenv("DUNKAPI_API_KEY")
    if not api_key:
        if cached is not None:
            return cached
        raise HTTPException(503, "DUNKAPI_API_KEY is not configured")

    client = DunkApiClient(api_key=api_key)
    provider = DunkApiNbaProvider(client)
    try:
        snapshot = provider.get_moneyline_snapshot(game_id)
    except (httpx.HTTPError, ValueError) as error:
        if cached is not None:
            return cached
        raise HTTPException(502, "DunkAPI request failed") from error

    if snapshot is None:
        if cached is not None:
            return cached
        raise HTTPException(404, "Moneyline snapshot not found")

    save_snapshot(snapshot)
    return snapshot

