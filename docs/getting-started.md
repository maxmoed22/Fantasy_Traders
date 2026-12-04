# Getting Started

Fantasy Traders is being built in small, verified steps. Run the commands yourself, pause at each checkpoint, and use Copilot for explanations, debugging, and review. The current foundation is working locally; the next milestone is connecting the dashboard to the backend health endpoint.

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

In a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. The dashboard and API currently run independently; connecting them is the next development milestone.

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

Make one small change at a time. Run the narrowest relevant check, understand the result, and then choose the next change. The first release stays in research and simulation mode; there is no live order execution. Never commit secrets, API keys, or account credentials.