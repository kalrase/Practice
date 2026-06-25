<template>
  <div class="stats-page">
    <!-- 顶部统计卡片 -->
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon" style="background: #409EFF">
              <el-icon :size="24"><User /></el-icon>
            </div>
            <div>
              <div class="stat-num">320</div>
              <div class="stat-title">总用户数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon" style="background: #67C23A">
              <el-icon :size="24"><Document /></el-icon>
            </div>
            <div>
              <div class="stat-num">56</div>
              <div class="stat-title">试卷总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon" style="background: #E6A23C">
              <el-icon :size="24"><Notebook /></el-icon>
            </div>
            <div>
              <div class="stat-num">1280</div>
              <div class="stat-title">题目总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon" style="background: #F56C6C">
              <el-icon :size="24"><DataAnalysis /></el-icon>
            </div>
            <div>
              <div class="stat-num">4560</div>
              <div class="stat-title">答题总次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>答题趋势</span>
              <el-radio-group v-model="trendRange" size="small">
                <el-radio-button value="week">近7天</el-radio-button>
                <el-radio-button value="month">近30天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <StatsChart type="line" :data="trendData" height="350px" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>分数分布</span>
          </template>
          <StatsChart type="bar" :data="scoreData" height="350px" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>题目类型分布</span>
          </template>
          <StatsChart type="pie" :data="typeData" height="300px" />
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>难度分布</span>
          </template>
          <StatsChart type="pie" :data="diffData" height="300px" />
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>学科分布</span>
          </template>
          <StatsChart type="pie" :data="categoryData" height="300px" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 排行榜 -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>试卷答题排行</span>
          </template>
          <el-table :data="examRank" size="small">
            <el-table-column type="index" label="排名" width="60" />
            <el-table-column prop="title" label="试卷名称" />
            <el-table-column prop="count" label="答题人数" width="100" />
            <el-table-column prop="avgScore" label="平均分" width="80" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>用户成绩排行</span>
          </template>
          <el-table :data="userRank" size="small">
            <el-table-column type="index" label="排名" width="60" />
            <el-table-column prop="name" label="用户名" />
            <el-table-column prop="examCount" label="答题次数" width="100" />
            <el-table-column prop="avgScore" label="平均分" width="80" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import StatsChart from '@/components/StatsChart.vue'

const trendRange = ref('week')

const trendData = {
  xAxis: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
  series: [
    { name: '答题次数', data: [120, 200, 150, 80, 270, 310, 230] },
    { name: '新增用户', data: [20, 35, 28, 15, 42, 50, 38] }
  ]
}

const scoreData = {
  xAxis: ['0-59', '60-69', '70-79', '80-89', '90-100'],
  series: [{ name: '人数', data: [45, 78, 120, 95, 62] }]
}

const typeData = {
  series: [
    { name: '单选题', value: 480 },
    { name: '多选题', value: 320 },
    { name: '判断题', value: 280 },
    { name: '填空题', value: 200 }
  ]
}

const diffData = {
  series: [
    { name: '简单', value: 420 },
    { name: '中等', value: 560 },
    { name: '困难', value: 300 }
  ]
}

const categoryData = {
  series: [
    { name: '数学', value: 350 },
    { name: '英语', value: 280 },
    { name: '物理', value: 220 },
    { name: '化学', value: 180 },
    { name: '语文', value: 250 }
  ]
}

const examRank = ref([
  { title: '2024年春季期末考试', count: 156, avgScore: 72.5 },
  { title: '数学单元测试', count: 132, avgScore: 68.3 },
  { title: '英语期中考试', count: 120, avgScore: 75.1 },
  { title: '物理模拟考试', count: 98, avgScore: 65.8 },
  { title: '化学随堂测验', count: 85, avgScore: 78.2 }
])

const userRank = ref([
  { name: '张三', examCount: 15, avgScore: 92.5 },
  { name: '李四', examCount: 12, avgScore: 88.3 },
  { name: '王五', examCount: 10, avgScore: 85.1 },
  { name: '赵六', examCount: 8, avgScore: 82.8 },
  { name: '钱七', examCount: 6, avgScore: 80.2 }
])
</script>

<style scoped>
.stat-item {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-num {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.stat-title {
  font-size: 14px;
  color: #909399;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
