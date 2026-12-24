# 🏟️ Fantasy Traders

**NBA moneyline research (with a parallel stock-learning track), built one small and verified step at a time.**

> 🧪 **Current mode: local development and research only.** There are no live market integrations, model-driven recommendations, or order execution paths yet.

## 🚦 At A Glance

| Area | Working today | Status |
| --- | --- | --- |
| Backend | Health endpoint, validated sports and stock quote models, synthetic quote endpoint, DunkAPI client/mapper/date loader, SQLite snapshot store, and 38 passing tests | ✅ Local foundation |
| Dashboard | Header, API health indicator, and synthetic quote card | ✅ Connected locally |
| Frontend checks | ESLint and production build pass | ✅ Verified |
| Market data | Synthetic sample, offline DunkAPI fixtures, mocked HTTP client, and live one-game/date requests | ✅ Adapter verified |
| Historical NBA data | DunkAPI chosen provisionally; provider-neutral mapping, one-game retrieval, date support, and SQLite caching are implemented | ✅ Data layer |
| Sports models and simulation | Not implemented | 🧭 Planned |
| Live trading and Azure deployment | Not configured | 🔒 Out of scope for now |

## 🧩 How The Pieces Fit

Green nodes are implemented, blue marks the next local milestone, and amber nodes are planned.

```mermaid
flowchart LR
		person["👤 You"] --> web["🖥️ Next.js dashboard<br/>Header + synthetic quote"]
		web -->|"GET /health"| api["⚡ FastAPI<br/>Local endpoints"]
		web -->|"GET /sports/quotes/sample"| api
		api --> health["✅ { status: ok }"]
		api --> quote["🧪 Synthetic quote endpoint<br/>Validated model + UTC"]
		quote -. "Next: NBA data interface (DunkAPI)" .-> history["📚 Historical NBA dataset"]
		api -. "planned" .-> sports["🏟️ Sports research<br/>and simulation"]
		sports --> quant["📊 Probability models<br/>and backtesting"]
		sports --> risk["🛡️ Deterministic<br/>risk checks"]
		ai["✨ AI research aide"] -. "context and explanations" .-> sports
		sports -. "future provider adapter" .-> market["🔌 Market data API"]

		classDef implemented fill:#dcfce7,stroke:#15803d,color:#14532d,stroke-width:1.5px
		classDef next fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a,stroke-width:1.5px
		classDef planned fill:#fef3c7,stroke:#b45309,color:#78350f,stroke-width:1.5px
		class person,web,api,health,quote implemented
		class history next
		class sports,quant,risk,ai,market planned
```

## 🎯 Scope And Data Decisions

- **Focus:** NBA regular-season moneyline markets, in research and paper/simulation mode only.
- **Provisional data provider:** DunkAPI. Its terms allow storage, research, model training, and backtesting, but not redistribution of its data (including raw odds). Confirm the current terms before relying on them.
- **No look-ahead bias:** pregame predictions use the latest pre-tip odds snapshot. Closing lines are only a benchmark for evaluation.
- **Timestamps:** stored in UTC, displayed in Eastern time.
- **Stock track:** a parallel learning track starts with a validated `StockQuote` model, then a paper-only adapter (for example Alpaca paper) later. No keys are configured yet.
- **Secrets:** API keys stay out of Git and out of chat; use `.env` locally and `.env.example` as the shareable template.

## 🧰 Technology Choices

| Layer | Choice | Role |
| --- | --- | --- |
| API and quantitative code | Python + FastAPI | Service endpoints, analysis, and future trading logic |
| Web dashboard | Next.js + React + TypeScript | User interface and future portfolio views |
| Styling | Tailwind CSS | Dashboard layout and visual styling |
| Backend tests | pytest + FastAPI test client | Check API behavior locally |
| Hosting | Azure, later | Consider after the local workflow is established |

The current local setup was verified with Python 3.13, Node.js 24, and npm 12. Exact patch versions may differ by machine.

## ▶️ Run Locally

Start each application in its own terminal from the repository root.

### 1. Backend

First-time setup:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

Start the API:

```sh
python -m uvicorn app.main:app --reload --app-dir backend
```

