<template>
  <div class="page ranking-page">
    <van-nav-bar title="排行榜" left-arrow @click-left="goBack" fixed placeholder />

    <div v-if="loading" class="loading-container">
      <van-loading size="40" />
    </div>

    <template v-else>
      <div class="ranking-header">
        <h2>{{ examTitle }}</h2>
        <p class="ranking-desc">答题排名</p>
      </div>

      <div v-if="topThree.length > 0" class="top-three">
        <div
          v-for="(item, index) in topThree"
          :key="index"
          class="top-item"
          :class="'rank-' + (index + 1)"
        >
          <div class="rank-badge">{{ index + 1 }}</div>
          <div class="avatar">
            <van-icon name="user-o" size="24" />
          </div>
          <div class="user-info">
            <span class="nickname">{{ item.username || '匿名用户' }}</span>
            <span class="score">{{ item.score }}分</span>
          </div>
          <div class="time">{{ item.duration }}</div>
        </div>
      </div>

      <div class="ranking-list">
        <div
          v-for="(item, index) in rankingList"
          :key="index"
          class="ranking-item"
        >
          <span class="rank-num">{{ index + 4 }}</span>
          <div class="avatar-small">
            <van-icon name="user-o" size="16" />
          </div>
          <span class="nickname">{{ item.username || '匿名用户' }}</span>
          <span class="score">{{ item.score }}分</span>
          <span class="time">{{ item.duration }}</span>
        </div>
      </div>

      <van-empty v-if="rankings.length === 0" description="暂无排名数据" />
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getExamRanking } from '@/api/answer'
import { getExamDetail } from '@/api/exam'

const router = useRouter()
const route = useRoute()

const loading = ref(true)
const examTitle = ref('')
const rankings = ref([])

const topThree = computed(() => rankings.value.slice(0, 3))
const rankingList = computed(() => rankings.value.slice(3))

async function loadRankings() {
  try {
    // 获取试卷详情
    const examRes = await getExamDetail(route.params.id)
    examTitle.value = examRes.title || ''

    // 获取排名数据
    const res = await getExamRanking(route.params.id)
    rankings.value = res.items || []
  } catch (error) {
    console.error('获取排名失败:', error)
  }
}

function goBack() {
  router.back()
}

onMounted(async () => {
  loading.value = true
  await loadRankings()
  loading.value = false
})
</script>

<style lang="scss" scoped>
.ranking-page {
  background-color: #f7f8fa;
  padding-bottom: 20px;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.ranking-header {
  background: linear-gradient(135deg, #1989fa 0%, #3b82f6 100%);
  padding: 24px 16px;
  text-align: center;
  color: #fff;

  h2 {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 8px;
  }

  .ranking-desc {
    font-size: 14px;
    opacity: 0.8;
  }
}

.top-three {
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 16px;
  padding: 24px 16px;
  background: #fff;
  margin-bottom: 12px;

  .top-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;

    &.rank-1 {
      order: 2;
      .rank-badge {
        background: linear-gradient(135deg, #ffd700 0%, #ffed4a 100%);
        color: #92400e;
        width: 32px;
        height: 32px;
        font-size: 16px;
      }
      .avatar {
        width: 56px;
        height: 56px;
      }
    }

    &.rank-2 {
      order: 1;
      .rank-badge {
        background: linear-gradient(135deg, #c0c0c0 0%, #e5e7eb 100%);
        color: #4b5563;
      }
    }

    &.rank-3 {
      order: 3;
      .rank-badge {
        background: linear-gradient(135deg, #cd7f32 0%, #d97706 100%);
        color: #fff;
      }
    }

    .rank-badge {
      width: 28px;
      height: 28px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      font-weight: 600;
    }

    .avatar {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: #f2f3f5;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #969799;
    }

    .user-info {
      text-align: center;

      .nickname {
        display: block;
        font-size: 13px;
        color: #323233;
        margin-bottom: 4px;
      }

      .score {
        font-size: 14px;
        font-weight: 600;
        color: #1989fa;
      }
    }

    .time {
      font-size: 12px;
      color: #969799;
    }
  }
}

.ranking-list {
  background: #fff;
  padding: 0 16px;

  .ranking-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid #f5f6f7;

    &:last-child {
      border-bottom: none;
    }

    .rank-num {
      width: 24px;
      text-align: center;
      font-size: 14px;
      color: #969799;
    }

    .avatar-small {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      background: #f2f3f5;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #969799;
    }

    .nickname {
      flex: 1;
      font-size: 14px;
      color: #323233;
    }

    .score {
      font-size: 14px;
      font-weight: 600;
      color: #1989fa;
    }

    .time {
      font-size: 12px;
      color: #969799;
    }
  }
}
</style>
