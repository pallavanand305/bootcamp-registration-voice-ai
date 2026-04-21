# bootcamp-registration-voice-ai

[![CI](https://github.com/pallavanand305/bootcamp-registration-voice-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/pallavanand305/bootcamp-registration-voice-ai/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Pylint](https://img.shields.io/badge/pylint-10.00%2F10-brightgreen.svg)](.pylintrc)
[![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen.svg)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **AI-powered outbound voice calling system** that automates lead engagement and drives registrations for the [NIAT AI Bootcamp](https://www.niatindia.com/ai-bootcamp).

---

## The Problem

NIAT's Career Business Associates (CBAs) manually call outbound leads to drive bootcamp registrations. This approach hits a ceiling fast:

| Pain Point | Impact |
|---|---|
| Limited calling capacity | Hundreds of leads go uncontacted every day |
| Inconsistent outreach quality | Conversion rates vary widely across callers |
| High TAT (lead to first call) | Leads go cold before anyone reaches them |
| No visibility | Zero data on call outcomes or where leads drop off |
| High cost per registration | Operational costs scale linearly with headcount |

---

## The Solution

An **AI Voice Calling System** that replaces manual CBA calls with an intelligent, scalable pipeline:

```
Lead enters pipeline
       |
       v
AI agent dials automatically (< 15 min TAT)
       |
       v
Natural conversation: pitch -> FAQ -> objection handling -> registration push
       |
       v
WhatsApp link sent instantly on interest
       |
       v
Outcome logged -> Analytics dashboard updated
```

---

## About NIAT AI Bootcamp

The [NIAT AI Bootcamp](https://www.niatindia.com/ai-bootcamp) is a **free** weekend program for 12th-grade students learning Artificial Intelligence.

| Highlight | Detail |
|---|---|
| Schedule | Live sessions every Sunday |
| Learning | Hands-on AI project building |
| Mentorship | AI & Data Science industry experts |
| Certifications | Weekly certifications awarded |
| Competitions | Rewards up to Rs 1 lakh |
| Traction | 4,500+ registered · 1,000+ projects · 1,000+ certified |

---

## Project Structure

```
bootcamp-registration-voice-ai/
|
+-- app/
|   +-- main.py                     # FastAPI entry point
|   +-- api/
|   |   +-- routes.py               # REST endpoints: trigger, webhook, analytics
|   +-- voice_agent/                # Core AI agent logic
|   |   +-- agent.py                # Conversation engine (STT -> LLM -> TTS)
|   |   +-- prompts.py              # Sales script + LLM system prompt
|   |   +-- conversation_flow.py    # Stage machine, FAQ & objection maps
|   +-- services/                   # External service integrations
|   |   +-- call_service.py         # Twilio outbound calling + TwiML webhook
|   |   +-- llm_service.py          # OpenAI GPT-4o response generation
|   |   +-- stt_service.py          # Deepgram speech-to-text
|   |   +-- tts_service.py          # ElevenLabs text-to-speech
|   |   +-- notifier.py             # WhatsApp / SMS registration link delivery
|   +-- models/
|   |   +-- lead.py                 # Pydantic models: Lead, CallOutcome, enums
|   +-- utils/
|       +-- logger.py               # Centralised logging
|
+-- analytics/
|   +-- metrics.py                  # Funnel tracker: connect/interest/conversion/CPR
|
+-- data/
|   +-- sample_leads.csv            # 10 sample leads (offline, NAT unpaid, college dost)
|
+-- tests/
|   +-- test_agent.py               # 27 unit tests — all passing
|
+-- docs/
|   +-- architecture.md             # Full system architecture + data flow diagrams
|
+-- .github/
|   +-- workflows/
|       +-- ci.yml                  # GitHub Actions: lint + test on every push
|
+-- run.py                          # Standalone simulation runner (no server needed)
+-- requirements.txt
+-- .env.example                    # All environment variables documented
+-- .pylintrc                       # Pylint config (score: 10.00/10)
+-- .gitignore
+-- README.md
```

---

## System Architecture

```
+------------------------------------------------------------------+
|                         LEAD SOURCES                            |
|   Offline Leads | NAT (Payment Pending) | College Dost Leads    |
+-----------------------------+------------------------------------+
                              |
                              v
+------------------------------------------------------------------+
|              FastAPI Backend  (app/main.py)                     |
|   POST /api/call/trigger    ->  Trigger outbound call           |
|   POST /api/call/webhook    ->  Receive Twilio live events      |
|   GET  /api/analytics/funnel -> Conversion funnel metrics       |
|   GET  /api/analytics/logs   -> Raw call logs + transcripts     |
+-----------------------------+------------------------------------+
                              |
                              v
+------------------------------------------------------------------+
|                  AI VOICE AGENT  (voice_agent/)                 |
|                                                                  |
|   +------------+   +------------+   +------------------+        |
|   | STT Engine |-->| LLM Engine |-->|   TTS Engine     |        |
|   | Deepgram   |   | GPT-4o     |   | ElevenLabs       |        |
|   +------------+   +------------+   +------------------+        |
|                                                                  |
|   Guided by: prompts.py + conversation_flow.py                  |
+-----------------------------+------------------------------------+
                              |
                              v
+------------------------------------------------------------------+
|                     OUTCOME HANDLER                             |
|   INTERESTED     -> WhatsApp registration link sent            |
|   NOT_INTERESTED -> Lead suppressed                            |
|   CALLBACK       -> Follow-up scheduled                        |
|   NO_ANSWER      -> Retry queue (max 3 attempts)               |
+-----------------------------+------------------------------------+
                              |
                              v
+------------------------------------------------------------------+
|                  ANALYTICS LAYER  (analytics/metrics.py)        |
|   Leads Tapped -> Called -> Connected -> Interested -> Registered|
|   Metrics: connect rate, interest rate, conversion rate, CPR    |
+------------------------------------------------------------------+
```

---

## Conversation Flow

```
[CALL CONNECTED]
       |
       v
[GREETING]  -- "Hi, am I speaking with {Name}? This is Priya from NIAT..."
       |
       v
[PITCH]  -- "Free weekend program, real AI projects, expert mentors,
             weekly certs, rewards up to Rs 1 lakh, 4,500+ students..."
       |
       +-- Lead asks question --> [FAQ HANDLER]
       |   "Is it free?"           Answer -> return to flow
       |
       +-- Lead raises objection --> [OBJECTION HANDLER]
       |   "I'm busy on Sundays"    Rebuttal -> return to flow
       |
       v
[REGISTRATION PUSH]  -- "I can send the link on WhatsApp right now. Shall I?"
       |
       +-- YES   -> Send WhatsApp link -> Log: INTERESTED
       +-- MAYBE -> Send link anyway   -> Log: CALLBACK
       +-- NO    -> Polite close       -> Log: NOT_INTERESTED

[CALL END] -> Outcome logged -> Analytics updated
```

---

## Tech Stack

| Layer | Tool / Service | Purpose |
|---|---|---|
| Backend | FastAPI + Uvicorn | REST API + Twilio webhook handler |
| Voice Calling | Twilio Programmable Voice | Outbound PSTN calls |
| Speech-to-Text | Deepgram Nova-2 | Real-time Hindi-English transcription |
| LLM | OpenAI GPT-4o | Dynamic contextual response generation |
| Text-to-Speech | ElevenLabs Multilingual v2 | Natural-sounding voice output |
| Messaging | WhatsApp Business API | Registration link delivery |
| Data Models | Pydantic v2 | Lead and outcome validation |
| Analytics | Custom funnel tracker | Connect rate, conversion rate, CPR |
| CI/CD | GitHub Actions | Lint + test on every push |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/api/call/trigger` | Trigger an outbound AI call for a lead |
| `POST` | `/api/call/webhook` | Twilio webhook — receives live call speech |
| `GET` | `/api/analytics/funnel` | Full conversion funnel metrics |
| `GET` | `/api/analytics/logs` | All call logs with transcripts |

---

## Analytics & Metrics

Funnel tracked by `analytics/metrics.py` — matches the document's success metrics exactly:

```
Leads Tapped -> Successful Calls Done -> Registrations -> Attended
```

| Metric | Description |
|---|---|
| Connect Rate | % of calls where lead picked up |
| Interest Rate | % of connected calls where lead expressed interest |
| Conversion Rate | % of interested leads who completed registration |
| Cost per Registration | Total system cost / total registrations (in INR) |
| Drop-off Stage | Where in the conversation leads disengage |
| Callbacks Scheduled | Leads who asked to be called back |

---

## Success Metrics

| Metric | Current (Manual) | Target (AI System) |
|---|---|---|
| Calls per day | ~50-100 per CBA | 500-1,000+ automated |
| TAT (Lead to First Call) | Hours to days | < 15 minutes |
| Conversion Rate | Baseline | +20-30% improvement |
| Cost per Registration | High (manual labor) | Reduced by ~60% |
| Data Visibility | Low | Full funnel analytics |

---

## Getting Started

### Prerequisites
- Python 3.11+

### Clone & install

```bash
git clone https://github.com/pallavanand305/bootcamp-registration-voice-ai.git
cd bootcamp-registration-voice-ai
pip install -r requirements.txt
```

### Run the simulation (no API keys needed)

```bash
python run.py
```

Calls all 10 sample leads, shows full conversation transcripts, and prints the analytics report.

### Start the FastAPI server

```bash
uvicorn app.main:app --reload
# Interactive API docs at http://localhost:8000/docs
```

### Run tests

```bash
python -m pytest tests/ -v
# 27 tests — all pass
```

### Run linter

```bash
python -m pylint app/ analytics/ run.py --rcfile=.pylintrc
# Score: 10.00/10
```

### Configure for production

```bash
cp .env.example .env
# Fill in your API keys
```

Then uncomment the live packages in `requirements.txt`:

```bash
pip install openai twilio deepgram-sdk elevenlabs
```

Wire up the stubs in:
- `app/services/call_service.py` -> Twilio live calls
- `app/services/llm_service.py` -> OpenAI GPT-4o
- `app/services/stt_service.py` -> Deepgram STT
- `app/services/tts_service.py` -> ElevenLabs TTS
- `app/services/notifier.py` -> WhatsApp Business API

See `docs/architecture.md` for the full system design.

---

## Assumptions

- Leads have valid phone numbers and have opted in to receive calls
- Calling restricted to 10 AM - 7 PM IST (TRAI compliance)
- AI agent escalates to a human CBA if the lead explicitly requests it
- Registration link is a unique, trackable URL per lead for attribution
- Initial rollout targets Hindi + English bilingual conversations
- Max 3 automated call attempts per lead before CBA handoff

---

*Built as part of the NIAT AI Bootcamp Automation Assessment.*
