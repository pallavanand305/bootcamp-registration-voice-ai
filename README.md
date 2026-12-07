# Bootcamp Registration Voice AI

A Python/FastAPI project that simulates an AI outbound calling workflow for bootcamp registration outreach.

## What it does

- Exposes a FastAPI service (`app.main:app`) with:
  - `GET /` health check
  - API routes under `/api` for triggering calls, webhook handling, and analytics
- Includes a standalone simulation runner (`run.py`) that:
  - loads leads from `data/sample_leads.csv`
  - runs a simulated voice-agent conversation pipeline
  - prints transcripts/outcomes and tracks funnel metrics
- Supports simulation mode by default; live Twilio webhook handling code path exists in routes.

## Tech stack

- Python
- FastAPI + Uvicorn
- Pydantic
- Pytest / Pylint (dev/test dependencies listed)

## Project layout

- `app/` – API routes, models, services, voice agent, utilities
- `analytics/` – metrics/funnel tracking
- `data/` – sample leads CSV
- `docs/` – project docs
- `tests/` – tests
- `run.py` – standalone simulation entry point

## Setup

### Prerequisites

- Python 3.x

### Install

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Configure

```bash
copy .env.example .env
```

Set environment variables as needed (for example Twilio credentials for live mode).

## Run

### Run API server

```bash
uvicorn app.main:app --reload
```

### Run simulation (no server required)

```bash
python run.py
```

## Usage example

Trigger a call via API (example payload shape depends on `app.models.lead.Lead`):

```bash
curl -X POST http://localhost:8000/api/call/trigger ^
  -H "Content-Type: application/json" ^
  -d "{\"id\":\"1\",\"name\":\"Test Lead\",\"phone\":\"+910000000000\",\"source\":\"web\",\"status\":\"PENDING\",\"attempt_count\":0}"
```

Get funnel metrics:

```bash
curl http://localhost:8000/api/analytics/funnel
```
