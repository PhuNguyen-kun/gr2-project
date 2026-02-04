<template>
  <div class="scoring-page">
    <header class="scoring-page__header">
      <div class="scoring-page__header-inner">
        <div class="scoring-page__logo">AI4IELTS</div>
        <div class="scoring-page__title-group">
          <h1>{{ UI_TEXT.PAGE_TITLE }}</h1>
        </div>
        <div class="scoring-page__header-actions">
          <!-- Placeholder cho future nav / user icon -->
        </div>
      </div>
    </header>

    <div v-if="showTopProgress" class="scoring-page__top-progress">
      <el-progress
        :percentage="topProgress"
        :stroke-width="2"
        :show-text="false"
        striped
        striped-flow
      />
    </div>

    <main
      class="scoring-page__content"
      :class="{
        'scoring-page__content--center': !hasResult && !loading,
      }"
    >
      <section class="scoring-page__left">
        <EssayInputPanel
          :loading="loading"
          @submit="handleSubmit"
          @changeEssay="handleEssayChange"
        />
      </section>

      <transition name="slide-in-right">
        <section v-if="hasResult || loading" class="scoring-page__right">
          <div class="scoring-page__right-header">
            <span class="scoring-page__right-title">Kết quả chấm điểm</span>
            <el-button circle text class="scoring-page__right-close" @click="handleCloseResult">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>

          <template v-if="loading">
            <el-skeleton :rows="6" animated class="scoring-page__skeleton" />
          </template>
          <template v-else-if="scoreData">
            <ScoreSummaryCard :overall-band="scoreData.overall_band" :scores="scoreData.scores" />

            <CriterionFeedbackPanel
              class="mt-16"
              :scores="scoreData.scores"
              :criterion-feedback="scoreData.criterion_feedback"
            />

            <ParagraphUpgradePanel class="mt-16" :paragraphs="scoreData.paragraph_overview" />

            <FeedbackTabs class="mt-16" :feedback="scoreData.feedback" />

            <GrammarErrorList
              v-if="scoreData.grammar_errors && scoreData.grammar_errors.length > 0"
              class="mt-16"
              :errors="scoreData.grammar_errors"
            />
          </template>
        </section>
      </transition>

      <section v-if="!hasResult && !loading" class="scoring-page__right-placeholder">
        <el-empty :description="UI_TEXT.FEEDBACK_EMPTY" :image-size="120" />
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { Close } from '@element-plus/icons-vue';
import { requestScore } from '@/api/scoreApi';
import { ERROR_MESSAGES_VI, UI_TEXT } from '@/constants/messages';
import type { ScoreResponse } from '@/types/score';
import EssayInputPanel from '@/components/scoring/EssayInputPanel.vue';
import ScoreSummaryCard from '@/components/scoring/ScoreSummaryCard.vue';
import CriterionFeedbackPanel from '@/components/scoring/CriterionFeedbackPanel.vue';
import ParagraphUpgradePanel from '@/components/scoring/ParagraphUpgradePanel.vue';
import FeedbackTabs from '@/components/scoring/FeedbackTabs.vue';
import GrammarErrorList from '@/components/scoring/GrammarErrorList.vue';

const loading = ref(false);
const scoreData = ref<ScoreResponse | null>(null);
const essayText = ref('');

const hasResult = computed(() => !!scoreData.value);

const showTopProgress = ref(false);
const topProgress = ref(0);
let topProgressTimer: number | null = null;

function startTopProgress() {
  showTopProgress.value = true;
  topProgress.value = 8;

  if (topProgressTimer !== null) {
    window.clearInterval(topProgressTimer);
  }

  topProgressTimer = window.setInterval(() => {
    if (topProgress.value < 90) {
      topProgress.value += Math.random() * 6 + 2;
      if (topProgress.value > 90) topProgress.value = 90;
    }
  }, 400);
}