Check [`http://127.0.0.1:8000/health`](http://127.0.0.1:8000/health) for the health response, or open [`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs) for FastAPI's local API documentation.

### 2. Dashboard

```sh
cd frontend
npm ci
npm run dev
```

Open [`http://localhost:3000`](http://localhost:3000). Keep the development server running in that terminal.

### 3. Checks

From the repository root, with `.venv` active:

```sh
python -m pytest
```

From `frontend`, run:

```sh
npm run lint
npm run build
```

For a one-game live DunkAPI smoke test, configure `DUNKAPI_API_KEY` in `.env`, then run:

```sh
PYTHONPATH=backend .venv/bin/python backend/app/dunkapi_smoke_test.py
```

This consumes one API call. It does not collect a season or expose the API key in output.

## 🗺️ Build Roadmap

| Milestone | Goal | State |
| --- | --- | --- |
| 1. Local foundation | API health check, test, and dashboard starter | ✅ Complete |
| 2. Local connection | Show backend health in the dashboard | ✅ Complete |
| 3. Dashboard shell | Header and Overview section | ✅ Complete |
| 4. Synthetic quote | Validate a sample quote and display it in the dashboard | ✅ Complete |
| 5. NBA data interface | Provider-neutral models, DunkAPI HTTP client, response mapper, date loader, and SQLite cache | ✅ Complete |
| 6. Sports research | Features, probability estimation, and chronological evaluation | ➡️ Next |
| 7. Simulation | Fees, slippage, and paper positions | 🧭 Planned |
| 8. Risk controls | Explicit limits, duplicate protection, and emergency stop | 🧭 Planned |
| 9. Cloud deployment | Review service choices and costs, then deploy the local app | ⏳ Later |

## 📐 Research Principles

The quantitative model should produce and evaluate probabilities; an LLM may help gather context and explain results, but it must not independently authorize orders.

1. Gather and validate historical sports data and market prices.
2. Engineer features and train against labeled sports outcomes.
3. Use chronological, out-of-sample or walk-forward evaluation; measure calibration as well as predictive accuracy.
4. Compare estimates with executable prices, fees, and slippage.
5. Record hypothetical signals, then evaluate them in simulation before paper trading.
6. Track model versions and promote changes only against documented criteria.

Jane Street's public research can inspire methods such as feature engineering and walk-forward validation. Its financial competition data is not a substitute for sports data, and external code or datasets must be reviewed for license and suitability before use.

## 🛡️ Guardrails

| Mode | What it means | Initial policy |
| --- | --- | --- |
| Research | Analyze data and record hypothetical signals | ✅ Start here |
| Simulation / paper | Test order and portfolio behavior without live funds | ✅ Before any live consideration |
| Live execution | Submit real orders through a provider | 🚫 Not implemented; keep disabled |

Any future execution flow must pass deterministic risk checks, use separate engine budgets, prevent duplicate orders, enforce position and loss limits, and support an emergency stop. Verify platform access, jurisdiction, and current requirements independently before considering real-money activity. Never commit API keys, tokens, or account credentials.

## 📁 Repository Map

```text
backend/
	app/main.py                 FastAPI app, health and synthetic quote endpoints
	app/sports_market.py        Sports quote model (UTC-normalized)
	app/stock_market.py         Stock quote model (UTC-normalized)
	app/nba_market.py           NBA moneyline snapshot model
	app/dunkapi_client.py       DunkAPI HTTP request client
	app/dunkapi_mapper.py       DunkAPI response-to-snapshot mapper
	app/dunkapi_smoke_test.py   One-game live DunkAPI verification script
	app/dunkapi_date_loader.py  Load and store all DraftKings snapshots for one date
	app/nba_snapshot_store.py   SQLite persistence for NBA moneyline snapshots
	requirements.txt            Python dependencies
	tests/                      Endpoint, model, mapper, and client tests
frontend/
	app/                    Next.js App Router pages and styles
	AGENTS.md               Next.js guidance for coding agents
	package.json            Frontend scripts and dependencies
docs/
	getting-started.md      Verified local setup and next checkpoint
infrastructure/azure/     Reserved for a later deployment
.github/workflows/        Reserved for CI and deployment workflows
pytest.ini                Root pytest configuration
README.md                 Project overview and local commands
```

The future sports engine, research, risk, and storage modules will be added when each has a clear job and a small testable milestone. A stock engine can follow the same shared architecture later.

## 🤝 Development Style

We keep changes small: understand a task, implement one piece, run its focused check, and only then move on. See the [Getting Started Guide](docs/getting-started.md) for the current local workflow.