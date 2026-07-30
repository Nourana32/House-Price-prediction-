import type { PredictionRequest, PredictionResponse } from "../types/prediction";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {}

export async function getLocations(): Promise<string[]> {
  const res = await fetch(`${BASE_URL}/locations`);
  if (!res.ok) {
    throw new ApiError("Couldn't load the list of locations.");
  }
  return res.json();
}

export async function predictPrice(payload: PredictionRequest): Promise<PredictionResponse> {
  const res = await fetch(`${BASE_URL}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    if (res.status === 422) {
      throw new ApiError("Some of the details you entered aren't valid. Check the form and try again.");
    }
    throw new ApiError("The server couldn't produce an estimate. Try again in a moment.");
  }

  return res.json();
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${BASE_URL}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
