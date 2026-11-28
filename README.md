# AtmoPulse â€” Bilingual Urban Air Quality & Exposure Intelligence

[![CI Status](https://github.com/rohandas6555-ship-it/atmopulse/actions/workflows/ci.yml/badge.svg)](https://github.com/rohandas6555-ship-it/atmopulse/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Gemini 2.5 Flash](https://img.shields.io/badge/GenAI-Gemini%202.5%20Flash-4285F4?logo=google&logoColor=white)
![Coverage 100.00%](https://img.shields.io/badge/Coverage-100.00%25-brightgreen)
![WCAG AAA](https://img.shields.io/badge/Accessibility-WCAG%20AAA-blueviolet)

**Live Demo:** https://atmopulse.onrender.com
**OpenAPI 3.1 Schema:** https://atmopulse.onrender.com/openapi.json

AtmoPulse is a micro-modular, bilingual (**English & Hindi**) urban air quality and exposure intelligence platform. Instead of stopping at static AQI numbers, it combines deterministic smog-curve modeling, commute exposure and room CADR calculators, and a guarded **Google Gemini 2.5 Flash** advisor to generate practical, budget-tiered daily action plans.

---

---

## Chosen Vertical & Problem Scope

- **Chosen Vertical:** Urban Air Quality & Micro-Climate Personal Action Assistant (Environmental Sustainability & Civic Health).
- **Target Persona:** Urban commuters, families with children or seniors, and budget-conscious households across Indian metros navigating daily smog spikes.

## Approach, Logic & How the Solution Works

1. **Context Capture:** The user selects their city, urban micro-zone (`arterial_road`, `industrial`, `residential`, `green_buffer`), household vulnerability profile, commute mode, home setup, and an optional free-text note in English or Hindi.
2. **Deterministic Micro-Climate Modeling (`src/domain/`):** Adjusts baseline city AQI/PM2.5 using micro-zone multipliers, computes a 24-hour thermal inversion smog curve to identify the safest natural ventilation window, ranks commute options by inhaled PM2.5 dose, and calculates room CADR requirements.
3. **Guarded GenAI Reasoning (`src/services/ai_advisor.py`):** Sanitizes and XML-fences the user note (`src/lib/prompt_guard/`), invokes **Google Gemini 2.5 Flash** with exponential-backoff retries (`src/lib/retry.py`) and bounded TTL LRU caching (`src/lib/cache.py`), validates all numbers through `src/lib/number_firewall.py`, and returns a structured bilingual action plan (risk summary, 3 time-slotted routines, 3 budget-tiered IAQ hacks, and 3 sustainable swaps).
4. **Resilient Fallback & Zero-PII Audit:** If the API key is absent or upstream fails, a deterministic bilingual offline engine guarantees uninterrupted guidance. Every generated plan logs anonymized metadata to SQLite (`GET /api/history`).

## Assumptions Made

- **Baseline Air Quality & Diurnal Curves:** City baselines and micro-zone multipliers represent typical urban seasonal profiles for deterministic modeling without requiring paid external sensor keys.
- **Thermal Inversion Model:** Peak particulate trapping is modeled around early morning and late evening hours, with safer dispersion windows typically occurring mid-day.
- **Room CADR Sizing:** Standard residential ceiling height (~2.7-3.0 m) and target Air Changes per Hour (ACH) are assumed when estimating purifier capacity from room area.
- **Privacy & Free-Tier Persistence:** No personal identifiers (name, email, GPS coordinates) are collected or stored; SQLite audit history is ephemeral on free-tier container restarts by design.

---

## Challenge Alignment

| Ref | Brief Requirement | What AtmoPulse Does | Code | Tests |
| --- | --- | --- | --- | --- |
| C1 | GenAI-powered assistant | Google Gemini 2.5 Flash generates structured JSON plans with retry, TTL cache, and deterministic offline fallback | [ai_advisor.py](src/services/ai_advisor.py) | [test_ai_advisor.py](tests/test_ai_advisor.py) |
| C2 | Families & urban residents | Tailors guidance by household profile, commute mode, home setup, and English/Hindi language | [models.py](src/domain/models.py) | [test_api.py](tests/test_api.py) |
| C3 | Severe winter smog & urban air pollution | Models adjusted AQI, PM2.5, AQI band classification, and 24-hour thermal inversion curve | [smog_curve.py](src/domain/smog_curve.py) | [test_domain.py](tests/test_domain.py) |
| C4 | Low-emission daily routines | Identifies safer midday natural ventilation windows and 3 time-slotted daily routines | [fallback_advisor.py](src/services/fallback_advisor.py) | [test_ai_advisor.py](tests/test_ai_advisor.py) |
| C5 | Indoor air quality hacks | Computes room CADR and DIY box-fan sizing alongside Zero-Cost, Low-Cost DIY, and Home Setup hacks | [cadr.py](src/domain/cadr.py) | [test_domain.py](tests/test_domain.py) |
| C6 | Sustainable alternatives | Ranks 5 commute modes by inhaled PM2.5 dose and simulates compounding swap reductions | [commute.py](src/domain/commute.py), [impact.py](src/domain/impact.py) | [test_domain.py](tests/test_domain.py) |
| C7 | Tailored to location & lifestyle | Adjusts city baselines across micro-zones (`arterial_road`, `industrial`, `residential`, `green_buffer`) | [cities.py](src/config/cities.py) | [test_api.py](tests/test_api.py) |
| C8 | Clear direct impact of choices | Outputs weekly/annual CO2 saved, compounded PM2.5 reduction %, and round-trip inhaled PM2.5 dose | [exposure.py](src/routes/exposure.py) | [test_api.py](tests/test_api.py) |

## Architecture Principles (SOLID)

| Principle | Where It Shows in AtmoPulse |
| --- | --- |
| Single Responsibility | Micro-modular `src/` layout (every Python file `<= 130` lines, every ES6 module `<= 105` lines), enforced by [test_conventions.py](tests/test_conventions.py) |
| Open/Closed | Pure domain calculators (`smog_curve.py`, `cadr.py`, `commute.py`, `impact.py`) and city/swap registries extend without modifying route handlers |
| Liskov Substitution | `SQLitePlanRepository` implements the `PlanRepository` Protocol seamlessly across `:memory:` and file-backed storage ([test_repository.py](tests/test_repository.py)) |
| Interface Segregation | Frozen Pydantic `response_model` contracts split across [responses.py](src/domain/responses.py) and [plan_responses.py](src/domain/plan_responses.py) |
| Dependency Inversion | `src/app.py` acts as the composition root injecting `ActionPlanService`, `TelemetryStore`, and `PlanRepository` via FastAPI `lifespan` and `Depends` |

## WCAG 2.2 Accessibility Matrix

| Success Criterion | How AtmoPulse Meets It | Verification |
| --- | --- | --- |
| 1.3.1, 3.3.2 | Semantic `<header>`, `<main>`, `<section>`, explicit `<label for=...>`, and `<noscript>` fallback | [test_a11y_html.py](tests/test_a11y_html.py), [test_a11y_deep.py](tests/test_a11y_deep.py) |
| 1.4.3, 1.4.6 | Verified `>= 7.0:1` (WCAG AAA) contrast ratios across Light and Dark themes | [test_a11y_contrast.py](tests/test_a11y_contrast.py) |
| 1.4.11, 2.4.7 | High-contrast `:focus-visible` outlines, `prefers-contrast: more`, and `forced-colors: active` | [test_a11y_deep.py](tests/test_a11y_deep.py) |
| 2.3.3 | Honours `@media (prefers-reduced-motion: reduce)` | [test_a11y_html.py](tests/test_a11y_html.py) |
| 4.1.2, 4.1.3 | Dynamic canvas `role="img"` + live `aria-label`, `aria-busy` form state, and `aria-live` status updates | [main.js](static/js/main.js), [contract.test.mjs](tests/frontend/contract.test.mjs) |

---

## Key Capabilities

- **Micro-Zone Smog Intelligence:** Models 24-hour diurnal AQI curves and optimal natural ventilation windows across Indian metros and urban micro-zones (traffic corridors, industrial belts, residential areas, green buffers).
- **Commute Dose & Room CADR Calculators:** Ranks commute options by estimated inhaled PM2.5 dose and computes required Clean Air Delivery Rate (CADR) by room size.
- **Guarded Bilingual AI Action Planner:** Uses Google Gemini 2.5 Flash (`google-genai` SDK) to produce structured JSON plansâ€”risk summary, 3 time-slotted routines, 3 budget-tiered IAQ hacks (Zero-Cost, Low-Cost DIY, Home Setup), and 3 sustainable lifestyle swapsâ€”in English and Hindi (Devanagari).
- **Deterministic Offline Resilience:** Bounded TTL LRU caching, exponential-backoff retries (`src/lib/retry.py`), and a deterministic bilingual fallback engine ensure zero downtime even without an external API key or during upstream outages.
- **Zero-PII Audit Persistence:** Thread-safe `SQLitePlanRepository` stores anonymized plan telemetry via strictly parameterized SQL queries, exposed through `GET /api/history`.
- **WCAG AAA Accessible Frontend:** Zero runtime npm dependencies, semantic HTML5 landmarks, dynamic canvas `aria-label`, `aria-busy` async states, `:focus-visible` outlines, `prefers-reduced-motion`, `prefers-contrast`, and verified `>= 7.0:1` contrast ratios across themes.

---

## Architecture

AtmoPulse follows a strict micro-modular Clean Architecture where every backend module stays under 130 lines, every ES6 frontend module stays under 100 lines, and the `src/domain/` layer has zero web or framework imports (enforced by automated architecture tests).

~~~text
Browser (Zero-Dependency ES6 + WCAG AAA)
   | HTTPS
   v
FastAPI Edge Middleware Stack
 |-- RequestContextMiddleware  (X-Request-ID, Server-Timing, DI TelemetryStore)
 |-- BodySizeLimitMiddleware   (Pure ASGI Content-Length + chunked stream 413 cap)
 |-- SecurityHeadersMiddleware (HSTS, CSP, Permissions-Policy, COOP, CORP)
 |-- RateLimitMiddleware       (Sliding-window 429 throttling)
   |
   v
Typed API Routes (src/routes/) ---> Pure Domain Engine (src/domain/)
   |                                  (Smog curves, CADR, commute dose, impact math)
   |---> SQLitePlanRepository (src/repositories/plan_repo.py, Protocol DI)
   v
ActionPlanService (src/services/ai_advisor.py)
 |-- Prompt Guard (injection scanner, Unicode sanitizer, XML fencing)
 |-- BoundedTTLCache (LRU + TTL)
 |-- Exponential-Backoff Retry + Gemini 2.5 Flash SDK
 |-- Number Firewall (plausibility gate against hallucinated AQI/PM2.5)
 |-- Deterministic Bilingual Offline Fallback
~~~

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full layer details.

---

## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health check and status probe |
| `GET` | `/api/metrics` | Live request count, error count, and average latency (`MetricsResponse`) |
| `GET` | `/api/history?limit=10` | Recent anonymized action-plan generation records (`HistoryResponse`, `1 <= limit <= 50`) |
| `GET` | `/api/air-quality` | Adjusted AQI, baseline PM2.5, 24h smog curve, and ventilation window |
| `POST` | `/api/exposure` | Commute exposure ranking and room CADR sizing |
| `POST` | `/api/impact` | Compounding exposure-reduction simulator for lifestyle swaps |
| `POST` | `/api/action-plan` | Guarded bilingual Gemini 2.5 Flash action plan with caching & fallback |

---

## Defense-in-Depth Security

- **Prompt Injection Defense (`src/lib/prompt_guard/`):** Scans free-text user notes for role-hijacking, delimiter escapes, and exfiltration patterns, strips invisible Unicode control characters, and isolates input inside XML fences.
- **Numeric Plausibility Firewall (`src/lib/number_firewall.py`):** Blocks implausible LLM-hallucinated AQI or PM2.5 readings and seamlessly falls back to deterministic guidance.
- **Pure ASGI Payload Cap (`src/middleware/body_limit.py`):** Rejects oversized requests (`413`) whether declared via `Content-Length` or sent via chunked transfer encoding.
- **Strict HTTP Security Headers (`src/config/security_policy.py`):** Enforces HSTS (`max-age=63072000; includeSubDomains; preload`), strict CSP (`default-src 'self'; frame-ancestors 'none'`), `Permissions-Policy`, `COOP`, `CORP`, `X-Frame-Options: DENY`, and `X-Content-Type-Options: nosniff`.
- **Static & Supply-Chain Hygiene:** Zero `eval()` / `innerHTML` / `document.write` sinks, zero third-party frontend packages, non-root multi-stage Docker runtime (`USER appuser`), and continuous **Bandit SAST** scanning in CI.

See [SECURITY.md](SECURITY.md) for the full threat model and vulnerability disclosure policy.

---

## Quick Start

### 1. Local Setup (Python 3.12)

~~~bash
git clone https://github.com/rohandas6555-ship-it/atmopulse.git
cd atmopulse
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux / macOS:      source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.app:app --reload --port 8000
~~~

### 2. Environment Variables

| Variable | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `GEMINI_API_KEY` | Optional | *(empty)* | Google Gemini API key (uses deterministic offline engine if omitted) |
| `ATMOPULSE_DB_PATH` | Optional | `data/atmopulse.db` | SQLite file path for anonymized plan audit history |
| `PYTHON_VERSION` | Render | `3.12.10` | Pinned Python runtime for prebuilt binary wheels |

### 3. Docker (Multi-Stage, Non-Root)

~~~bash
docker build -t atmopulse:latest .
docker run -p 8000:8000 -e GEMINI_API_KEY="your-key" atmopulse:latest
~~~

### 4. Render Deployment

Includes a ready-to-use `render.yaml` Infrastructure-as-Code blueprint (`uvicorn src.app:app --host 0.0.0.0 --port $PORT` with `/api/health` checks).

---

## Quality Gates & Testing

Dual-runtime GitHub Actions CI (`.github/workflows/ci.yml`) runs automatically on every push to `main`:

~~~bash
# Lint & format verification
ruff check src tests
ruff format --check src tests

# Static type checking (45 modules, 0 errors)
mypy src

# SAST security scan (0 issues)
bandit -r src -ll -q

# Backend unit, integration, security & WCAG contrast tests (46/46, 100.00% coverage)
pytest --cov=src --cov-fail-under=99 -v

# Zero-dependency Node.js ES6 frontend contract & hygiene tests (3/3)
npm test
~~~

---

## Project Structure

~~~text
atmopulse/
|-- .github/workflows/ci.yml   # Dual-runtime Python + Node.js CI pipeline
|-- docs/ARCHITECTURE.md       # System & data-flow architecture
|-- src/
|   |-- app.py                 # FastAPI factory, lifespan & middleware wiring
|   |-- config/                # City baselines, limits, settings, security headers
|   |-- domain/                # Pure models, responses, smog curve, CADR, commute math
|   |-- lib/                   # LRU TTL cache, retry, logger, prompt guard, number firewall
|   |-- middleware/            # ASGI body limit, telemetry, rate limit, security headers
|   |-- repositories/          # PlanRepository Protocol & SQLitePlanRepository
|   |-- routes/                # Typed FastAPI endpoints (/api/*)
|   |-- services/              # Gemini client, AI advisor orchestrator, offline fallback
|-- static/                    # Accessible HTML5, WCAG AAA CSS, modular ES6 JS
|-- tests/                     # 40 Pytest suites + Node.js frontend contract tests
|-- Dockerfile                 # Multi-stage non-root container with HEALTHCHECK
|-- render.yaml                # Render deployment blueprint
|-- SECURITY.md                # Security architecture & disclosure policy
~~~
