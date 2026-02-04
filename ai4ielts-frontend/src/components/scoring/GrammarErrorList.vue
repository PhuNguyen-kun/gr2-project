<template>
  <el-card class="grammar-error-list" shadow="never">
    <template #header>
      <h3 class="grammar-error-list__title">
        {{ UI_TEXT.GRAMMAR_ERRORS_TITLE }}
      </h3>
    </template>

    <div v-if="errors && errors.length > 0" class="grammar-error-list__content">
      <el-timeline>
        <el-timeline-item
          v-for="(error, idx) in errors"
          :key="idx"
          :timestamp="error.category || 'Lỗi ngữ pháp'"
          placement="top"
          type="danger"
        >
          <div class="grammar-error-list__error">
            <div class="error-message">
              <el-icon><WarningFilled /></el-icon>
              <span>{{ error.message }}</span>
            </div>
            <div v-if="error.sentence" class="error-sentence">
              <strong>Câu:</strong> {{ error.sentence }}
            </div>
            <div
              v-if="error.suggestion || (error.replacements && error.replacements.length > 0)"
              class="error-suggestion"
            >
              <strong>Gợi ý:</strong>
              <span v-if="error.suggestion">{{ error.suggestion }}</span>
              <span v-else-if="error.replacements && error.replacements.length > 0">
                {{ error.replacements.join(', ') }}
              </span>
            </div>
          </div>
        </el-timeline-item>
      </el-timeline>
    </div>
    <el-empty v-else :description="UI_TEXT.GRAMMAR_ERRORS_EMPTY" :image-size="80" />
  </el-card>
</template>

<script setup lang="ts">
import { WarningFilled } from '@element-plus/icons-vue';
import { UI_TEXT } from '@/constants/messages';
import type { GrammarError } from '@/types/score';

interface Props {
  errors: GrammarError[];
}

defineProps<Props>();
</script>

<style scoped lang="scss">
.grammar-error-list {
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
  }

  &__error {
    padding: 12px;
    background: #fef0f0;
    border-radius: 8px;
    border-left: 3px solid #f56c6c;
  }

  .error-message {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    font-weight: 600;
    color: #f56c6c;

    .el-icon {
      font-size: 18px;
    }
  }

  .error-sentence,
  .error-suggestion {
    margin-top: 8px;
    font-size: 14px;
    line-height: 1.6;
    color: #606266;

    strong {
      color: #303133;
      margin-right: 4px;
    }
  }

  .error-suggestion {
    color: #67c23a;
  }

  :deep(.el-timeline-item__timestamp) {
    font-size: 12px;
    color: #909399;
  }
}
</style>
