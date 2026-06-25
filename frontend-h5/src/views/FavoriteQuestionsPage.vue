<template>
  <div class="page favorite-questions-page">
    <van-nav-bar title="收藏题目" left-arrow @click-left="goBack" fixed placeholder />

    <div v-if="loading" class="loading-container">
      <van-loading size="40" />
    </div>

    <template v-else>
      <van-list
        v-model:loading="listLoading"
        :finished="finished"
        finished-text="没有更多了"
        @load="loadQuestions"
      >
        <div
          v-for="item in questions"
          :key="item.id"
          class="question-item"
        >
          <div class="question-header">
            <van-tag :type="item.question_type === 'single' ? 'primary' : 'success'">
              {{ item.question_type === 'single' ? '单选' : '多选' }}
            </van-tag>
            <span class="question-score">{{ item.score }}分</span>
          </div>

          <div class="question-content">{{ item.content }}</div>

          <div class="options-list">
            <div class="option">
              A. {{ item.option_a }}
            </div>
            <div class="option">
              B. {{ item.option_b }}
            </div>
            <div v-if="item.option_c" class="option">
              C. {{ item.option_c }}
            </div>
            <div v-if="item.option_d" class="option">
              D. {{ item.option_d }}
            </div>
          </div>

          <div class="answer-info">
            <span class="correct-answer">正确答案：{{ item.answer }}</span>
          </div>

          <div class="question-actions">
            <van-button size="small" type="warning" plain @click="removeFavorite(item.question_id)">
              取消收藏
            </van-button>
          </div>
        </div>
      </van-list>

      <van-empty v-if="!loading && questions.length === 0" description="暂无收藏" />
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import request from '@/api/request'

const router = useRouter()

const loading = ref(true)
const listLoading = ref(false)
const finished = ref(false)
const questions = ref([])
const page = ref(1)

async function loadQuestions() {
  try {
    const res = await request.get('/favorite-questions', {
      params: { page: page.value, page_size: 20 }
    })
    if (res.items) {
      questions.value = [...questions.value, ...res.items]
      if (res.items.length < 20) {
        finished.value = true
      }
      page.value++
    } else {
      finished.value = true
    }
  } catch (error) {
    console.error('加载收藏失败:', error)
    finished.value = true
  } finally {
    loading.value = false
    listLoading.value = false
  }
}

async function removeFavorite(questionId) {
  try {
    await request.delete(`/favorite-questions/${questionId}`)
    questions.value = questions.value.filter(q => q.question_id !== questionId)
    showToast('已取消收藏')
  } catch (error) {
    showToast('取消收藏失败')
  }
}

function goBack() {
  router.back()
}

onMounted(() => {
  loadQuestions()
})
</script>

<style lang="scss" scoped>
.favorite-questions-page {
  background-color: #f7f8fa;
  min-height: 100vh;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

.question-item {
  background: #fff;
  margin: 12px;
  border-radius: 8px;
  padding: 16px;

  .question-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;

    .question-score {
      font-size: 12px;
      color: #969799;
    }
  }

  .question-content {
    font-size: 15px;
    color: #323233;
    margin-bottom: 12px;
    line-height: 1.6;
  }

  .options-list {
    margin-bottom: 12px;

    .option {
      font-size: 14px;
      color: #646566;
      padding: 8px 0;
      border-bottom: 1px solid #f5f6f7;
    }
  }

  .answer-info {
    margin-bottom: 12px;
    font-size: 13px;

    .correct-answer {
      color: #07c160;
    }
  }

  .question-actions {
    display: flex;
    justify-content: flex-end;
  }
}
</style>
