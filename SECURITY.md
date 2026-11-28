# Security Policy — AtmoPulse

## Defense-in-Depth Controls
- **LLM Input Guard (`src/lib/prompt_guard/`):** Scans user notes for prompt-injection, role-hijacking, delimiter escapes, and strips zero-width Unicode before wrapping input in XML fences.
- **LLM Output Firewall (`src/lib/number_firewall.py`):** Rejects hallucinated/implausible AQI or PM2.5 values and falls back deterministically.
- **ASGI Payload Cap (`src/middleware/body_limit.py`):** Enforces strict `413` byte limits on both `Content-Length` headers and chunked streaming requests.
- **HTTP Hardening (`src/config/security_policy.py`):** Sets HSTS (`preload`), strict CSP (`default-src 'self'`, `frame-ancestors 'none'`), `Permissions-Policy`, `COOP`, `CORP`, `X-Frame-Options`, and `nosniff`.
- **Persistence Privacy (`src/repositories/plan_repo.py`):** Uses strictly parameterized SQLite queries and persists only anonymized telemetry (never raw user notes or PII).
- **Rate Limiting & Error Sanitization:** Sliding-window `429` throttling and stack-trace-free `500` JSON responses.

## Reporting a Vulnerability
Please open a private security advisory on GitHub rather than a public issue. Reports are acknowledged within 48 hours.
