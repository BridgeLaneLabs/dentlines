# Dent Lines

A full-screen line board for paintless dent repair (PDR): it turns a phone or tablet into a reflection board, so a tech can read a dent in the lines. Idea by Scott; built by Bridge Lane Labs.

The site is two things in one: the landing page at `/` and the line board itself at `/app/` (plain HTML, no server code).

**Production:** https://dentlines.bridgelanelabs.com · **UAT:** https://uat-dentlines.bridgelanelabs.com (login required)

## Run it locally

Needs only [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
docker compose up --build -d
```

Open **http://localhost:8102**. Health check: `/health` → `{"status":"ok"}`. Stop: `docker compose down`.

In VS Code, everything is under **Ctrl+Shift+P → Tasks: Run Task** (Local, Review, Ship, UAT, Prod).

## Share a work-in-progress link

**Review: start session** (VS Code task) or `.\review.ps1`: a temporary public link to your local copy. Edits in `site/` show on refresh. **Review: end session** closes it.

## How it ships

Local → pull request → UAT (customer signs off) → **Promote to production**. Full process: [`docs/WORKFLOW.md`](docs/WORKFLOW.md).

| Path | What |
|---|---|
| `site/index.html` | The landing page (`/`) |
| `site/app/` | The line board (`/app/`): one HTML file, manifest and icon |
| `app/main.py` | FastAPI: serves `site/` and `/health`; adds the Local/UAT banner to the landing page |
| `Dockerfile` | Python 3.12 slim, non-root, built-in health check |
| `compose.yaml` | Local run (bound to 127.0.0.1) |
| `compose.review.yaml`, `review.ps1`, `review.sh` | Review sessions with a quick-tunnel link |
| `compose.prod.yaml`, `.env.example` | What the servers run: the GitHub-built image + its Cloudflare Tunnel |
| `.github/workflows/` | CI (build check, publish image) and Promote to production |
| `.vscode/tasks.json` | The workflow as VS Code tasks |
| `CLAUDE.md`, `docs/HANDOFF.md` | Notes for Claude: how we work, and where things stand |


Planned: wrap the board with Capacitor for the App Store and Google Play.
