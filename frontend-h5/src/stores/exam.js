import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getExamDetail, getExamList } from '@/api/exam'
import { startExam, submitAnswer, getAnswerResult } from '@/api/answer'

export const useExamStore = defineStore('exam', () => {
  const examList = ref([])
  const currentExam = ref(null)
  const questions = ref([])
  const answers = ref({})
  const currentQuestionIndex = ref(0)
  const result = ref(null)
  const loading = ref(false)
  const answerId = ref(null)  // 答题记录ID
  const examDuration = ref(0)  // 考试时长(分钟)

  const totalQuestions = computed(() => questions.value.length)
  const answeredCount = computed(() => Object.keys(answers.value).length)
  const currentQuestion = computed(() => questions.value[currentQuestionIndex.value])

  async function fetchExamList(params = {}) {
    loading.value = true
    try {
      const queryParams = {
        page: params.page || 1,
        page_size: params.pageSize || 10
      }
      if (params.type) {
        queryParams.type = params.type
      }
      const res = await getExamList(queryParams)
      examList.value = res.items || []
      return res
    } catch (error) {
      console.error('获取试卷列表失败:', error)
      examList.value = []
    } finally {
      loading.value = false
    }
  }

  async function fetchExamDetail(id) {
    loading.value = true
    try {
      const res = await getExamDetail(id)
      currentExam.value = res
      return res
    } catch (error) {
      console.error('获取试卷详情失败:', error)
    } finally {
      loading.value = false
    }
  }

  // 开始答题
  async function handleStartExam(examId, username = null) {
    loading.value = true
    try {
      const data = {}
      if (username) {
        data.username = username
      }
      const res = await startExam(examId, data)
      // 保存答题信息
      answerId.value = res.answer_id
      examDuration.value = res.duration
      questions.value = res.questions || []
      currentExam.value = {
        ...currentExam.value,
        title: res.exam_title,
        duration: res.duration,
        total_score: res.total_score
      }
      // 重置答案
      answers.value = {}
      currentQuestionIndex.value = 0
      return { success: true, data: res }
    } catch (error) {
      console.error('开始答题失败:', error)
      return { success: false, message: error.response?.data?.detail || '开始答题失败' }
    } finally {
      loading.value = false
    }
  }

  function setAnswer(questionId, answer) {
    answers.value[questionId] = answer
  }

  function setCurrentQuestionIndex(index) {
    currentQuestionIndex.value = index
  }

  function resetAnswers() {
    answers.value = {}
    currentQuestionIndex.value = 0
    result.value = null
    answerId.value = null
  }

  // 提交答卷
  async function handleSubmitAnswer() {
    if (!answerId.value) {
      return { success: false, message: '答题记录不存在' }
    }
    loading.value = true
    try {
      const data = {
        answers: answers.value
      }
      const res = await submitAnswer(answerId.value, data)
      result.value = res
      return { success: true, data: res }
    } catch (error) {
      return { success: false, message: error.response?.data?.detail || '提交失败' }
    } finally {
      loading.value = false
    }
  }

  // 获取答题结果
  async function fetchResult() {
    if (!answerId.value) {
      return null
    }
    loading.value = true
    try {
      const res = await getAnswerResult(answerId.value)
      result.value = res
      return res
    } catch (error) {
      console.error('获取结果失败:', error)
      return null
    } finally {
      loading.value = false
    }
  }

  function clearExam() {
    currentExam.value = null
    questions.value = []
    answers.value = {}
    currentQuestionIndex.value = 0
    result.value = null
    answerId.value = null
  }

  return {
    examList,
    currentExam,
    questions,
    answers,
    currentQuestionIndex,
    result,
    loading,
    answerId,
    examDuration,
    totalQuestions,
    answeredCount,
    currentQuestion,
    fetchExamList,
    fetchExamDetail,
    handleStartExam,
    setAnswer,
    setCurrentQuestionIndex,
    resetAnswers,
    handleSubmitAnswer,
    fetchResult,
    clearExam
  }
})
