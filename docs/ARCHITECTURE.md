# AtmoPulse Architecture

    Browser (ES6 + WCAG AAA)
       | HTTPS
       v
    FastAPI Edge Middleware Stack
     |-- RequestContextMiddleware  (X-Request-ID, Server-Timing, injected TelemetryStore)
     |-- BodySizeLimitMiddleware   (ASGI Content-Length + chunked stream 413 cap)
     |-- SecurityHeadersMiddleware (HSTS, CSP, Permissions-Policy, COOP, CORP)
     |-- RateLimitMiddleware       (Sliding-window 429 protection)
       |
       v
    Typed Routes (src/routes/) ---> Pure Domain Layer (src/domain/)
       |                               (Zero web/framework imports)
       |---> SQLitePlanRepository (src/repositories/plan_repo.py, zero-PII parameterized audits)
       v
    ActionPlanService (src/services/ai_advisor.py)
     |-- Prompt Guard (injection rules, Unicode stripping, XML fencing)
     |-- BoundedTTLCache (LRU + TTL)
     |-- retry_sync + Gemini 2.5 Flash SDK
     |-- Number Firewall (plausibility gate)
     |-- Deterministic Bilingual Offline Fallback
