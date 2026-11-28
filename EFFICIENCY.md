# Performance & Resource Efficiency

AtmoPulse is optimized for low-memory free-tier cloud hosting and instant browser rendering.

## Runtime & Network Efficiency
- **Zero Frontend Runtime Dependencies:** Vanilla ES6 modules + pure CSS deliver minimal payload size with zero bundler overhead or framework hydration cost.
- **Bounded TTL LRU Caching:** `src/lib/cache.py` caches repeated AI action-plan requests in memory with strict capacity bounds and TTL expiration, eliminating redundant LLM latency and token spend.
- **Exponential-Backoff Retries & Offline Fallback:** `src/lib/retry.py` handles transient upstream failures cleanly while deterministic offline fallback guarantees sub-10ms responses when the LLM is unavailable.
- **Observability:** `RequestContextMiddleware` emits `Server-Timing` and `X-Request-ID` headers and tracks live request latency at `GET /api/metrics`.
- **Container Footprint:** Multi-stage `python:3.12-slim` Dockerfile separates build tooling from the minimal non-root runtime image.
