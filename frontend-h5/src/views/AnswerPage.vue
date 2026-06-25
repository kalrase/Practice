<template>
  <div class="page answer-page">
    <van-nav-bar
      :title="exam?.title || '答题'"
      left-arrow
      @click-left="onBack"
      fixed
      placeholder
    >
      <template #right>
        <countdown-timer
          ref="timerRef"
          :duration="exam?.duration * 60 || 0"
          :warning-time="60"
          @time-up="onTimeUp"
        />
      </template>
    </van-nav-bar>

    <div v-if="loading" class="loading-container">
      <van-loading size="40" />
    </div>

    <template v-else>
      <div class="question-progress">
        <van-progress
          :percentage="progressPercent"
          :show-pivot="false"
          stroke-width="4"
        />
        <span class="progress-text">{{ currentIndex + 1 }}/{{ totalQuestions }}</span>
      </div>

      <div class="question-wrapper">
        <question-card
          v-if="currentQuestion"
          :key="currentQuestion.id"
          :question="currentQuestion"
          :index="currentIndex"
          :answer="answers[currentQuestion.id]"
          @update:answer="onUpdateAnswer"
        />
      </div>

      <div class="answer-actions">
        <van-button
          plain
          type="primary"
          :disabled="currentIndex === 0"
          @click="prevQuestion"
        >
          上一题
        </van-button>

        <van-button type="primary" @click="showSheet = true">
          答题卡
        </van-button>

        <van-button
          v-if="currentIndex < totalQuestions - 1"
          type="primary"
          @click="nextQuestion"
        >
          下一题
        </van-button>

        <van-button
          v-else
          type="success"
          @click="onSubmit"
          :loading="submitting"
        >
          提交
        </van-button>
      </div>
    </template>

    <answer-sheet
      v-model:show="showSheet"
      :questions="questions"
      :answers="answers"
      :current-index="currentIndex"
      @select="goToQuestion"
      @submit="onSubmit"
      :loading="submitting"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useExamStore } from '@/stores/exam'
import { showConfirmDialog, showToast } from 'vant'
import CountdownTimer from '@/components/CountdownTimer.vue'
import QuestionCard from '@/components/QuestionCard.vue'
import AnswerSheet from '@/components/AnswerSheet.vue'

const router = useRouter()
const route = useRoute()
const examStore = useExamStore()

const loading = ref(true)
const submitting = ref(false)
const showSheet = ref(false)
const timerRef = ref(null)

const exam = computed(() => examStore.currentExam)
const questions = computed(() => examStore.questions)
const answers = computed(() => examStore.answers)
const currentIndex = computed(() => examStore.currentQuestionIndex)
const totalQuestions = computed(() => questions.value.length)
const currentQuestion = computed(() => questions.value[currentIndex.value])

const progressPercent = computed(() => {
  if (totalQuestions.value === 0) return 0
  return Math.round(((currentIndex.value + 1) / totalQuestions.value) * 100)
})

function onUpdateAnswer(answer) {
  if (currentQuestion.value) {
    examStore.setAnswer(currentQuestion.value.id, answer)
  }
}

function prevQuestion() {
  if (currentIndex.value > 0) {
    examStore.setCurrentQuestionIndex(currentIndex.value - 1)
  }
}

function nextQuestion() {
  if (currentIndex.value < totalQuestions.value - 1) {
    examStore.setCurrentQuestionIndex(currentIndex.value + 1)
  }
}

function goToQuestion(index) {
  examStore.setCurrentQuestionIndex(index)
}

function onTimeUp() {
  showToast('考试时间到，自动提交')
  doSubmit()
}

async function onSubmit() {
  const unanswered = totalQuestions.value - examStore.answeredCount
  let message = '确定提交答卷吗？'
  if (unanswered > 0) {
    message = `还有 ${unanswered} 题未作答，确定提交吗？`
  }

  try {
    await showConfirmDialog({
      title: '提交答卷',
      message
    })
    doSubmit()
  } catch {
    // 取消
  }
}

async function doSubmit() {
  submitting.value = true
  try {
    const result = await examStore.handleSubmitAnswer()
    if (result.success) {
      timerRef.value?.stop()
      router.replace(`/result/${route.params.id}`)
    } else {
      showToast(result.message || '提交失败')
    }
  } catch (error) {
    showToast('提交失败')
  } finally {
    submitting.value = false
  }
}

function onBack() {
  showConfirmDialog({
    title: '退出答题',
    message: '退出后答题进度将不会保存，确定退出吗？'
  }).then(() => {
    timerRef.value?.stop()
    router.back()
  }).catch(() => {})
}

onMounted(async () => {
  // 检查是否已经开始了答题
  if (!examStore.answerId) {
    showToast('请先开始答题')
    router.replace(`/exam/${route.params.id}`)
    return
  }
  loading.value = false
})

onUnmounted(() => {
  timerRef.value?.stop()
})
</script>

<style lang="scss" scoped>
.answer-page {
  background-color: #f7f8fa;
  min-height: 100vh;
  padding-bottom: 80px;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.question-progress {
  background: #fff;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  gap: 12px;

  .progress-text {
    font-size: 13px;
    color: #969799;
    white-space: nowrap;
  }
}

.question-wrapper {
  padding: 12px;
}

.answer-actions {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  padding: 12px 16px;
  box-shadow: 0 -2px 12px rgba(0, 0, 0, 0.06);
  display: flex;
  justify-content: space-between;
  gap: 8px;
}
</style>
