# Problem Statement Alignment

Urban residents in Indian metros face severe diurnal air pollution spikes (thermal inversion) yet most tools only display a static AQI number without actionable guidance.

## How AtmoPulse Solves This
1. **Hyper-Local Diurnal Modeling:** Models 24-hour smog curves across Indian cities and micro-zones (arterial roads, industrial belts, residential areas, green buffers) to pinpoint safer natural ventilation windows.
2. **Quantified Daily Exposure:** Compares commute modes by inhaled PM2.5 dose and calculates exact room CADR requirements.
3. **Personalized, Budget-Tiered AI Plans:** Uses Google Gemini 2.5 Flash (`POST /api/action-plan`) to generate localized routines, Zero-Cost / Low-Cost DIY / Home Setup indoor air hacks, and sustainable lifestyle swaps tailored to household vulnerability.
4. **Inclusive Bilingual Access:** Full English and Hindi (Devanagari) interface and AI guidance with WCAG AAA accessibility.
5. **Trustworthy & Resilient AI:** Prompt-injection fencing, numeric hallucination firewall, zero-PII SQLite audit trail (`GET /api/history`), and deterministic offline fallback.
