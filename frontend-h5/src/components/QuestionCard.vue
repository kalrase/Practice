<template>
  <div class="question-card">
    <div class="question-header">
      <span class="question-index">第{{ index + 1 }}题</span>
      <van-tag :type="typeTag">{{ typeText }}</van-tag>
      <span class="question-score">{{ question.score }}分</span>
      <van-icon
        :name="isFavorite ? 'star' : 'star-o'"
        :color="isFavorite ? '#ff976a' : '#969799'"
        size="20"
        @click="toggleFavorite"
      />
    </div>

    <div class="question-body">
      <div class="question-title">{{ question.content }}</div>

      <div v-if="question.type === 'single'" class="options-list">
        <van-radio-group v-model="selectedAnswer" @change="onAnswerChange">
          <div v-for="option in options" :key="option.key" class="option-item">
            <van-radio :name="option.key" shape="square">
              <span class="option-key">{{ option.key }}.</span>
              <span class="option-value">{{ option.value }}</span>
            </van-radio>
          </div>
        </van-radio-group>
      </div>

      <div v-else-if="question.type === 'multiple'" class="options-list">
        <van-checkbox-group v-model="selectedAnswers" @change="onMultiAnswerChange">
          <div v-for="option in options" :key="option.key" class="option-item">
            <van-checkbox :name="option.key" shape="square">
              <span class="option-key">{{ option.key }}.</span>
              <span class="option-value">{{ option.value }}</span>
            </van-checkbox>
          </div>
        </van-checkbox-group>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { showToast } from 'vant'
import request from '@/api/request'

const props = defineProps({
  question: {
    type: Object,
    required: true
  },
  index: {
    type: Number,
    required: true
  },
  answer: {
    type: [String, Array],
    default: null
  }
})

const emit = defineEmits(['update:answer'])

const selectedAnswer = ref(props.answer || '')
const selectedAnswers = ref(Array.isArray(props.answer) ? props.answer : [])
const isFavorite = ref(false)

// 将 option_a/b/c/d 转换为 options 数组
const options = computed(() => {
  const opts = []
  const keys = ['A', 'B', 'C', 'D']
  const optionFields = ['option_a', 'option_b', 'option_c', 'option_d']

  optionFields.forEach((field, index) => {
    if (props.question[field]) {
      opts.push({
        key: keys[index],
        value: props.question[field]
      })
    }
  })
  return opts
})

const typeText = computed(() => {
  const types = {
    single: '单选题',
    multiple: '多选题'
  }
  return types[props.question.type] || '未知'
})

const typeTag = computed(() => {
  const tags = {
    single: 'primary',
    multiple: 'success'
  }
  return tags[props.question.type] || 'primary'
})

// 检查是否已收藏
async function checkFavorite() {
  try {
    const res = await request.get('/favorite-questions/check/' + props.question.id)
    isFavorite.value = res.is_favorite || false
  } catch {
    // 忽略错误
  }
}

// 切换收藏状态
async function toggleFavorite() {
  try {
    if (isFavorite.value) {
      await request.delete('/favorite-questions/' + props.question.id)
      isFavorite.value = false
      showToast('已取消收藏')
    } else {
      await request.post('/favorite-questions/' + props.question.id)
      isFavorite.value = true
      showToast('收藏成功')
    }
  } catch (error) {
    showToast('操作失败')
  }
}

function onAnswerChange(value) {
  emit('update:answer', value)
}

function onMultiAnswerChange(values) {
  emit('update:answer', values)
}

watch(() => props.answer, (newVal) => {
  if (Array.isArray(newVal)) {
    selectedAnswers.value = newVal
  } else {
    selectedAnswer.value = newVal || ''
  }
})

// 组件挂载时检查收藏状态
checkFavorite()
</script>

<style lang="scss" scoped>
.question-card {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;

  .question-index {
    font-weight: 600;
    color: #323233;
  }

  .question-score {
    margin-left: auto;
    color: #969799;
    font-size: 12px;
  }
}

.question-body {
  .question-title {
    font-size: 15px;
    line-height: 1.6;
    margin-bottom: 16px;
    color: #323233;
  }
}

.options-list {
  .option-item {
    margin-bottom: 12px;

    &:last-child {
      margin-bottom: 0;
    }

    :deep(.van-radio),
    :deep(.van-checkbox) {
      width: 100%;
    }

    .option-key {
      font-weight: 500;
      margin-right: 4px;
    }
  }
}
</style>
