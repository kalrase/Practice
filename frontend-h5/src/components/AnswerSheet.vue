<template>
  <van-popup
    :show="show"
    position="bottom"
    round
    @update:show="$emit('update:show', $event)"
  >
    <div class="answer-sheet">
      <div class="sheet-header">
        <h3>答题卡</h3>
        <div class="sheet-stats">
          <span class="answered">已答 {{ answeredCount }}/{{ total }}</span>
        </div>
      </div>

      <div class="sheet-body">
        <div class="sheet-grid">
          <div
            v-for="(item, index) in questions"
            :key="index"
            class="sheet-item"
            :class="{
              'is-answered': isAnswered(index),
              'is-current': index === currentIndex,
              'is-correct': showResult && isCorrect(index),
              'is-wrong': showResult && !isCorrect(index) && isAnswered(index)
            }"
            @click="onSelect(index)"
          >
            {{ index + 1 }}
          </div>
        </div>

        <div v-if="showResult" class="sheet-legend">
          <div class="legend-item">
            <div class="legend-dot correct"></div>
            <span>正确</span>
          </div>
          <div class="legend-item">
            <div class="legend-dot wrong"></div>
            <span>错误</span>
          </div>
          <div class="legend-item">
            <div class="legend-dot unanswered"></div>
            <span>未答</span>
          </div>
        </div>
      </div>

      <div class="sheet-footer">
        <van-button type="primary" block @click="onSubmit" :loading="loading">
          {{ showResult ? '关闭' : '提交答卷' }}
        </van-button>
      </div>
    </div>
  </van-popup>
</template>

<script setup>
const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  questions: {
    type: Array,
    default: () => []
  },
  answers: {
    type: Object,
    default: () => ({})
  },
  currentIndex: {
    type: Number,
    default: 0
  },
  correctAnswers: {
    type: Object,
    default: () => ({})
  },
  showResult: {
    type: Boolean,
    default: false
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:show', 'select', 'submit'])

const total = computed(() => props.questions.length)

const answeredCount = computed(() => {
  return Object.keys(props.answers).filter(key => {
    const answer = props.answers[key]
    if (Array.isArray(answer)) return answer.length > 0
    return answer !== '' && answer !== null && answer !== undefined
  }).length
})

function isAnswered(index) {
  const question = props.questions[index]
  if (!question) return false
  const answer = props.answers[question.id]
  if (Array.isArray(answer)) return answer.length > 0
  return answer !== '' && answer !== null && answer !== undefined
}

function isCorrect(index) {
  const question = props.questions[index]
  if (!question || !props.correctAnswers[question.id]) return false
  const answer = props.answers[question.id]
  const correct = props.correctAnswers[question.id]
  if (Array.isArray(correct)) {
    return JSON.stringify([...(answer || [])].sort()) === JSON.stringify([...correct].sort())
  }
  return answer === correct
}

function onSelect(index) {
  emit('select', index)
  emit('update:show', false)
}

function onSubmit() {
  if (props.showResult) {
    emit('update:show', false)
  } else {
    emit('submit')
  }
}

import { computed } from 'vue'
</script>

<style lang="scss" scoped>
.answer-sheet {
  padding: 16px;
  max-height: 70vh;
  display: flex;
  flex-direction: column;
}

.sheet-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;

  h3 {
    font-size: 16px;
    font-weight: 600;
  }

  .sheet-stats {
    font-size: 13px;
    color: #969799;
  }
}

.sheet-body {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 16px;
}

.sheet-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 10px;
}

.sheet-item {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  background: #f7f8fa;
  color: #323233;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  margin: 0 auto;

  &.is-answered {
    background: #1989fa;
    color: #fff;
  }

  &.is-current {
    border: 2px solid #1989fa;
  }

  &.is-correct {
    background: #07c160;
    color: #fff;
  }

  &.is-wrong {
    background: #ee0a24;
    color: #fff;
  }
}

.sheet-legend {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 16px;

  .legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #969799;
  }

  .legend-dot {
    width: 12px;
    height: 12px;
    border-radius: 3px;

    &.correct {
      background: #07c160;
    }

    &.wrong {
      background: #ee0a24;
    }

    &.unanswered {
      background: #f7f8fa;
    }
  }
}

.sheet-footer {
  padding-top: 16px;
  border-top: 1px solid #ebedf0;
}
</style>
