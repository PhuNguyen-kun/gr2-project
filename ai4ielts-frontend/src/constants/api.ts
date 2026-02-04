/**
 * API configuration constants
 */

export const API_BASE_URL =
  import.meta.env.VITE_BACKEND_BASE_URL ?? "http://localhost:8000";

export const API_ENDPOINTS = {
  SCORE: "/api/score",
} as const;
