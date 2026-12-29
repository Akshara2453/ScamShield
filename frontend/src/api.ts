import { AnalyzeResponse, LanguageCode } from "./types";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");
const ANALYZE_TIMEOUT_MS = 65_000;
const TTS_TIMEOUT_MS = 25_000;

export interface AnalyzePayload {
  language: LanguageCode;
  text?: string;
  file?: File | null;
}

export interface AnalyzeCallResult {
  data: AnalyzeResponse;
  clientElapsedMs: number;
}

export interface TTSCallResult {
  audioBlob: Blob;
  serverElapsedMs: number | null;
  clientElapsedMs: number;
}

export async function analyzeSubmission(
  payload: AnalyzePayload
): Promise<AnalyzeCallResult> {
  const formData = new FormData();
  formData.append("language", payload.language);

  if (payload.text && payload.text.trim().length > 0) {
    formData.append("text", payload.text.trim());
  }
  if (payload.file) {
    formData.append("file", payload.file, payload.file.name);
  }

  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), ANALYZE_TIMEOUT_MS);
  const startedAt = performance.now();

  try {
    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: "POST",
      body: formData,
      signal: controller.signal,
    });

    const clientElapsedMs = Math.max(1, Math.round(performance.now() - startedAt));

    if (!response.ok) {
      let detail = `Request failed (HTTP ${response.status}).`;
      try {
        const errBody = (await response.json()) as { detail?: string };
        if (errBody.detail) {
          detail = errBody.detail;
        }
      } catch {
        // Keep generic HTTP error if response is not JSON
      }
      throw new Error(detail);
    }

    const data = (await response.json()) as AnalyzeResponse;
    return { data, clientElapsedMs };
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new Error("The check took too long and timed out. Please try again.");
    }
    throw err;
  } finally {
    window.clearTimeout(timeoutId);
  }
}

export async function synthesizeVoiceSummary(payload: {
  text: string;
  language: LanguageCode;
}): Promise<TTSCallResult> {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), TTS_TIMEOUT_MS);
  const startedAt = performance.now();

  try {
    const response = await fetch(`${API_BASE_URL}/api/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: payload.text,
        language: payload.language,
      }),
      signal: controller.signal,
    });

    const clientElapsedMs = Math.max(1, Math.round(performance.now() - startedAt));

    if (!response.ok) {
      let detail = `Voice request failed (HTTP ${response.status}).`;
      try {
        const errBody = (await response.json()) as { detail?: string };
        if (errBody.detail) {
          detail = errBody.detail;
        }
      } catch {
        // Ignore non-JSON error body
      }
      throw new Error(detail);
    }

    const serverHeader = response.headers.get("X-Response-Time-Ms");
    const parsedServerMs = serverHeader ? Number.parseInt(serverHeader, 10) : NaN;
    const serverElapsedMs = Number.isFinite(parsedServerMs) ? parsedServerMs : null;

    const audioBlob = await response.blob();
    return { audioBlob, serverElapsedMs, clientElapsedMs };
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new Error("Voice generation timed out. Please try again.");
    }
    throw err;
  } finally {
    window.clearTimeout(timeoutId);
  }
}