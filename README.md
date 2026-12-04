# 🏟️ Fantasy Traders

**Sports-market research, built one small and verified step at a time.**

> 🧪 **Current mode: local development and research only.** There are no live market integrations, model-driven recommendations, or order execution paths yet.

## 🚦 At A Glance

| Area | Working today | Status |
| --- | --- | --- |
| Backend | FastAPI `GET /health` endpoint and two passing tests | ✅ Foundation |
| Dashboard | Header, API health indicator, and Overview empty state | ✅ Connected locally |
| Frontend checks | ESLint and production build pass | ✅ Verified |
| Sports data model | Define a typed market quote and test it with sample data | ➡️ Next milestone |
| Sports data, models, and simulation | Not implemented | 🧭 Planned |
| Live trading and Azure deployment | Not configured | 🔒 Out of scope for now |

## 🧩 How The Pieces Fit

Green nodes are implemented, blue marks the next local milestone, and amber nodes are planned.

```mermaid
flowchart LR
		person["👤 You"] --> web["🖥️ Next.js dashboard<br/>Header + Overview"]
		web -->|"GET /health"| api["⚡ FastAPI<br/>GET /health"]
		api --> health["✅ { status: ok }"]
		health -. "Next: define typed sports data" .-> contract["📄 Sports market quote<br/>and fixture tests"]
		api -. "planned" .-> sports["🏟️ Sports research<br/>and simulation"]
		sports --> quant["📊 Probability models<br/>and backtesting"]
		sports --> risk["🛡️ Deterministic<br/>risk checks"]
		ai["✨ AI research aide"] -. "context and explanations" .-> sports
		sports -. "future provider adapter" .-> market["🔌 Market data API"]

		classDef implemented fill:#dcfce7,stroke:#15803d,color:#14532d,stroke-width:1.5px
		classDef next fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a,stroke-width:1.5px
		classDef planned fill:#fef3c7,stroke:#b45309,color:#78350f,stroke-width:1.5px
		class person,web,api,health implemented
		class contract next
		class sports,quant,risk,ai,market planned
```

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

## 🗺️ Build Roadmap

| Milestone | Goal | State |
| --- | --- | --- |
| 1. Local foundation | API health check, test, and dashboard starter | ✅ Complete |
| 2. Local connection | Show backend health in the dashboard | ✅ Complete |
| 3. Dashboard shell | Remove starter content; add header and an honest Overview empty state | ✅ Complete |
| 4. Sports data model | Define a normalized quote shape and test it with sample data | ➡️ Next |
| 5. Sports research | Historical data, features, probability estimation, and evaluation | 🧭 Planned |
| 6. Simulation | Fees, slippage, and paper positions | 🧭 Planned |
| 7. Risk controls | Explicit limits, duplicate protection, and emergency stop | 🧭 Planned |
| 8. Cloud deployment | Review service choices and costs, then deploy the local app | ⏳ Later |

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
	app/main.py             FastAPI app and health endpoint
	requirements.txt        Python dependencies
	tests/test_main.py      Health endpoint test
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