<template>
  <div class="stats-page">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>试卷答题统计</span>
          </template>
          <div ref="examChartRef" style="height: 400px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>用户活跃度</span>
          </template>
          <div ref="userChartRef" style="height: 400px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>详细统计数据</span>
          <el-radio-group v-model="statsType" @change="loadStats">
            <el-radio-button value="exam">按试卷</el-radio-button>
            <el-radio-button value="user">按用户</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <el-table :data="statsData" style="width: 100%" v-loading="loading">
        <template v-if="statsType === 'exam'">
          <el-table-column prop="title" label="试卷名称" />
          <el-table-column prop="answer_count" label="答题人数" width="120" />
          <el-table-column prop="avg_score" label="平均分" width="120" />
          <el-table-column prop="max_score" label="最高分" width="120" />
          <el-table-column prop="min_score" label="最低分" width="120" />
          <el-table-column prop="pass_rate" label="及格率" width="120">
            <template #default="{ row }">
              {{ row.pass_rate }}%
            </template>
          </el-table-column>
        </template>
        <template v-else>
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="exam_count" label="答题次数" width="120" />
          <el-table-column prop="total_score" label="总得分" width="120" />
          <el-table-column prop="avg_score" label="平均分" width="120" />
          <el-table-column prop="highest_score" label="最高分" width="120" />
          <el-table-column prop="last_exam_time" label="最近答题" width="180" />
        </template>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getExamStats, getUserStats } from '../api/stats'

const examChartRef = ref(null)
const userChartRef = ref(null)
const statsType = ref('exam')
const statsData = ref([])
const loading = ref(false)

let examChart = null
let userChart = null

const initExamChart = (data) => {
  if (examChart) {
    examChart.dispose()
  }
  examChart = echarts.init(examChartRef.value)
  const option = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: data.map(item => item.title),
      axisLabel: { rotate: 45, interval: 0 }
    },
    yAxis: [
      { type: 'value', name: '人数' },
      { type: 'value', name: '平均分' }
    ],
    series: [
      {
        name: '答题人数',
        type: 'bar',
        data: data.map(item => item.answer_count)
      },
      {
        name: '平均分',
        type: 'line',
        yAxisIndex: 1,
        data: data.map(item => item.avg_score)
      }
    ]
  }
  examChart.setOption(option)
}

const initUserChart = (data) => {
  if (userChart) {
    userChart.dispose()
  }
  userChart = echarts.init(userChartRef.value)
  const option = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: data.map(item => item.username)
    },
    yAxis: { type: 'value' },
    series: [
      {
        name: '答题次数',
        type: 'bar',
        data: data.map(item => item.exam_count)
      }
    ]
  }
  userChart.setOption(option)
}

const loadStats = async () => {
  loading.value = true
  try {
    if (statsType.value === 'exam') {
      const res = await getExamStats()
      statsData.value = res.items || []
      await nextTick()
      initExamChart(statsData.value)
    } else {
      const res = await getUserStats()
      statsData.value = res.items || []
      await nextTick()
      initUserChart(statsData.value)
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
