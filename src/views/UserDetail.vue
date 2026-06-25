<template>
  <div class="user-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户详情</span>
          <el-button icon="Back" @click="router.push('/users')">返回列表</el-button>
        </div>
      </template>

      <el-descriptions :column="3" border>
        <el-descriptions-item label="用户ID">{{ user.id }}</el-descriptions-item>
        <el-descriptions-item label="用户名">{{ user.name }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ user.email }}</el-descriptions-item>
        <el-descriptions-item label="角色">
          <el-tag :type="roleTagMap[user.role]">{{ roleMap[user.role] }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="user.status === 'active' ? 'success' : 'danger'">
            {{ user.status === 'active' ? '正常' : '禁用' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="注册时间">{{ user.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="答题次数">{{ user.examCount }} 次</el-descriptions-item>
        <el-descriptions-item label="平均分">{{ user.avgScore }} 分</el-descriptions-item>
        <el-descriptions-item label="通过率">{{ user.passRate }}%</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 答题记录 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <span>答题记录</span>
      </template>
      <el-table :data="records" border stripe>
        <el-table-column prop="examTitle" label="试卷名称" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="router.push(`/exams/${row.examId}`)">{{ row.examTitle }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="score" label="得分" width="80" />
        <el-table-column prop="totalScore" label="总分" width="80" />
        <el-table-column prop="correctRate" label="正确率" width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="row.correctRate"
              :color="row.correctRate >= 60 ? '#67C23A' : '#F56C6C'"
            />
          </template>
        </el-table-column>
        <el-table-column prop="timeUsed" label="用时" width="100" />
        <el-table-column prop="submittedAt" label="提交时间" width="180" />
        <el-table-column label="结果" width="100">
          <template #default="{ row }">
            <el-tag :type="row.passed ? 'success' : 'danger'">{{ row.passed ? '通过' : '未通过' }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-area">
        <el-pagination
          v-model:current-page="pagination.page"
          :total="pagination.total"
          layout="total, prev, pager, next"
          @current-change="fetchRecords"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const roleMap = { admin: '管理员', teacher: '教师', student: '学生' }
const roleTagMap = { admin: 'danger', teacher: 'warning', student: '' }

const user = ref({
  id: route.params.id,
  name: '张三',
  email: 'zhangsan@example.com',
  role: 'student',
  status: 'active',
  createdAt: '2024-01-15 10:00:00',
  examCount: 15,
  avgScore: 78.5,
  passRate: 80
})

const pagination = reactive({ page: 1, total: 20 })

const records = ref([
  { examId: 1, examTitle: '2024年春季期末考试', score: 92, totalScore: 100, correctRate: 92, timeUsed: '85分钟', submittedAt: '2024-06-20 10:30:00', passed: true },
  { examId: 2, examTitle: '数学单元测试', score: 78, totalScore: 100, correctRate: 78, timeUsed: '45分钟', submittedAt: '2024-06-18 14:00:00', passed: true },
  { examId: 3, examTitle: '英语期中考试', score: 55, totalScore: 100, correctRate: 55, timeUsed: '90分钟', submittedAt: '2024-06-15 09:00:00', passed: false },
  { examId: 4, examTitle: '物理模拟考试', score: 88, totalScore: 100, correctRate: 88, timeUsed: '70分钟', submittedAt: '2024-06-10 16:00:00', passed: true },
  { examId: 5, examTitle: '化学随堂测验', score: 65, totalScore: 100, correctRate: 65, timeUsed: '30分钟', submittedAt: '2024-06-05 11:00:00', passed: true }
])

const fetchRecords = () => {
  // 模拟分页
}
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.pagination-area {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
