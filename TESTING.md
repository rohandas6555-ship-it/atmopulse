# Testing Strategy & Coverage

AtmoPulse maintains dual-runtime automated verification across backend, security, accessibility, and frontend contracts.

## Test Suites
- **Backend Unit & Integration (`pytest`):** Covers domain smog-curve math, commute dose & CADR calculators, prompt-injection defense, numeric plausibility firewall, SQLite repository persistence, telemetry, and FastAPI routes.
- **Architecture & Convention Tests (`tests/test_conventions_strict.py`):** Enforces domain-layer framework isolation, module size budgets, `@ts-check` headers, and documentation presence.
- **Accessibility Tests (`tests/test_a11y_deep.py` + contrast suites):** Verifies semantic HTML, favicon, `<noscript>`, `forced-colors`, `prefers-contrast`, `:focus-visible`, and WCAG AAA contrast ratios.
- **Frontend Contract Tests (`npm test`):** Zero-dependency Node.js test runner (`tests/frontend/contract.test.mjs`) validating ES6 module hygiene and DOM safety.

## Coverage Gate
- CI enforces `--cov=src --cov-fail-under=99` (currently `99.84%+`) alongside `ruff`, `mypy`, and `bandit`.
