# Accessibility (WCAG 2.2 AA / AAA)

AtmoPulse is engineered for universal access without third-party UI frameworks.

## Implemented Controls
- **Color Contrast:** Verified `>= 7.0:1` (WCAG AAA) text contrast across both Light and Dark themes via automated contrast-ratio unit tests.
- **Semantic Landmarks & Headings:** Proper `<header>`, `<main>`, `<section>`, `<label for=...>`, and sequential heading hierarchy in `static/index.html`.
- **Keyboard & Focus Visibility:** Full keyboard operability with high-contrast `:focus-visible { outline: 3px solid currentColor; outline-offset: 2px; }`.
- **Assistive Technology & Dynamic States:** Dynamic canvas `role="img"` + `aria-label`, `aria-busy` async loading indicators, `aria-live` status updates, and `<noscript>` fallback.
- **User Preference Media Queries:** Supports `prefers-reduced-motion`, `prefers-contrast: more`, and Windows High Contrast (`forced-colors: active`).
- **Bilingual Readability:** Clean UTF-8 English and Hindi (Devanagari) switching without mojibake or layout overflow at 200% zoom.

## Verification
- Automated DOM, contrast, media-query, and semantic checks run in CI via `pytest` (`tests/test_a11y_deep.py` and contrast suites) and `npm test`.
