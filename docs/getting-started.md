# Getting Started

Fantasy Traders is being built in small, verified steps. Run the commands yourself, pause at each checkpoint, and use Copilot for explanations, debugging, and review. The local dashboard now has a header, an Overview empty state, and a live backend health indicator. The next milestone is to define and test a sports-market quote shape using sample data, without connecting an external provider yet.

## Prerequisites

- Python 3.13 or a compatible newer version
- Node.js 24 or a compatible current LTS version, with npm
- VS Code and this repository open at its root

Azure CLI is not required for local development. Do not create cloud resources or connect trading credentials during these steps.

## Start The Backend

Create the virtual environment and install Python dependencies once:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

Start the API from the repository root:

```sh
python -m uvicorn app.main:app --reload --app-dir backend
```

Verify `http://127.0.0.1:8000/health` returns `{"status":"ok"}`. The server stays active in this terminal; use a second terminal for the frontend or tests.

## Start The Dashboard

In a second terminal, install the locked dependencies once (and again only if `package-lock.json` changes):

```sh
cd frontend
npm ci
```

Start the dashboard:

```sh
npm run dev
```

Open `http://localhost:3000`. With the backend running, the page should show `API status: online`; if the backend is stopped, it should show `offline`.

## Verify Changes

With the Python environment active, run tests from the repository root:

```sh
python -m pytest
```

From `frontend`, run the available checks:

```sh
npm run lint
npm run build
```

## Working Agreement

Make one small change at a time. Run the narrowest relevant check, understand the result, and then choose the next change. The next development task is a small, provider-independent sports-market data model with focused tests. The first release stays in research and simulation mode; there is no live order execution. Never commit secrets, API keys, or account credentials.