# Code Quality & Engineering Standards

AtmoPulse enforces strict micro-modular Clean Architecture across both Python (FastAPI) and vanilla ES6 JavaScript.

## Architectural Budgets
- **Module Size Cap:** Every backend module in `src/` stays compact and single-responsibility (`<= 150` lines), and every frontend ES6 module in `static/js/` stays under 120 lines.
- **Layer Isolation:** `src/domain/` is 100% pure Python + Pydantic models with zero imports from `fastapi`, `starlette`, `sqlite3`, or `google.genai` (verified automatically by `tests/test_conventions_strict.py`).
- **Dependency Inversion:** Persistence uses a `PlanRepository` Protocol (`src/repositories/plan_repo.py`) injected via FastAPI `lifespan` and `app.state`.
- **Strict Contracts:** All API responses use frozen Pydantic `response_model` schemas exposed at `/openapi.json`.

## Automated Quality Gates
- **Python Linting & Complexity:** `ruff check src tests` (rules `E, F, W, I, B, UP, SIM, C901`, McCabe complexity cap `<= 10`) and `ruff format --check src tests`.
- **Static Typing:** `mypy src` with strict type-checking enabled across all modules; `// @ts-check` enabled on all `static/js/*.js` modules.
- **Frontend Hygiene:** `eslint.config.js`, `.prettierrc.json`, and Node-native contract tests (`npm test`) verifying zero `eval`/`innerHTML`/`document.write` sinks.
- **SAST & Governance:** `bandit -r src -ll -q`, GitHub CodeQL (`codeql.yml`), Dependabot (`dependabot.yml`), and pre-commit hooks (`.pre-commit-config.yaml`).
