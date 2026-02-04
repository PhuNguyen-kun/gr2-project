<template>
  <el-card class="feedback-tabs" shadow="never">
    <template #header>
      <h3 class="feedback-tabs__title">{{ UI_TEXT.FEEDBACK_TITLE }}</h3>
    </template>

    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane :label="UI_TEXT.FEEDBACK_SUGGESTIONS" name="suggestions">
        <div
          v-if="feedback.suggestions && feedback.suggestions.length > 0"
          class="feedback-tabs__content"
        >
          <ul class="feedback-tabs__suggestions-list">
            <li v-for="(suggestion, idx) in feedback.suggestions" :key="idx">
              {{ suggestion }}
            </li>
          </ul>
        </div>
        <el-empty v-else description="Chưa có gợi ý cải thiện" :image-size="80" />
      </el-tab-pane>

      <el-tab-pane :label="UI_TEXT.FEEDBACK_VOCABULARY" name="vocabulary">
        <div
          v-if="feedback.vocabulary && feedback.vocabulary.length > 0"
          class="feedback-tabs__content"
        >
          <div class="feedback-tabs__vocabulary-tags">
            <el-tag
              v-for="(word, idx) in feedback.vocabulary"
              :key="idx"
              type="success"
              size="large"
              effect="plain"
            >
              {{ word }}
            </el-tag>
          </div>
        </div>
        <el-empty v-else description="Chưa có từ vựng gợi ý" :image-size="80" />
      </el-tab-pane>

      <el-tab-pane :label="UI_TEXT.FEEDBACK_GRAMMAR" name="grammar">
        <div
          v-if="feedback.grammar_structures && feedback.grammar_structures.length > 0"
          class="feedback-tabs__content"
        >
          <ul class="feedback-tabs__grammar-list">
            <li v-for="(structure, idx) in feedback.grammar_structures" :key="idx">
              {{ structure }}
            </li>
          </ul>
        </div>
        <el-empty v-else description="Chưa có cấu trúc ngữ pháp gợi ý" :image-size="80" />
      </el-tab-pane>
    </el-tabs>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { UI_TEXT } from '@/constants/messages';
import type { FeedbackData } from '@/types/score';

interface Props {
  feedback: FeedbackData;
}

defineProps<Props>();

const activeTab = ref('suggestions');
</script>

<style scoped lang="scss">
.feedback-tabs {
  border-radius: 16px;
  background: #ffffff;

  &__title {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: #303133;
  }

  &__content {
    padding: 16px 0;
    min-height: 200px;
  }

  &__paragraph {
    margin-bottom: 24px;
    padding: 16px;
    background: #f5f7fa;
    border-radius: 8px;

    &:last-child {
      margin-bottom: 0;
    }
  }

  &__paragraph-header {
    margin-bottom: 12px;
  }

  .paragraph-index {
    font-weight: 600;
    color: #409eff;
    font-size: 14px;
  }

  &__paragraph-summary {
    margin-bottom: 12px;
    line-height: 1.6;
    color: #606266;
  }

  &__strengths,
  &__weaknesses {
    margin-top: 12px;

    h4 {
      margin: 0 0 8px 0;
      font-size: 14px;
      font-weight: 600;
    }

    ul {
      margin: 0;
      padding-left: 20px;

      li {
        margin-bottom: 4px;
        line-height: 1.6;
        color: #606266;
      }
    }
  }

  &__strengths h4 {
    color: #67c23a;
  }

  &__weaknesses h4 {
    color: #e6a23c;
  }

  &__suggestions-list,
  &__grammar-list {
    list-style: none;
    padding: 0;
    margin: 0;

    li {
      padding: 12px;
      margin-bottom: 8px;
      background: #f5f7fa;
      border-radius: 8px;
      border-left: 3px solid #409eff;
      line-height: 1.6;
      color: #606266;

      &:last-child {
        margin-bottom: 0;
      }
    }
  }

  &__vocabulary-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  :deep(.el-tabs__content) {
    padding: 20px;
  }
}
</style>
