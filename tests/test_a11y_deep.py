from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_index_html_accessibility_landmarks_and_fallbacks() -> None:
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    assert 'lang="en"' in html
    assert "<main" in html
    assert "<noscript>" in html
    assert 'rel="icon"' in html
    assert 'role="img"' in html
    assert "aria-label=" in html


def test_css_supports_focus_contrast_and_forced_colors() -> None:
    css_dir = ROOT / "static" / "css"
    combined = "\n".join(p.read_text(encoding="utf-8") for p in sorted(css_dir.glob("*.css")))
    assert ":focus-visible" in combined
    assert "prefers-contrast" in combined
    assert "forced-colors" in combined


def test_static_favicon_and_security_txt_exist() -> None:
    assert (ROOT / "static" / "favicon.svg").is_file()
    sec_txt = (ROOT / "static" / ".well-known" / "security.txt").read_text(encoding="utf-8")
    assert "Policy:" in sec_txt
    assert "Expires:" in sec_txt
