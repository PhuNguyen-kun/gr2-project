<template>
  <el-card class="essay-input-panel" shadow="hover">
    <template #header>
      <div class="essay-input-panel__header">
        <h2>{{ UI_TEXT.FORM_TITLE }}</h2>
        <p>{{ UI_TEXT.FORM_DESCRIPTION }}</p>
      </div>
    </template>

    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-position="top"
      require-asterisk-position="right"
      @submit.prevent="handleSubmit"
    >
      <el-form-item :label="UI_TEXT.TOPIC_LABEL" prop="topic_text">
        <el-input
          v-model="form.topic_text"
          type="textarea"
          :rows="3"
          :placeholder="UI_TEXT.TOPIC_PLACEHOLDER"
          :disabled="loading"
        />
      </el-form-item>

      <el-form-item :label="UI_TEXT.ESSAY_LABEL" prop="essay_text">
        <el-input
          v-model="form.essay_text"
          type="textarea"
          :rows="18"
          :placeholder="UI_TEXT.ESSAY_PLACEHOLDER"
          :disabled="loading"
          @input="handleEssayInput"
        />
        <div class="essay-input-panel__word-count">
          {{ UI_TEXT.WORD_COUNT }}: <strong>{{ wordCount }}</strong>
        </div>
      </el-form-item>

      <div class="essay-input-panel__actions">
        <el-button @click="handleReset" :disabled="loading">
          {{ UI_TEXT.RESET_BUTTON }}
        </el-button>
        <el-button type="primary" @click="handleSubmit" :loading="loading">
          {{ UI_TEXT.SUBMIT_BUTTON }}
        </el-button>
      </div>
    </el-form>
  </el-card>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { ElMessage, FormInstance, FormRules } from 'element-plus';
import { UI_TEXT } from '@/constants/messages';

interface Props {
  loading?: boolean;
}

interface Emits {
  (e: 'submit', payload: { essay_text: string; topic_text: string; topic_id?: number }): void;
  (e: 'changeEssay', text: string): void;
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
});

const emit = defineEmits<Emits>();

const formRef = ref<FormInstance>();
const form = ref({
  topic_text: '',
  essay_text: '',
  topic_id: undefined as number | undefined,
});

const rules: FormRules = {
  topic_text: [
    { required: true, message: 'Vui lòng nhập đề bài', trigger: 'blur' },
    { min: 10, message: 'Đề bài phải có ít nhất 10 ký tự', trigger: 'blur' },
  ],
  essay_text: [
    { required: true, message: 'Vui lòng nhập bài luận', trigger: 'blur' },
    { min: 50, message: 'Bài luận phải có ít nhất 50 ký tự', trigger: 'blur' },
  ],
};

const wordCount = computed(() => {
  const text = form.value.essay_text.trim();
  if (!text) return 0;
  return text.split(/\s+/).filter((word) => word.length > 0).length;
});

function handleEssayInput() {
  emit('changeEssay', form.value.essay_text);
}

function handleSubmit() {
  if (!formRef.value) return;

  formRef.value.validate((valid) => {
    if (valid) {
      emit('submit', {
        essay_text: form.value.essay_text,
        topic_text: form.value.topic_text,
        topic_id: form.value.topic_id,
      });
    } else {
      ElMessage.warning('Vui lòng kiểm tra lại thông tin nhập');
    }
  });
}

function handleReset() {
  form.value = {
    topic_text: '',
    essay_text: '',
    topic_id: undefined,
  };
  formRef.value?.clearValidate();
  emit('changeEssay', '');
}
</script>

<style scoped lang="scss">
.essay-input-panel {
  border-radius: 16px;
  background: #ffffff;

  :deep(.el-form-item__label) {
    font-weight: 600;
  }

  &__header {
    h2 {
      margin: 0 0 8px 0;
      font-size: 20px;
      font-weight: 600;
      color: #303133;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: #909399;
    }
  }

  &__word-count {
    text-align: right;
    margin-top: 8px;
    font-size: 12px;
    color: #909399;

    strong {
      color: #409eff;
      font-weight: 600;
    }
  }

  &__actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 16px;

    :deep(.el-button--primary) {
      background-color: $primary-color;
      border-color: $primary-color;
    }

    :deep(.el-button--primary.is-plain),
    :deep(.el-button--primary.is-text) {
      color: $primary-color;
    }
  }
}
</style>
