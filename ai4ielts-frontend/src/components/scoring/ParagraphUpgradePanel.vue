<template>
  <el-card class="paragraph-upgrade-panel" shadow="never">
    <template #header>
      <div class="paragraph-upgrade-panel__header">
        <h3>Nhận xét bản gốc và gợi ý rewrite</h3>
        <p>So sánh bản gốc và gợi ý rewrite cho từng đoạn.</p>
      </div>
    </template>

    <div v-if="paragraphs && paragraphs.length" class="paragraph-upgrade-panel__list">
      <el-collapse accordion>
        <el-collapse-item v-for="para in paragraphs" :key="para.index" :name="para.index">
          <template #title>
            <div class="paragraph-upgrade-panel__item-header">
              <span class="index-tag">Đoạn {{ para.index + 1 }}</span>
              <div class="criterion-tags">
                <el-tag
                  v-for="crit in CRITERIA_KEYS"
                  :key="crit"
                  size="small"
                  effect="plain"
                  :type="hasCommentsFor(para, crit) ? 'primary' : 'info'"
                >
                  {{ CRITERIA_LABELS[crit] }}
                </el-tag>
              </div>
            </div>
          </template>

          <div class="paragraph-upgrade-panel__item-body">
            <el-row :gutter="16">
              <el-col :xs="24" :md="12">
                <div class="paragraph-upgrade-panel__column">
                  <h4>Bản gốc</h4>
                  <pre class="paragraph-upgrade-panel__text"
                    >{{ para.original_text }}
                  </pre>
                </div>
              </el-col>
              <el-col :xs="24" :md="12">
                <div class="paragraph-upgrade-panel__column">
                  <h4>Gợi ý rewrite</h4>
                  <pre
                    v-if="para.rewrite_suggestion"
                    class="paragraph-upgrade-panel__text paragraph-upgrade-panel__text--rewrite"
                    >{{ para.rewrite_suggestion }}
                  </pre>
                  <div v-else class="paragraph-upgrade-panel__empty-rewrite">
                    Chưa có gợi ý rewrite cho đoạn này.
                  </div>
                </div>
              </el-col>
            </el-row>

            <div class="paragraph-upgrade-panel__comments">
              <h4>Nhận xét bản gốc</h4>
              <div class="paragraph-upgrade-panel__comments-grid">
                <div
                  v-for="crit in CRITERIA_KEYS"
                  :key="crit"
                  class="paragraph-upgrade-panel__comments-column"
                >
                  <h5>{{ CRITERIA_LABELS[crit] }}</h5>
                  <ul v-if="(para.comments_by_criterion?.[crit]?.length ?? 0) > 0">
                    <li v-for="(c, idx) in para.comments_by_criterion[crit]" :key="idx">
                      {{ c }}
                    </li>
                  </ul>
                  <p v-else class="paragraph-upgrade-panel__no-comment">Chưa có nhận xét</p>
                </div>
              </div>
            </div>
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>
    <el-empty
      v-else
      description="Chưa có phân tích theo đoạn. Hãy gửi bài để xem gợi ý rewrite."
      :image-size="80"
    />
  </el-card>
</template>

<script setup lang="ts">
import { CRITERIA_LABELS, CRITERIA_KEYS } from '@/constants/score';
import type { CriterionKey, ParagraphOverview } from '@/types/score';

interface Props {
  paragraphs?: ParagraphOverview[];
}

defineProps<Props>();

function hasCommentsFor(para: ParagraphOverview, crit: CriterionKey): boolean {
  const arr = para.comments_by_criterion?.[crit];
  return Array.isArray(arr) && arr.length > 0;
}
</script>

<style scoped lang="scss">
.paragraph-upgrade-panel {
  border-radius: 16px;
  background: #ffffff;

  &__header {
    h3 {
      margin: 0 0 4px 0;
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }

    p {
      margin: 0;
      font-size: 13px;
      color: #909399;
    }
  }

  &__list {
    padding-top: 8px;
  }

  &__item-header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 16px;

    .index-tag {
      font-weight: 600;
      font-size: 13px;
      color: #409eff;
    }

    .criterion-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
  }

  &__item-body {
    margin-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  &__column {
    h4 {
      margin: 0 0 6px 0;
      font-size: 14px;
      font-weight: 600;
      color: #303133;
    }
  }

  &__text {
    margin: 0;
    padding: 10px 12px;
    border-radius: 8px;
    background: #f5f7fa;
    font-family: 'JetBrains Mono', 'Fira Code', monospace;
    font-size: 13px;
    line-height: 1.6;
    color: #606266;
    white-space: pre-wrap;
    word-wrap: break-word;

    &--rewrite {
      background: #f0f9eb;
      border: 1px solid #e1f3d8;
    }
  }

  &__empty-rewrite {
    padding: 10px 12px;
    border-radius: 8px;
    background: #f5f7fa;
    font-size: 13px;
    color: #909399;
  }

  &__comments {
    h4 {
      margin: 0 0 8px 0;
      font-size: 14px;
      font-weight: 600;
      color: #303133;
    }
  }

  &__comments-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 12px;
  }

  &__comments-column {
    h5 {
      margin: 0 0 6px 0;
      font-size: 13px;
      font-weight: 600;
      color: #409eff;
    }

    ul {
      margin: 0;
      padding-left: 18px;

      li {
        margin-bottom: 4px;
        font-size: 13px;
        line-height: 1.5;
        color: #606266;
      }
    }

    .paragraph-upgrade-panel__no-comment {
      margin: 0;
      font-size: 13px;
      color: #909399;
    }
  }

  :deep(.el-collapse-item__header) {
    padding-left: 4px;
  }

  :deep(.el-collapse-item__content) {
    padding: 12px 4px 4px 4px;
  }
}
</style>
