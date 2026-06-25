<template>
  <div class="page home-page">
    <van-nav-bar title="在线答题" fixed placeholder />

    <van-tabs v-model:active="activeTab" sticky offset-top="46px">
      <van-tab title="开放考试" name="open" />
      <van-tab title="登录考试" name="login" />
    </van-tabs>

    <div class="exam-list">
      <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
        <van-list
          v-model:loading="loading"
          :finished="finished"
          finished-text="没有更多了"
          @load="onLoad"
        >
          <div
            v-for="exam in examList"
            :key="exam.id"
            class="exam-card"
            @click="goToDetail(exam.id)"
          >
            <div class="exam-info">
              <h3 class="exam-title">{{ exam.title }}</h3>
              <div class="exam-meta">
                <van-tag type="primary">{{ exam.questionCount }}题</van-tag>
                <van-tag type="success">{{ exam.duration }}分钟</van-tag>
                <van-tag v-if="exam.difficulty" :type="difficultyType(exam.difficulty)">
                  {{ exam.difficulty }}
                </van-tag>
              </div>
              <p class="exam-desc">{{ exam.description }}</p>
            </div>
            <div class="exam-footer">
              <span class="exam-count">{{ exam.submitCount }}人已答</span>
              <van-button type="primary" size="small" round>
                {{ exam.status === 'completed' ? '查看结果' : '开始答题' }}
              </van-button>
            </div>
          </div>

          <van-empty v-if="!loading && examList.length === 0" description="暂无试卷" />
        </van-list>
      </van-pull-refresh>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useExamStore } from '@/stores/exam'

defineOptions({ name: 'HomePage' })

const router = useRouter()
const examStore = useExamStore()

const activeTab = ref('open')
const refreshing = ref(false)
const loading = ref(false)
const finished = ref(false)
const page = ref(1)
const pageSize = 10

const examList = ref([])

function difficultyType(level) {
  const types = {
    '简单': 'success',
    '中等': 'warning',
    '困难': 'danger'
  }
  return types[level] || 'primary'
}

async function loadExams(isRefresh = false) {
  if (isRefresh) {
    page.value = 1
    finished.value = false
  }

  loading.value = true
  try {
    const params = {
      page: page.value,
      pageSize,
      type: activeTab.value
    }
    const res = await examStore.fetchExamList(params)
    if (examStore.examList.length < pageSize) {
      finished.value = true
    }
    if (isRefresh) {
      examList.value = examStore.examList
    } else {
      examList.value = [...examList.value, ...examStore.examList]
    }
    page.value++
  } catch (error) {
    console.error('加载失败:', error)
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

function onRefresh() {
  loadExams(true)
}

function onLoad() {
  loadExams()
}

function goToDetail(id) {
  router.push(`/exam/${id}`)
}

watch(activeTab, () => {
  examList.value = []
  loadExams(true)
})

onMounted(() => {
  loadExams(true)
})
</script>

<style lang="scss" scoped>
.home-page {
  background-color: #f7f8fa;
}

.exam-list {
  padding: 12px;
}

.exam-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

  .exam-info {
    .exam-title {
      font-size: 16px;
      font-weight: 600;
      color: #323233;
      margin-bottom: 8px;
    }

    .exam-meta {
      display: flex;
      gap: 6px;
      margin-bottom: 8px;
    }

    .exam-desc {
      font-size: 13px;
      color: #969799;
      line-height: 1.5;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
  }

  .exam-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid #ebedf0;

    .exam-count {
      font-size: 12px;
      color: #c8c9cc;
    }
  }
}
</style>
