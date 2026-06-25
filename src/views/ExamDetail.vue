<template>
  <div class="exam-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>试卷详情</span>
          <div>
            <el-button icon="Edit" @click="handleEdit">编辑</el-button>
            <el-button icon="Back" @click="router.push('/exams')">返回列表</el-button>
          </div>
        </div>
      </template>

      <!-- 基本信息 -->
      <el-descriptions :column="3" border>
        <el-descriptions-item label="试卷名称">{{ exam.title }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusTagMap[exam.status]">{{ statusMap[exam.status] }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="题目数量">{{ exam.questionCount }} 题</el-descriptions-item>
        <el-descriptions-item label="总分">{{ exam.totalScore }} 分</el-descriptions-item>
        <el-descriptions-item label="及格分数">{{ exam.passScore }} 分</el-descriptions-item>
        <el-descriptions-item label="考试时长">{{ exam.timeLimit }} 分钟</el-descriptions-item>
        <el-descriptions-item label="答题人数">{{ exam.submitCount }} 人</el-descriptions-item>
        <el-descriptions-item label="平均分">{{ exam.avgScore }} 分</el-descriptions-item>
        <el-descriptions-item label="通过率">{{ exam.passRate }}%</el-descriptions-item>
        <el-descriptions-item label="创建时间" :span="3">{{ exam.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="试卷说明" :span="3">{{ exam.description || '无' }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 题目管理 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>题目列表</span>
          <div>
            <el-button type="primary" icon="Plus" @click="handleAddQuestion">添加题目</el-button>
            <el-button type="success" icon="Plus" @click="handleAddFromBank">从题库添加</el-button>
          </div>
        </div>
      </template>

      <el-table :data="questions" border>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="content" label="题目内容" min-width="300" show-overflow-tooltip />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag>{{ typeMap[row.type] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="score" label="分值" width="80" />
        <el-table-column prop="difficulty" label="难度" width="80">
          <template #default="{ row }">
            <el-tag :type="diffTagMap[row.difficulty]">{{ diffMap[row.difficulty] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row, $index }">
            <el-button type="primary" link icon="Edit" @click="handleEditQuestion(row)">编辑</el-button>
            <el-button type="danger" link icon="Delete" @click="handleRemoveQuestion($index)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 答题记录 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <span>答题记录</span>
      </template>
      <el-table :data="records" border>
        <el-table-column prop="userName" label="用户" width="120" />
        <el-table-column prop="score" label="得分" width="80" />
        <el-table-column prop="correctRate" label="正确率" width="100">
          <template #default="{ row }">
            <el-progress :percentage="row.correctRate" :color="row.correctRate >= 60 ? '#67C23A' : '#F56C6C'" />
          </template>
        </el-table-column>
        <el-table-column prop="timeUsed" label="用时" width="100" />
        <el-table-column prop="submittedAt" label="提交时间" width="180" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.passed ? 'success' : 'danger'">{{ row.passed ? '通过' : '未通过' }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()

const statusMap = { draft: '草稿', published: '已发布', closed: '已关闭' }
const statusTagMap = { draft: 'info', published: 'success', closed: 'danger' }
const typeMap = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题' }
const diffMap = { easy: '简单', medium: '中等', hard: '困难' }
const diffTagMap = { easy: 'success', medium: 'warning', hard: 'danger' }

const exam = ref({
  id: route.params.id,
  title: '2024年春季期末考试',
  status: 'published',
  questionCount: 50,
  totalScore: 100,
  passScore: 60,
  timeLimit: 120,
  submitCount: 156,
  avgScore: 72.5,
  passRate: 78,
  description: '本试卷涵盖本学期所有知识点，请认真作答。',
  createdAt: '2024-06-15 10:00:00'
})

const questions = ref(
  Array.from({ length: 10 }, (_, i) => ({
    id: i + 1,
    content: `题目 ${i + 1}: 这是一道测试题目的内容，考察学生对知识点的理解。`,
    type: ['single', 'multiple', 'judge', 'fill'][i % 4],
    score: 10,
    difficulty: ['easy', 'medium', 'hard'][i % 3]
  }))
)

const records = ref([
  { userName: '张三', score: 92, correctRate: 92, timeUsed: '85分钟', submittedAt: '2024-06-20 10:30:00', passed: true },
  { userName: '李四', score: 78, correctRate: 78, timeUsed: '95分钟', submittedAt: '2024-06-20 11:00:00', passed: true },
  { userName: '王五', score: 55, correctRate: 55, timeUsed: '110分钟', submittedAt: '2024-06-20 11:30:00', passed: false },
  { userName: '赵六', score: 88, correctRate: 88, timeUsed: '90分钟', submittedAt: '2024-06-20 12:00:00', passed: true },
  { userName: '钱七', score: 45, correctRate: 45, timeUsed: '120分钟', submittedAt: '2024-06-20 12:30:00', passed: false }
])

const handleEdit = () => {
  ElMessage.info('编辑试卷功能')
}

const handleAddQuestion = () => {
  ElMessage.info('添加题目功能')
}

const handleAddFromBank = () => {
  ElMessage.info('从题库添加功能')
}

const handleEditQuestion = (row) => {
  ElMessage.info(`编辑题目: ${row.id}`)
}

const handleRemoveQuestion = (index) => {
  ElMessageBox.confirm('确定移除该题目吗？', '提示', { type: 'warning' }).then(() => {
    questions.value.splice(index, 1)
    ElMessage.success('移除成功')
  })
}
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
