<template>
  <div class="page exam-detail-page">
    <van-nav-bar title="试卷详情" left-arrow @click-left="goBack" fixed placeholder />

    <div v-if="loading" class="loading-container">
      <van-loading size="40" />
    </div>

    <template v-else-if="exam">
      <div class="exam-banner">
        <h1>{{ exam.title }}</h1>
        <div class="exam-tags">
          <van-tag type="primary" size="large">{{ exam.question_count }}题</van-tag>
          <van-tag type="success" size="large">{{ exam.duration }}分钟</van-tag>
        </div>
      </div>

      <div class="exam-info-card">
        <div class="info-grid">
          <div class="info-item">
            <span class="info-value">{{ exam.question_count }}</span>
            <span class="info-label">题目数量</span>
          </div>
          <div class="info-item">
            <span class="info-value">{{ exam.duration }}</span>
            <span class="info-label">考试时长(分)</span>
          </div>
        </div>
      </div>

      <div class="exam-section">
        <h3 class="section-title">考试说明</h3>
        <div class="section-content">
          <p>{{ exam.description || '暂无说明' }}</p>
        </div>
      </div>

      <div class="exam-rules">
        <h3 class="section-title">考试规则</h3>
        <ul class="rules-list">
          <li>考试时间为 {{ exam.duration }} 分钟</li>
          <li>答题过程中请勿退出，否则答案将不会保存</li>
          <li>倒计时结束将自动提交答卷</li>
        </ul>
      </div>

      <div class="action-bar safe-area-bottom">
        <van-button
          type="primary"
          block
          round
          size="large"
          @click="handleStartExam"
          :loading="starting"
        >
          开始答题
        </van-button>

        <van-button
          plain
          type="primary"
          block
          round
          size="large"
          @click="goToRanking"
        >
          查看排名
        </van-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useExamStore } from '@/stores/exam'
import { useUserStore } from '@/stores/user'
import { showConfirmDialog, showToast } from 'vant'

const router = useRouter()
const route = useRoute()
const examStore = useExamStore()
const userStore = useUserStore()

const loading = ref(true)
const starting = ref(false)
const exam = ref(null)

async function loadExamDetail() {
  const id = route.params.id
  loading.value = true
  try {
    const res = await examStore.fetchExamDetail(id)
    exam.value = res
  } catch (error) {
    console.error('加载试卷详情失败:', error)
  } finally {
    loading.value = false
  }
}

async function handleStartExam() {
  console.log('点击开始答题')

  // 检查是否需要登录
  if (exam.value.need_login && !userStore.isLoggedIn) {
    try {
      await showConfirmDialog({
        title: '提示',
        message: '该考试需要登录后才能参加，是否去登录？'
      })
      router.push({
        path: '/login',
        query: { redirect: route.fullPath }
      })
    } catch {
      // 用户取消
    }
    return
  }

  try {
    await showConfirmDialog({
      title: '开始答题',
      message: `考试时间 ${exam.value.duration} 分钟，确定开始吗？`
    })

    console.log('用户确认开始答题')
    starting.value = true

    // 调用开始答题API
    const result = await examStore.handleStartExam(route.params.id)
    console.log('开始答题结果:', result)

    if (result.success) {
      router.push(`/exam/${route.params.id}/answer`)
    } else {
      showToast(result.message || '开始答题失败')
    }
  } catch (error) {
    console.log('用户取消或出错:', error)
  } finally {
    starting.value = false
  }
}

function goToRanking() {
  router.push(`/ranking/${route.params.id}`)
}

function goBack() {
  router.back()
}

onMounted(() => {
  loadExamDetail()
})
</script>

<style lang="scss" scoped>
.exam-detail-page {
  background-color: #f7f8fa;
  padding-bottom: 100px;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.exam-banner {
  background: linear-gradient(135deg, #1989fa 0%, #3b82f6 100%);
  padding: 24px 16px;
  color: #fff;

  h1 {
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 12px;
  }

  .exam-tags {
    display: flex;
    gap: 8px;
  }
}

.exam-info-card {
  background: #fff;
  margin: -12px 12px 12px;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);

  .info-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    text-align: center;
  }

  .info-item {
    .info-value {
      display: block;
      font-size: 20px;
      font-weight: 600;
      color: #1989fa;
    }

    .info-label {
      display: block;
      font-size: 12px;
      color: #969799;
      margin-top: 4px;
    }
  }
}

.exam-section,
.exam-rules {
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

  .section-content {
    font-size: 14px;
    color: #646566;
    line-height: 1.6;
  }
}

.rules-list {
  padding-left: 16px;

  li {
    font-size: 13px;
    color: #646566;
    line-height: 2;
    list-style: disc;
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
