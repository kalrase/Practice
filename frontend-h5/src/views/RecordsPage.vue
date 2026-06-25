<template>
  <div class="page records-page">
    <van-nav-bar title="答题记录" left-arrow @click-left="goBack" fixed placeholder />

    <div v-if="loading" class="loading-container">
      <van-loading size="40" />
    </div>

    <template v-else>
      <van-list
        v-model:loading="listLoading"
        :finished="finished"
        finished-text="没有更多了"
        @load="loadRecords"
      >
        <div
          v-for="item in records"
          :key="item.id"
          class="record-item"
          @click="goToResult(item)"
        >
          <div class="record-header">
            <span class="record-title">{{ item.exam_title }}</span>
            <van-tag :type="item.is_passed ? 'success' : 'danger'">
              {{ item.is_passed ? '通过' : '未通过' }}
            </van-tag>
          </div>
          <div class="record-body">
            <div class="record-info">
              <span class="score">{{ item.score }}/{{ item.total_score }}分</span>
              <span class="time">{{ formatDuration(item.duration) }}</span>
            </div>
            <div class="record-time">{{ formatTime(item.created_at) }}</div>
          </div>
        </div>
      </van-list>

      <van-empty v-if="!loading && records.length === 0" description="暂无答题记录" />
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'

const router = useRouter()

const loading = ref(true)
const listLoading = ref(false)
const finished = ref(false)
const records = ref([])
const page = ref(1)

function formatDuration(seconds) {
  if (!seconds) return '-'
  const minutes = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${minutes}分${secs}秒`
}

function formatTime(time) {
  if (!time) return '-'
  return time.replace('T', ' ').substring(0, 16)
}

async function loadRecords() {
  try {
    const res = await request.get('/answers/my-records', {
      params: { page: page.value, page_size: 20 }
    })
    if (res.items) {
      records.value = [...records.value, ...res.items]
      if (res.items.length < 20) {
        finished.value = true
      }
      page.value++
    } else {
      finished.value = true
    }
  } catch (error) {
    console.error('加载记录失败:', error)
    finished.value = true
  } finally {
    loading.value = false
    listLoading.value = false
  }
}

function goToResult(item) {
  router.push(`/result/${item.exam_id}`)
}

function goBack() {
  router.back()
}

onMounted(() => {
  loadRecords()
})
</script>

<style lang="scss" scoped>
.records-page {
  background-color: #f7f8fa;
  min-height: 100vh;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.record-item {
  background: #fff;
  margin: 12px;
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;

  .record-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;

    .record-title {
      font-size: 15px;
      font-weight: 500;
      color: #323233;
    }
  }

  .record-body {
    .record-info {
      display: flex;
      gap: 16px;
      margin-bottom: 8px;

      .score {
        font-size: 16px;
        font-weight: 600;
        color: #1989fa;
      }

      .time {
        font-size: 13px;
        color: #969799;
      }
    }

    .record-time {
      font-size: 12px;
      color: #c8c9cc;
    }
  }
}
</style>
