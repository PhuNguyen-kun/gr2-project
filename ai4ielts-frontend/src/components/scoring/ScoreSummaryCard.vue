<template>
  <el-card class="score-summary-card" shadow="never">
    <div class="score-summary-card__top">
      <div class="score-summary-card__overall">
        <span class="label">{{ UI_TEXT.OVERALL_BAND }}</span>
        <span class="value">{{ overallBand.toFixed(1) }}</span>
        <span class="hint">{{ UI_TEXT.OVERALL_BAND_HINT }}</span>
      </div>
      <div class="score-summary-card__badge">Đánh giá tự động bằng AI</div>
    </div>

    <div class="score-summary-card__divider"></div>

    <div class="score-summary-card__criteria">
      <h3 class="score-summary-card__criteria-title">
        {{ UI_TEXT.CRITERIA_TITLE }}
      </h3>
      <div
        v-for="(label, key) in CRITERIA_LABELS"
        :key="key"
        class="score-summary-card__criteria-row"
      >
        <div class="label">{{ label }}</div>
        <div class="band">{{ scores[key].toFixed(1) }}</div>
        <el-progress
          :percentage="(scores[key] / 9) * 100"
          :show-text="false"
          stroke-linecap="round"
          :stroke-width="10"
          :color="getProgressColor(scores[key])"
        />
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { CRITERIA_LABELS } from '@/constants/score';
import { UI_TEXT } from '@/constants/messages';
import type { CriteriaScores } from '@/types/score';

interface Props {
  overallBand: number;
  scores: CriteriaScores;
}

defineProps<Props>();

function getProgressColor(score: number): string {
  if (score >= 7.5) return '#67c23a'; // Green
  if (score >= 6.5) return '#e6a23c'; // Orange
  if (score >= 5.5) return '#f56c6c'; // Red
  return '#909399'; // Gray
}
</script>

<style scoped lang="scss">
.score-summary-card {
  border-radius: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #ffffff;
  border: none;

  &__top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
  }

  &__overall {
    display: flex;
    flex-direction: column;
    gap: 8px;

    .label {
      font-size: 14px;
      opacity: 0.9;
      font-weight: 500;
    }

    .value {
      font-size: 64px;
      font-weight: 700;
      line-height: 1;
      background: linear-gradient(135deg, #ffffff 0%, #f0f0f0 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .hint {
      font-size: 12px;
      opacity: 0.8;
    }
  }

  &__badge {
    font-size: 12px;
    opacity: 0.85;
    padding: 6px 12px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 12px;
    backdrop-filter: blur(10px);
  }

  &__divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.2);
    margin: 24px 0;
  }

  &__criteria {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 20px;
    backdrop-filter: blur(10px);
  }

  &__criteria-title {
    margin: 0 0 16px 0;
    font-size: 16px;
    font-weight: 600;
    opacity: 0.95;
  }

  &__criteria-row {
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 12px;
    align-items: center;
    margin-bottom: 16px;

    &:last-child {
      margin-bottom: 0;
    }

    .label {
      font-size: 14px;
      opacity: 0.9;
      font-weight: 500;
    }

    .band {
      font-size: 18px;
      font-weight: 700;
      min-width: 50px;
      text-align: right;
    }

    :deep(.el-progress) {
      grid-column: 1 / -1;
      margin-top: 4px;
    }

    :deep(.el-progress-bar__outer) {
      background: rgba(255, 255, 255, 0.2);
    }
  }
}
</style>
