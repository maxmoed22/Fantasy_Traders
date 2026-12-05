from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .sports_market import SportsMarketQuote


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
