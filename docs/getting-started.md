# Getting Started

We'll build Fantasy Traders one small, verified step at a time. You should run the commands and make the implementation changes; use Copilot for explanations, debugging, and reviewing your work. Don't move to a later step until the current checkpoint is understood and working.

## Step 1: Inspect Your Environment

This step only reads information. It should not install packages, change files, connect trading accounts, or create cloud resources.

Open the repository folder in VS Code, choose **Terminal > New Terminal**, and confirm the terminal is at the repository root. Run these commands one at a time:

```sh
pwd
git status --short --branch
find . -maxdepth 2 -type f -not -path './.git/*' -not -path './node_modules/*' -not -path './.venv/*' | sort
python3 --version
node --version
npm --version
az version
```

If a command is not recognized or returns an error, keep the output; don't install or fix anything yet. Azure CLI is optional at this stage. Do not run `az login` or share credentials, tokens, account identifiers, or secrets.

### Checkpoint

Share the output of these checks, removing any personal information you don't want to disclose. We will use it to pick compatible Python and Node versions and decide the next single task. If `az version` is unavailable, just say so; Azure setup can wait.

## What Comes Later

We will take these in order, pausing after each working checkpoint:

1. Select and document compatible local Python and Node versions.
2. Create and run the smallest FastAPI backend, then add a health check and one test.
3. Initialize the Next.js dashboard and run it locally.
4. Connect the dashboard to the backend and verify the local workflow.
5. Add sports-market research and simulation interfaces before any provider integration.
6. Consider Azure only after the local application works and costs are reviewed.

The first implementation should stay in research or simulation mode. Live trading, API credentials, and paid cloud resources are not part of these initial steps.