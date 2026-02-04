/**
 * API client for scoring endpoint
 */

import axios, { AxiosInstance } from 'axios';
import { API_BASE_URL, API_ENDPOINTS } from '@/constants/api';
import type { ApiScoreResponse } from '@/types/score';

const http: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 90000, // 90 seconds (AI inference + model load can be slow)
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
});

export interface ScoreRequestPayload {
  essay_text: string;
  topic_text: string;
  topic_id?: number;
}

/**
 * Request scoring for an essay
 *
 * @param payload Essay text, topic text, and optional topic ID
 * @returns Promise resolving to API response
 */
export async function requestScore(payload: ScoreRequestPayload): Promise<ApiScoreResponse> {
  const { data } = await http.post<ApiScoreResponse>(API_ENDPOINTS.SCORE, payload);
  return data;
}
