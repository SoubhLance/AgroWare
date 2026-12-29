/**
 * Every request goes through the AgroWare backend.
 * Leave VITE_API_BASE_URL empty when /api is served from the same address
 * (Vite dev proxy, Docker). Set it when the backend is hosted elsewhere.
 */
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/+$/, "");

// Longer than the backend's own 75 s limit, so its error message can arrive.
const TIMEOUT_MS = 90_000;

export async function apiFetch<T>(path: string, init: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) });
  } catch (err) {
    if (err instanceof DOMException && err.name === "TimeoutError") {
      throw new Error("The server took too long to respond. Please try again.");
    }
    throw new Error("Unable to reach the server.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : `Server error (${response.status})`);
  }
  return response.json();
}
