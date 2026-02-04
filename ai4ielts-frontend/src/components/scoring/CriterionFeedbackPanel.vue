<template>
  <el-card class="criterion-feedback-panel" shadow="never">
    <template #header>
      <div class="criterion-feedback-panel__header">
        <h3>{{ UI_TEXT.CRITERIA_TITLE }}</h3>
        <p class="criterion-feedback-panel__subtitle">
          Giải thích chi tiết cho từng tiêu chí band score.
        </p>
      </div>
    </template>

    <el-tabs v-model="active" type="border-card">
      <el-tab-pane v-for="item in items" :key="item.criterion" :name="item.criterion">
        <template #label>
          <div class="criterion-feedback-panel__tab-label">
            <span class="label">{{ CRITERIA_LABELS[item.criterion] }}</span>
            <span class="band">Band {{ item.band.toFixed(1) }}</span>
          </div>
        </template>

        <div class="criterion-feedback-panel__body">
          <p class="criterion-feedback-panel__criterion-vi">
            {{ CRITERIA_LABELS_VI[item.criterion] }}
          </p>
          <div class="criterion-feedback-panel__summary-row">
            <div class="criterion-feedback-panel__band-chip">
              <span class="band-value">{{ item.band.toFixed(1) }}</span>
              <span class="band-label">Band cho tiêu chí</span>
            </div>
            <p class="criterion-feedback-panel__summary-text">
              {{ item.summary }}
            </p>
          </div>

          <div v-if="item.bullets && item.bullets.length" class="criterion-feedback-panel__bullets">
            <template v-for="(section, sIdx) in parseBulletSections(item.bullets)" :key="sIdx">
              <h4 v-if="section.title" class="criterion-feedback-panel__section-title">
                {{ section.title }}
              </h4>
              <ul class="criterion-feedback-panel__section-list">
                <li
                  v-for="(line, idx) in section.items"
                  :key="`${sIdx}-${idx}`"
                  class="criterion-feedback-panel__section-item"
                >
                  {{ sanitizeBulletLine(line) }}
                </li>
              </ul>
            </template>
          </div>

          <div
            v-if="item.sub_scores && Object.keys(item.sub_scores).length"
            class="criterion-feedback-panel__subs"
          >
            <h4>Sub-scores (internal rubric):</h4>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item
                v-for="(value, key) in item.sub_scores"
                :key="key"
                :label="formatSubScoreLabelEn(key)"
              >
                {{ typeof value === 'number' ? value.toFixed(1) : value }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </el-card>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import {
  CRITERIA_LABELS,
  CRITERIA_LABELS_VI,
  SUB_SCORE_LABELS_EN,
  SUB_SCORE_LABELS_VI,
} from '@/constants/score';
import { UI_TEXT } from '@/constants/messages';
import type { CriterionFeedback, CriterionKey, CriteriaScores } from '@/types/score';

interface Props {
  scores: CriteriaScores;
  criterionFeedback?: CriterionFeedback[];
}

const props = defineProps<Props>();

const fallbackItems = computed<CriterionFeedback[]>(() => {
  return (Object.keys(CRITERIA_LABELS) as CriterionKey[]).map((key) => ({
    criterion: key,
    band: props.scores[key] ?? 0,
    summary: `Band cho tiêu chí ${CRITERIA_LABELS[key]}.`,
    bullets: [],
    sub_scores: undefined,
  }));
});

const items = computed<CriterionFeedback[]>(() => {
  if (props.criterionFeedback && props.criterionFeedback.length) {
    return props.criterionFeedback;
  }
  return fallbackItems.value;
});

const active = ref<CriterionKey>(items.value[0]?.criterion ?? 'task_response');

/** English label for sub-scores table (keep items in English) */
function formatSubScoreLabelEn(key: string): string {
  return (
    SUB_SCORE_LABELS_EN[key] ?? key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Replace raw sub_score keys in bullet text with Vietnamese labels, e.g. (clarity_of_position: 8) → (Rõ ràng quan điểm: 8) */
function sanitizeBulletLine(line: string): string {
  if (!line || typeof line !== 'string') return line;
  let result = line;
  for (const [key, label] of Object.entries(SUB_SCORE_LABELS_VI)) {
    const re = new RegExp(
      `\\(\\s*${key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\s*:\\s*([\\d.]+)\\s*\\)`,
      'g'
    );
    result = result.replace(re, `(${label}: $1)`);
  }
  return result;
}

/** Section title patterns (Vietnamese / English) */
const BULLET_SECTION_PATTERNS = [
  /^Điểm mạnh\s*:?\s*$/i,
  /^Điểm yếu\s*:?\s*$/i,
  /^Điểm cần cải thiện\s*:?\s*$/i,
  /^Strengths\s*:?\s*$/i,
  /^Weaknesses\s*:?\s*$/i,
  /^Areas for improvement\s*:?\s*$/i,
];

function isSectionTitle(line: string): boolean {
  const t = (line || '').trim();
  if (t.length > 60) return false;
  return BULLET_SECTION_PATTERNS.some((re) => re.test(t));
}

interface BulletSection {
  title: string;
  items: string[];
}

/** Parse flat bullets into sections (e.g. Điểm mạnh + items, Điểm yếu + items) */
function parseBulletSections(bullets: string[]): BulletSection[] {
  if (!bullets?.length) return [];
  const sections: BulletSection[] = [];
  let current: BulletSection = { title: '', items: [] };

  for (const line of bullets) {
    const trimmed = (line || '').trim();
    if (!trimmed) continue;
    if (isSectionTitle(trimmed)) {
      if (current.items.length > 0 || current.title) {
        sections.push(current);
      }
      current = { title: trimmed.replace(/:+\s*$/, '').trim(), items: [] };
    } else {
      current.items.push(trimmed);
    }
  }
  if (current.title || current.items.length > 0) {
    sections.push(current);
  }
  if (sections.length === 0) {
    return [{ title: '', items: bullets.map((b) => (b || '').trim()).filter(Boolean) }];
  }
  return sections;
}
</script>

<style scoped lang="scss">
.criterion-feedback-panel {
  border-radius: 16px;
  background: #ffffff;

  &__header {
    h3 {
      margin: 0 0 4px 0;
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }

    .criterion-feedback-panel__subtitle {
      margin: 0;
      font-size: 13px;
      color: #909399;
    }
  }

  &__tab-label {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;

    .label {
      font-size: 13px;
      font-weight: 500;
    }

    .band {
      font-size: 11px;
      color: #909399;
    }
  }

  &__body {
    padding: 16px 4px 4px 4px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  &__criterion-vi {
    margin: 0 0 4px 0;
    font-size: 13px;
    font-weight: 600;
    color: #409eff;
  }

  &__summary-row {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    align-items: center;
  }

  &__band-chip {
    min-width: 120px;
    padding: 10px 14px;
    border-radius: 12px;
    background: #ecf5ff;
    border: 1px solid #d9ecff;
    text-align: center;

    .band-value {
      display: block;
      font-size: 20px;
      font-weight: 700;
      color: #409eff;
      line-height: 1.1;
    }

    .band-label {
      display: block;
      margin-top: 4px;
      font-size: 11px;
      color: #909399;
    }
  }

  &__summary-text {
    margin: 0;
    flex: 1;
    font-size: 14px;
    line-height: 1.6;
    color: #606266;
  }

  &__bullets {
    display: flex;
    flex-direction: column;
    gap: 12px;

    .criterion-feedback-panel__section-title {
      margin: 0;
      font-size: 13px;
      font-weight: 600;
      color: #303133;
    }

    .criterion-feedback-panel__section-list {
      margin: 0;
      padding-left: 20px;

      .criterion-feedback-panel__section-item {
        margin-bottom: 4px;
        font-size: 13px;
        line-height: 1.6;
        color: #606266;
      }
    }
  }

  &__subs {
    h4 {
      margin: 0 0 8px 0;
      font-size: 14px;
      font-weight: 600;
      color: #303133;
    }
  }

  :deep(.el-tabs__content) {
    padding: 16px;
  }
}
</style>