function finishTopProgress() {
  if (topProgressTimer !== null) {
    window.clearInterval(topProgressTimer);
    topProgressTimer = null;
  }
  topProgress.value = 100;
  setTimeout(() => {
    showTopProgress.value = false;
    topProgress.value = 0;
  }, 300);
}

async function handleSubmit(payload: {
  essay_text: string;
  topic_text: string;
  topic_id?: number;
}) {
  loading.value = true;
  scoreData.value = null;
  startTopProgress();

  try {
    const response = await requestScore(payload);

    if (!response.success || !response.data) {
      const code = response.error?.message ?? 'UNKNOWN_ERROR';
      const message = ERROR_MESSAGES_VI[code] ?? ERROR_MESSAGES_VI.UNKNOWN_ERROR;
      ElMessage.error(message);
      return;
    }

    scoreData.value = response.data;

    // Scroll to results
    setTimeout(() => {
      const rightSection = document.querySelector('.scoring-page__right');
      if (rightSection) {
        rightSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }, 100);
  } catch (error: any) {
    console.error('Error scoring essay:', error);
    let message = ERROR_MESSAGES_VI.UNKNOWN_ERROR;

    if (error.response?.status === 422) {
      message = ERROR_MESSAGES_VI.VALIDATION_ERROR;
    } else if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
      message = ERROR_MESSAGES_VI.AI_SERVICE_TIMEOUT;
    } else if (error.response?.status >= 500) {
      message = ERROR_MESSAGES_VI.AI_SERVICE_UNAVAILABLE;
    }

    ElMessage.error(message);
  } finally {
    loading.value = false;
    finishTopProgress();
  }
}

function handleEssayChange(text: string) {
  essayText.value = text;
}

function handleCloseResult() {
  scoreData.value = null;
  const container = document.querySelector('.scoring-page');
  if (container) {
    container.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}
</script>

<style scoped lang="scss">
.scoring-page {
  min-height: 100vh;
  background: $bg-gradient;
  padding: 0 0 24px;

  &__header {
    display: flex;
    align-items: center;
    padding: 12px 40px;
    position: sticky;
    top: 0;
    z-index: 10;
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid #ebeef5;
  }

  &__header-inner {
    display: flex;
    align-items: center;
    gap: 24px;
    width: 100%;
    max-width: 1200px;
    margin: 0 auto;
  }

  &__top-progress {
    :deep(.el-progress-bar__inner) {
      background-color: $primary-color;
    }
  }

  &__logo {
    font-weight: 700;
    font-size: 24px;
    color: $primary-color;
    letter-spacing: 1px;
  }

  &__title-group {
    flex: 1;

    h1 {
      font-size: 28px;
      font-weight: 700;
      color: #303133;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: #909399;
    }
  }

  &__content {
    margin: 24px auto 0;
    padding: 0 40px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    align-items: flex-start;
    width: 100%;
  }

  &__content--center {
    display: flex;
    justify-content: center;

    .scoring-page__left {
      max-width: 760px;
      width: 100%;
      margin: 0 auto;
    }
  }

  &__left {
    position: sticky;
    top: 80px;
  }

  &__right {
    display: flex;
    flex-direction: column;
    gap: 24px;
    width: 100%;
  }

  &__right-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }

  &__right-title {
    font-size: 14px;
    font-weight: 600;
    color: #606266;
  }

  &__right-close {
    color: #909399;
  }

  &__right-placeholder {
    display: none;
  }

  &__skeleton {
    border-radius: 16px;
    background: #ffffff;
    padding: 16px;
  }

  &__right--empty {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 400px;
  }

  @media (max-width: 1024px) {
    padding: 0 0 16px;

    &__content {
      padding: 0 16px;
      grid-template-columns: 1fr;
    }

    &__left {
      position: static;
    }
  }
}

.mt-16 {
  margin-top: 16px;
}

.slide-in-right-enter-active,
.slide-in-right-leave-active {
  transition: all 0.25s ease-out;
}

.slide-in-right-enter-from,
.slide-in-right-leave-to {
  opacity: 0;
  transform: translateX(24px);
}
</style>
