<template>
  <div class="dashboard-page">
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #409EFF">
              <el-icon :size="28"><Notebook /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.questionCount }}</div>
              <div class="stat-label">题目总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #67C23A">
              <el-icon :size="28"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.examCount }}</div>
              <div class="stat-label">试卷总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #E6A23C">
              <el-icon :size="28"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.userCount }}</div>
              <div class="stat-label">用户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #F56C6C">
              <el-icon :size="28"><DataAnalysis /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.submitCount }}</div>
              <div class="stat-label">答题次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card>
          <template #header>
            <span>最近答题趋势</span>
          </template>
          <div ref="trendChart" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>题目类型分布</span>
          </template>
          <div ref="typeChart" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近创建的试卷</span>
          </template>
          <el-table :data="recentExams" stripe>
            <el-table-column prop="title" label="试卷名称" />
            <el-table-column prop="questionCount" label="题目数" width="100" />
            <el-table-column prop="createdAt" label="创建时间" width="180" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近活跃用户</span>
          </template>
          <el-table :data="recentUsers" stripe>
            <el-table-column prop="name" label="用户名" />
            <el-table-column prop="examCount" label="答题次数" width="100" />
            <el-table-column prop="lastActive" label="最后活跃" width="180" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import * as echarts from 'echarts'

const trendChart = ref(null)
const typeChart = ref(null)

const stats = reactive({
  questionCount: 1280,
  examCount: 56,
  userCount: 320,
  submitCount: 4560
})

const recentExams = ref([
  { title: '2024年春季期末考试', questionCount: 50, createdAt: '2024-06-20 10:00' },
  { title: '数学单元测试', questionCount: 30, createdAt: '2024-06-19 14:30' },
  { title: '英语期中考试', questionCount: 40, createdAt: '2024-06-18 09:00' },
  { title: '物理模拟考试', questionCount: 35, createdAt: '2024-06-17 16:00' },
  { title: '化学随堂测验', questionCount: 20, createdAt: '2024-06-16 11:00' }
])

const recentUsers = ref([
  { name: '张三', examCount: 15, lastActive: '2024-06-20 10:30' },
  { name: '李四', examCount: 12, lastActive: '2024-06-20 09:45' },
  { name: '王五', examCount: 10, lastActive: '2024-06-19 16:20' },
  { name: '赵六', examCount: 8, lastActive: '2024-06-19 14:10' },
  { name: '钱七', examCount: 6, lastActive: '2024-06-18 11:30' }
])

onMounted(() => {
  initTrendChart()
  initTypeChart()
})

const initTrendChart = () => {
  const chart = echarts.init(trendChart.value)
  const option = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    },
    yAxis: { type: 'value' },
    series: [
      {
        name: '答题次数',
        type: 'line',
        smooth: true,
        data: [120, 200, 150, 80, 270, 310, 230],
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ])
        },
        itemStyle: { color: '#409EFF' }
      }
    ]
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}

const initTypeChart = () => {
  const chart = echarts.init(typeChart.value)
  const option = {
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
        data: [
          { value: 480, name: '单选题', itemStyle: { color: '#409EFF' } },
          { value: 320, name: '多选题', itemStyle: { color: '#67C23A' } },
          { value: 280, name: '判断题', itemStyle: { color: '#E6A23C' } },
          { value: 200, name: '填空题', itemStyle: { color: '#F56C6C' } }
        ]
      }
    ]
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}
</script>

<style scoped>
.stat-cards {
  margin-bottom: 0;
}

.stat-card .stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}
</style>
