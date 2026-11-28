# Architecture Decision Records (ADRs)

## ADR-001: Zero-Dependency Vanilla ES6 Frontend
- **Decision:** Build the UI with native ES6 modules and CSS custom properties instead of a heavy SPA framework.
- **Rationale:** Eliminates supply-chain risk, minimizes bundle size for low-bandwidth users, and simplifies WCAG AAA compliance.

## ADR-002: Strict CSP & `/openapi.json` Over Inline Swagger UI
- **Decision:** Enforce `default-src 'self'; script-src 'self'; style-src 'self'` without `'unsafe-inline'` or external CDNs, exposing the OpenAPI 3.1 contract at `/openapi.json`.
- **Rationale:** Prevents XSS and third-party script injection while keeping full machine-readable API documentation available.

## ADR-003: Protocol-Based SQLite Audit Repository
- **Decision:** Abstract persistence behind `PlanRepository` Protocol with a thread-safe, parameterized `SQLitePlanRepository` managed by FastAPI `lifespan`.
- **Rationale:** Keeps domain/service layers decoupled from storage, prevents SQL injection, and records zero-PII plan telemetry without external database overhead.

## ADR-004: Defense-in-Depth GenAI Pipeline
- **Decision:** Wrap Gemini 2.5 Flash calls with prompt-injection scanning, XML input fencing, bounded TTL LRU caching, exponential-backoff retries, a numeric plausibility firewall, and deterministic bilingual fallback.
- **Rationale:** Ensures safe, non-hallucinated, and always-available health guidance even under adversarial input or API outages.
