# System Architecture — NIAT AI Bootcamp Voice Calling System

## Overview

The system automates outbound lead engagement for the NIAT AI Bootcamp using an AI voice agent.
It replaces manual CBA calling with a scalable, data-driven pipeline.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        LEAD SOURCES                             │
│   Offline Leads │ NAT (Payment Pending) │ College Dost Leads    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FastAPI Backend  (app/main.py)                 │
│                                                                 │
│   POST /api/call/trigger   →  Trigger outbound call             │
│   POST /api/call/webhook   →  Receive Twilio events             │
│   GET  /api/analytics/funnel → Conversion metrics               │
│   GET  /api/analytics/logs   → Raw call logs                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AI VOICE AGENT  (voice_agent/)                │
│                                                                 │
│   agent.py            — Orchestrates the call session           │
│   prompts.py          — Sales script + LLM system prompt        │
│   conversation_flow.py— Stage machine, FAQ & objection maps     │
│                                                                 │
│   ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐   │
│   │  STT Engine  │ → │  LLM Engine  │ → │   TTS Engine     │   │
│   │ stt_service  │   │ llm_service  │   │  tts_service     │   │
│   │ (Deepgram)   │   │ (GPT-4o)     │   │ (ElevenLabs)     │   │
│   └──────────────┘   └──────────────┘   └──────────────────┘   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  OUTCOME HANDLER                                │
│                                                                 │
│   INTERESTED     → WhatsApp registration link sent             │
│   NOT_INTERESTED → Lead suppressed                             │
│   CALLBACK       → Follow-up scheduled                         │
│   NO_ANSWER      → Retry queue (max 3 attempts)                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  ANALYTICS LAYER  (analytics/metrics.py)        │
│                                                                 │
│   Funnel: Leads → Called → Connected → Interested → Registered  │
│   Metrics: Connect rate, Interest rate, Conversion rate, CPR    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Conversation State Machine

```
GREETING → PITCH → [FAQ / OBJECTION] → REGISTRATION → CLOSING → ENDED
```

Each stage is handled by `conversation_flow.py`. The agent can loop through
FAQ and objection handling before advancing to the registration push.

---

## Data Flow

1. Lead enters via CSV / CRM / API call to `POST /api/call/trigger`
2. `VoiceAgent` runs the conversation (simulate or live)
3. Outcome is logged to `MetricsTracker`
4. If `INTERESTED` → WhatsApp link sent via `notifier.py`
5. Funnel metrics available at `GET /api/analytics/funnel`

---

## Production Deployment

| Component | Service |
|---|---|
| Hosting | AWS EC2 / Railway / Render |
| Telephony | Twilio Programmable Voice |
| STT | Deepgram Nova-2 (Hindi-English) |
| LLM | OpenAI GPT-4o |
| TTS | ElevenLabs Multilingual v2 |
| Messaging | WhatsApp Business API |
| Database | PostgreSQL (replace in-memory store) |
| Monitoring | Datadog / Sentry |

---

## Calling Rules

- Window: 10:00 AM – 7:00 PM IST (TRAI compliance)
- Max attempts per lead: 3
- Escalate to human CBA if lead explicitly requests it
- All calls recorded and transcribed for QA
