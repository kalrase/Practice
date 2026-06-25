<template>
  <div class="page result-page">
    <van-nav-bar title="答题结果" left-arrow @click-left="goBack" fixed placeholder />

    <div v-if="loading" class="loading-container">
      <van-loading size="40" />
    </div>

    <template v-else-if="result">
      <div class="result-banner" :class="{ 'is-passed': isPassed }">
        <div class="result-icon">
          <van-icon :name="isPassed ? 'passed' : 'close'" size="64" />
        </div>
        <h2>{{ isPassed ? '恭喜通过' : '未通过' }}</h2>
        <p class="result-subtitle">{{ isPassed ? '继续加油哦！' : '再接再厉！' }}</p>
      </div>

      <div class="score-card">
        <div class="score-main">
          <span class="score-value">{{ result.score }}</span>
          <span class="score-label">分</span>
        </div>
        <div class="score-details">
          <div class="detail-item">
            <span class="detail-value">{{ result.correct_count }}</span>
            <span class="detail-label">答对</span>
          </div>
          <div class="detail-item">
            <span class="detail-value">{{ result.question_count - result.correct_count }}</span>
            <span class="detail-label">答错</span>
          </div>
          <div class="detail-item">
            <span class="detail-value">{{ accuracy }}%</span>
            <span class="detail-label">正确率</span>
          </div>
          <div class="detail-item">
            <span class="detail-value">{{ formatTime(result.duration) }}</span>
            <span class="detail-label">用时</span>
          </div>
        </div>
      </div>

      <div class="result-section">
        <h3 class="section-title">答题详情</h3>
        <div class="answer-summary">
          <div class="summary-item correct">
            <div class="summary-bar" :style="{ width: accuracy + '%' }"></div>
            <span>{{ result.correct_count }}题正确</span>
          </div>
          <div class="summary-item wrong">
            <div class="summary-bar" :style="{ width: (100 - accuracy) + '%' }"></div>
            <span>{{ result.question_count - result.correct_count }}题错误</span>
          </div>
        </div>
      </div>

      <div class="result-section" v-if="result.details && result.details.length > 0">
        <h3 class="section-title">题目回顾</h3>
        <div class="questions-review">
          <div
            v-for="(item, index) in result.details"
            :key="index"
            class="review-item"
            :class="{ 'is-correct': item.is_correct, 'is-wrong': !item.is_correct }"
            @click="toggleExpand(index)"
          >
            <div class="review-header">
              <span class="review-index">{{ index + 1 }}</span>
              <span class="review-title">{{ item.question_content }}</span>
              <van-icon :name="item.is_correct ? 'success' : 'cross'" />
            </div>

            <div v-if="expandedIndex === index" class="review-detail">
              <p><strong>你的答案：</strong>{{ item.user_answer || '未作答' }}</p>
              <p><strong>正确答案：</strong>{{ item.correct_answer }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="result-section">
        <h3 class="section-title">排名信息</h3>
        <div class="ranking-info">
          <p>你的排名：第 <strong>{{ result.rank }}</strong> 名</p>
        </div>
      </div>

      <div class="action-bar safe-area-bottom">
        <van-button type="primary" block round @click="goToRanking">
          查看排名
        </van-button>
        <van-button plain type="primary" block round @click="goHome">
          返回首页
        </van-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useExamStore } from '@/stores/exam'

const router = useRouter()
const route = useRoute()
const examStore = useExamStore()

const loading = ref(true)
const result = ref(null)
const expandedIndex = ref(-1)

const accuracy = computed(() => {
  if (!result.value || !result.value.question_count) return 0
  return Math.round((result.value.correct_count / result.value.question_count) * 100)
})

const isPassed = computed(() => {
  if (!result.value) return false
  return result.value.score >= (result.value.total_score * 0.6)
})

function formatTime(seconds) {
  if (!seconds) return '0秒'
  const minutes = Math.floor(seconds / 60)
  const secs = seconds % 60
  if (minutes === 0) return `${secs}秒`
  return `${minutes}分${secs}秒`
}

function toggleExpand(index) {
  expandedIndex.value = expandedIndex.value === index ? -1 : index
}

async function loadResult() {
  loading.value = true
  try {
    const res = await examStore.fetchResult()
    result.value = res
  } catch (error) {
    console.error('获取结果失败:', error)
  } finally {
    loading.value = false
  }
}

function goToRanking() {
  router.push(`/ranking/${route.params.id}`)
}

function goHome() {
  examStore.clearExam()
  router.push('/')
}

function goBack() {
  goHome()
}

onMounted(() => {
  // 检查是否有答题记录
  if (!examStore.answerId) {
    router.replace('/')
    return
  }
  loadResult()
})
</script>

<style lang="scss" scoped>
.result-page {
  background-color: #f7f8fa;
  padding-bottom: 100px;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.result-banner {
  background: linear-gradient(135deg, #ee0a24 0%, #ff6034 100%);
  padding: 40px 16px;
  text-align: center;
  color: #fff;

  &.is-passed {
    background: linear-gradient(135deg, #07c160 0%, #10b981 100%);
  }

  .result-icon {
    margin-bottom: 12px;
  }

  h2 {
    font-size: 24px;
    font-weight: 600;
    margin-bottom: 8px;
  }

  .result-subtitle {
    font-size: 14px;
    opacity: 0.8;
  }
}

.score-card {
  background: #fff;
  margin: -20px 12px 12px;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);

  .score-main {
    text-align: center;
    margin-bottom: 20px;

    .score-value {
      font-size: 48px;
      font-weight: 600;
      color: #1989fa;
    }

    .score-label {
      font-size: 16px;
      color: #969799;
      margin-left: 4px;
    }
  }

  .score-details {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    text-align: center;
  }

  .detail-item {
    .detail-value {
      display: block;
      font-size: 18px;
      font-weight: 600;
      color: #323233;
    }

    .detail-label {
      display: block;
      font-size: 12px;
      color: #969799;
      margin-top: 4px;
    }
  }
}

.result-section {
  background: #fff;
  margin: 12px;
  border-radius: 12px;
  padding: 16px;

  .section-title {
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 12px;
    color: #323233;
  }
}

.answer-summary {
  display: flex;
  flex-direction: column;
  gap: 8px;

  .summary-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;

    .summary-bar {
      height: 8px;
      border-radius: 4px;
      min-width: 20px;
    }

    &.correct {
      .summary-bar {
        background: #07c160;
      }
      color: #07c160;
    }

    &.wrong {
      .summary-bar {
        background: #ee0a24;
      }
      color: #ee0a24;
    }
  }
}

.questions-review {
  .review-item {
    border: 1px solid #ebedf0;
    border-radius: 8px;
    margin-bottom: 8px;
    overflow: hidden;

    &.is-correct {
      border-color: #07c160;
    }

    &.is-wrong {
      border-color: #ee0a24;
    }

    .review-header {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 12px;
      cursor: pointer;

      .review-index {
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: #f2f3f5;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        color: #646566;
      }

      .review-title {
        flex: 1;
        font-size: 14px;
        color: #323233;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }

    .review-detail {
      padding: 0 12px 12px;
      font-size: 13px;
      color: #646566;
      line-height: 1.8;

      p {
        margin-bottom: 4px;
      }
    }
  }
}

.ranking-info {
  text-align: center;
  padding: 12px;
  font-size: 14px;
  color: #646566;

  strong {
    color: #1989fa;
    font-size: 20px;
  }
}

.action-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  padding: 12px 16px;
  box-shadow: 0 -2px 12px rgba(0, 0, 0, 0.06);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
</style>
