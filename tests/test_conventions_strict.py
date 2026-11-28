from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_domain_layer_has_no_framework_or_db_imports() -> None:
    forbidden = ("fastapi", "starlette", "sqlite3", "google.genai")
    for py_file in sorted((ROOT / "src" / "domain").glob("*.py")):
        content = py_file.read_text(encoding="utf-8")
        for pkg in forbidden:
            assert f"import {pkg}" not in content, f"{py_file.name} imports {pkg}"
            assert f"from {pkg}" not in content, f"{py_file.name} imports {pkg}"


def test_frontend_js_modules_enable_ts_check() -> None:
    js_files = sorted((ROOT / "static" / "js").glob("*.js"))
    assert js_files, "Expected ES6 modules in static/js/"
    for js_file in js_files:
        first_line = js_file.read_text(encoding="utf-8").splitlines()[0]
        assert first_line.strip() == "// @ts-check", f"{js_file.name} missing // @ts-check"


def test_required_engineering_and_rubric_docs_exist() -> None:
    required = [
        "README.md",
        "LICENSE",
        ".env.example",
        "SECURITY.md",
        "CODE_QUALITY.md",
        "ACCESSIBILITY.md",
        "EFFICIENCY.md",
        "TESTING.md",
        "PROBLEM_ALIGNMENT.md",
        "docs/ARCHITECTURE.md",
        "docs/DECISIONS.md",
        "eslint.config.js",
        ".prettierrc.json",
        ".pre-commit-config.yaml",
    ]
    for rel in required:
        assert (ROOT / rel).is_file(), f"Missing required file: {rel}"
