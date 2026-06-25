<template>
  <div class="question-preview">
    <div class="question-header">
      <el-tag :type="typeTagMap[question.type]">{{ typeMap[question.type] || question.type }}</el-tag>
      <el-tag :type="diffTagMap[question.difficulty]">{{ diffMap[question.difficulty] || question.difficulty }}</el-tag>
      <span v-if="question.category" class="category">{{ question.category }}</span>
    </div>

    <div class="question-content">
      <div class="content-text">{{ question.content }}</div>
    </div>

    <!-- 选项（单选/多选） -->
    <div v-if="question.type === 'single' || question.type === 'multiple'" class="options">
      <div
        v-for="opt in options"
        :key="opt.label"
        class="option-item"
        :class="{ 'is-correct': isCorrectOption(opt.label) }"
      >
        <span class="option-label">{{ opt.label }}.</span>
        <span class="option-text">{{ opt.text }}</span>
        <el-icon v-if="isCorrectOption(opt.label)" class="correct-icon"><CircleCheck /></el-icon>
      </div>
    </div>

    <!-- 判断题 -->
    <div v-if="question.type === 'judge'" class="options">
      <div
        class="option-item"
        :class="{ 'is-correct': question.answer === '正确' || question.answer === 'true' || question.answer === 'A' }"
      >
        <span class="option-label">A.</span>
        <span class="option-text">正确</span>
        <el-icon v-if="question.answer === '正确' || question.answer === 'true' || question.answer === 'A'" class="correct-icon"><CircleCheck /></el-icon>
      </div>
      <div
        class="option-item"
        :class="{ 'is-correct': question.answer === '错误' || question.answer === 'false' || question.answer === 'B' }"
      >
        <span class="option-label">B.</span>
        <span class="option-text">错误</span>
        <el-icon v-if="question.answer === '错误' || question.answer === 'false' || question.answer === 'B'" class="correct-icon"><CircleCheck /></el-icon>
      </div>
    </div>

    <!-- 填空题 -->
    <div v-if="question.type === 'fill'" class="fill-answer">
      <div class="answer-label">参考答案：</div>
      <div class="answer-text">{{ question.answer }}</div>
    </div>

    <!-- 解析 -->
    <div v-if="question.analysis" class="analysis">
      <div class="analysis-label">【解析】</div>
      <div class="analysis-text">{{ question.analysis }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  question: {
    type: Object,
    required: true
  }
})

const typeMap = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题' }
const typeTagMap = { single: '', multiple: 'success', judge: 'warning', fill: 'danger' }
const diffMap = { easy: '简单', medium: '中等', hard: '困难' }
const diffTagMap = { easy: 'success', medium: 'warning', hard: 'danger' }

const options = computed(() => {
  const q = props.question
  return [
    { label: 'A', text: q.optionA },
    { label: 'B', text: q.optionB },
    { label: 'C', text: q.optionC },
    { label: 'D', text: q.optionD }
  ].filter(opt => opt.text)
})

const isCorrectOption = (label) => {
  const answer = props.question.answer
  if (!answer) return false
  if (props.question.type === 'multiple') {
    return answer.split(/[,，、]/).includes(label)
  }
  return answer === label
}
</script>

<style scoped>
.question-preview {
  padding: 16px;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.category {
  color: #909399;
  font-size: 14px;
}

.question-content {
  margin-bottom: 16px;
}

.content-text {
  font-size: 16px;
  line-height: 1.8;
  color: #303133;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  transition: all 0.2s;
}

.option-item.is-correct {
  border-color: #67C23A;
  background-color: #f0f9eb;
}

.option-label {
  font-weight: 600;
  color: #409EFF;
}

.option-text {
  flex: 1;
  color: #303133;
}

.correct-icon {
  color: #67C23A;
  font-size: 18px;
}

.fill-answer {
  margin-bottom: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.answer-label {
  font-weight: 600;
  color: #409EFF;
  margin-bottom: 8px;
}

.answer-text {
  color: #303133;
  line-height: 1.6;
}

.analysis {
  padding: 16px;
  background: #fdf6ec;
  border-radius: 8px;
  border-left: 4px solid #E6A23C;
}

.analysis-label {
  font-weight: 600;
  color: #E6A23C;
  margin-bottom: 8px;
}

.analysis-text {
  color: #606266;
  line-height: 1.6;
}
</style>
