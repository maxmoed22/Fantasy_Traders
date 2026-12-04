# Fantasy Traders

An extensible, sports-first research and paper-trading platform. The initial goal is to evaluate sports prediction-market opportunities with quantitative models, explain findings with AI-assisted research, and test strategies safely before considering any live execution.

## Project Status

This repository is at the foundation stage. The directories below are placeholders; the API, models, dashboard, integrations, and Azure deployment have not been implemented yet.

Initial decisions:

- Start with sports markets. Keep the architecture open to a stock and ETF engine later.
- Use Python for market analysis and trading logic, FastAPI for the backend API, and Next.js with TypeScript for the dashboard.
- Use quantitative models for probability estimates and expected value. Use an LLM as a research and explanation aid, not as an autonomous order authority.
- Begin in research and simulation modes. Paper trading is the default for any future execution implementation.
- Plan for Azure serverless hosting, with costs monitored against an approximate $50/month development target. This is a planning target, not a cost guarantee.

## Intended Repository Layout

```text
backend/
	app/
		api/routes/             FastAPI endpoints
		engines/sports/         Sports market data and simulation
		research/
			quantitative/         Probability models, features, validation, backtests
			datasets/             Dataset metadata and local data interfaces
		ai/                     Structured research and explanations
		risk/                   Limits and trade validation
		execution/              Paper execution and scheduling
		storage/                Persistence interfaces and adapters
	tests/
frontend/
	app/                      Next.js routes and pages
	components/               Shared UI components
	features/sports/           Sports research and portfolio views
	lib/                       API client and shared utilities
infrastructure/
	azure/                    Azure deployment configuration
docs/                        Architecture and operational notes
.github/
	workflows/                 CI and deployment workflows
```

The stock engine can be added under `backend/app/engines/stocks/` when the sports workflow is established. Keep provider-specific integrations behind clear interfaces so research and simulation do not depend on live account access.

## Research and Decision Flow

1. Collect and validate historical sports data and market prices.
2. Engineer features and train probability models against labeled sports outcomes.
3. Evaluate with chronological, out-of-sample or walk-forward validation; report calibration and other relevant metrics.
4. Compare model probabilities with executable market prices, accounting for fees and slippage.
5. Record research signals and simulated trades, then paper trade strategies before considering any production execution.
6. Promote model versions only against documented evaluation criteria.

Jane Street's public research and competitions are potential sources of quantitative methods and learning material, not ready-made sports models. Financial-market competition data cannot substitute for labeled sports data. Review licenses before using external code or datasets, and keep third-party projects separate rather than copying whole repositories into this project.

## Safety and Operating Modes

- **Research:** analyze and record hypothetical opportunities; do not submit orders.
- **Paper trading:** simulate order lifecycle and portfolio effects against available market data.
- **Live trading:** out of scope for the initial build. It must remain explicitly disabled until platform access, legal eligibility, risk limits, failure handling, and extended paper-trading results have been independently reviewed.

Any future execution path should pass through deterministic risk checks, have separate budgets per engine, prevent duplicate orders, enforce position and loss limits, and support an emergency stop. Never commit API keys, tokens, or account credentials.

## Getting Started

Start with the [Getting Started Guide](docs/getting-started.md). It begins with a read-only check of your repository and installed tools; we will choose the next step after reviewing those results together.

Do not provision cloud resources or connect real trading credentials as part of the initial setup. Confirm actual service pricing and jurisdiction/platform requirements before enabling paid services or any real-money activity.