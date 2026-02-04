/**
 * Composable for scoring functionality
 */

import { ref } from 'vue';
import { ElMessage } from 'element-plus';
import { requestScore } from '@/api/scoreApi';
import { ERROR_MESSAGES_VI } from '@/constants/messages';
import type { ScoreResponse } from '@/types/score';

export function useScore() {
  const loading = ref(false);
  const scoreData = ref<ScoreResponse | null>(null);
  const error = ref<string | null>(null);

  async function scoreEssay(payload: {
    essay_text: string;
    topic_text: string;
    topic_id?: number;
  }) {
    loading.value = true;
    error.value = null;
    scoreData.value = null;

    try {
      const response = await requestScore(payload);

      if (!response.success || !response.data) {
        const code = response.error?.message ?? 'UNKNOWN_ERROR';
        const message = ERROR_MESSAGES_VI[code] ?? ERROR_MESSAGES_VI.UNKNOWN_ERROR;
        error.value = message;
        ElMessage.error(message);
        return;
      }

      scoreData.value = response.data;
      return response.data;
    } catch (err: any) {
      console.error('Error scoring essay:', err);
      let message = ERROR_MESSAGES_VI.UNKNOWN_ERROR;

      if (err.response?.status === 422) {
        message = ERROR_MESSAGES_VI.VALIDATION_ERROR;
      } else if (err.code === 'ECONNABORTED' || err.message?.includes('timeout')) {
        message = ERROR_MESSAGES_VI.AI_SERVICE_TIMEOUT;
      } else if (err.response?.status >= 500) {
        message = ERROR_MESSAGES_VI.AI_SERVICE_UNAVAILABLE;
      }

      error.value = message;
      ElMessage.error(message);
      throw err;
    } finally {
      loading.value = false;
    }
  }

  function reset() {
    scoreData.value = null;
    error.value = null;
  }

  return {
    loading,
    scoreData,
    error,
    scoreEssay,
    reset,
  };
}
