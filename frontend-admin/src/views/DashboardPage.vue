<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: #409eff">
              <el-icon size="24"><User /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.userCount || 0 }}</div>
              <div class="stats-label">用户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: #67c23a">
              <el-icon size="24"><Document /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.questionCount || 0 }}</div>
              <div class="stats-label">题目总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: #e6a23c">
              <el-icon size="24"><Files /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.examCount || 0 }}</div>
              <div class="stats-label">试卷总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: #f56c6c">
              <el-icon size="24"><Edit /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.answerCount || 0 }}</div>
              <div class="stats-label">答题次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近答题记录</span>
          </template>
          <el-table :data="recentAnswers" style="width: 100%">
            <el-table-column prop="username" label="用户" />
            <el-table-column prop="exam_title" label="试卷" />
            <el-table-column prop="score" label="得分" />
            <el-table-column prop="created_at" label="时间" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>热门试卷</span>
          </template>
          <el-table :data="hotExams" style="width: 100%">
            <el-table-column prop="title" label="试卷名称" />
            <el-table-column prop="answer_count" label="答题人数" />
            <el-table-column prop="avg_score" label="平均分" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getOverview } from '../api/stats'

const stats = ref({})
const recentAnswers = ref([])
const hotExams = ref([])

onMounted(async () => {
  try {
    const res = await getOverview()
    stats.value = res.stats || {}
    recentAnswers.value = res.recentAnswers || []
    hotExams.value = res.hotExams || []
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
})
</script>

<style scoped>
.stats-card {
  cursor: pointer;
}

.stats-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stats-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stats-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stats-label {
  font-size: 14px;
  color: #909399;
}
</style>
