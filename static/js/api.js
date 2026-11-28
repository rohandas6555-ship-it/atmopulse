// @ts-check
const REQUEST_TIMEOUT_MS = 12000;

/**
 * Execute a bounded JSON HTTP request with AbortController timeout.
 * @param {string} url
 * @param {RequestInit} [options]
 * @returns {Promise<Record<string, unknown>>}
 */
async function requestJson(url, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      ...options,
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

/** @param {string} city @param {string} microZone */
export function fetchAirQuality(city, microZone) {
  const q = new URLSearchParams({ city, micro_zone: microZone });
  return requestJson(`/api/air-quality?${q.toString()}`);
}

/** @param {Record<string, unknown>} payload */
export function fetchActionPlan(payload) {
  return requestJson("/api/action-plan", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

/** @param {Record<string, unknown>} payload */
export function fetchExposure(payload) {
  return requestJson("/api/exposure", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

/** @param {string[]} swaps */
export function fetchImpact(swaps) {
  return requestJson("/api/impact", {
    method: "POST",
    body: JSON.stringify({ swaps }),
  });
}
