// @ts-check
import { fetchActionPlan, fetchAirQuality } from "./api.js";
import { drawSmogCurve } from "./chart.js";
import { announce, qs, setText } from "./dom.js";
import { refreshExposure } from "./exposure.js";
import { applyLanguage, STRINGS } from "./i18n.js";
import { renderActionPlan } from "./render-plan.js";
import { initSimulator } from "./simulator.js";
import { initTheme } from "./theme.js";

let currentLang = "en";

/** Update canvas screen-reader label with live 24-hour AQI bounds. */
function updateChartA11y(canvas, curve) {
  const values = curve.map((pt) => pt.aqi);
  const low = Math.min(...values);
  const high = Math.max(...values);
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", `24-hour AQI curve ranging from ${low} to ${high}.`);
}

async function loadAirQuality() {
  try {
    const city = qs("#city").value;
    const zone = qs("#micro-zone").value;
    const data = await fetchAirQuality(city, zone);
    const band = currentLang === "hi" ? data.band_hi : data.band_en;
    setText("#kpi-aqi", `${data.adjusted_aqi} (${band})`);
    setText("#kpi-pm25", `${data.baseline_pm25} µg/m³`);
    setText("#kpi-window", data.ventilation_window);
    const canvas = qs("#smog-canvas");
    drawSmogCurve(canvas, data.curve_24h);
    updateChartA11y(canvas, data.curve_24h);
    await refreshExposure(city, zone, currentLang);
  } catch (err) {
    const reason = err instanceof Error ? err.message : "network error";
    announce(`Unable to load air quality data (${reason}).`);
  }
}

async function handleGenerate(event) {
  event.preventDefault();
  const form = qs("#plan-form");
  form.setAttribute("aria-busy", "true");
  announce(STRINGS[currentLang].statusLoading);
  try {
    const payload = {
      city: qs("#city").value,
      micro_zone: qs("#micro-zone").value,
      household: qs("#household").value,
      commute: qs("#commute").value,
      home_setup: qs("#home-setup").value,
      language: currentLang,
      custom_note: qs("#custom-note").value,
    };
    const plan = await fetchActionPlan(payload);
    renderActionPlan(plan);
    announce(STRINGS[currentLang].statusReady);
  } catch (err) {
    const reason = err instanceof Error ? err.message : "timeout";
    setText("#plan-summary", `Service temporarily busy (${reason}). Please retry.`);
    announce("Action plan request failed.");
  } finally {
    form.setAttribute("aria-busy", "false");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initTheme("#theme-toggle");
  initSimulator();
  qs("#lang-toggle").addEventListener("click", async () => {
    currentLang = currentLang === "en" ? "hi" : "en";
    applyLanguage(currentLang);
    await loadAirQuality();
  });
  qs("#city").addEventListener("change", loadAirQuality);
  qs("#micro-zone").addEventListener("change", loadAirQuality);
  qs("#recalc-btn").addEventListener("click", loadAirQuality);
  qs("#plan-form").addEventListener("submit", handleGenerate);
  loadAirQuality();
});
