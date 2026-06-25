<template>
  <div class="exam-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>试卷详情</span>
          <div>
            <el-button @click="$router.push(`/exams`)">返回列表</el-button>
            <el-button type="primary" @click="showAddQuestion = true">添加题目</el-button>
          </div>
        </div>
      </template>

      <!-- 试卷信息 -->
      <el-descriptions :column="2" border style="margin-bottom: 20px">
        <el-descriptions-item label="试卷名称">{{ exam.title }}</el-descriptions-item>
        <el-descriptions-item label="考试时长">{{ exam.duration }} 分钟</el-descriptions-item>
        <el-descriptions-item label="抽题数量">{{ exam.question_count }} 题</el-descriptions-item>
        <el-descriptions-item label="访问类型">
          <el-tag :type="exam.need_login ? 'warning' : 'success'">
            {{ exam.need_login ? '需要登录' : '开放访问' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="试卷描述" :span="2">
          {{ exam.description || '暂无描述' }}
        </el-descriptions-item>
      </el-descriptions>

      <!-- 题目列表 -->
      <h3>试卷题目 ({{ questions.length }})</h3>
      <el-table :data="questions" style="width: 100%; margin-top: 10px">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'single' ? 'primary' : 'success'" size="small">
              {{ row.type === 'single' ? '单选' : '多选' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
        <el-table-column prop="answer" label="答案" width="80" />
        <el-table-column prop="score" label="分值" width="80" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button size="small" type="danger" @click="handleRemoveQuestion(row)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 排名统计 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <span>答题排名</span>
      </template>
      <el-table :data="ranking" style="width: 100%">
        <el-table-column prop="rank" label="排名" width="80">
          <template #default="{ row, $index }">
            <span :class="{ 'top-three': $index < 3 }">{{ $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户" />
        <el-table-column prop="score" label="得分" />
        <el-table-column prop="total_score" label="总分" />
        <el-table-column prop="duration" label="用时" />
        <el-table-column prop="completed_at" label="完成时间" />
      </el-table>
    </el-card>

    <!-- 添加题目对话框 -->
    <el-dialog v-model="showAddQuestion" title="添加题目" width="80%">
      <div style="margin-bottom: 10px">
        <el-input v-model="searchKeyword" placeholder="搜索题目" style="width: 200px; margin-right: 10px" />
        <el-button type="primary" @click="loadAvailableQuestions">搜索</el-button>
      </div>
      <el-table :data="availableQuestions" style="width: 100%" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            {{ row.type === 'single' ? '单选' : '多选' }}
          </template>
        </el-table-column>
        <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
        <el-table-column prop="answer" label="答案" width="80" />
      </el-table>
      <template #footer>
        <el-button @click="showAddQuestion = false">取消</el-button>
        <el-button type="primary" @click="handleAddQuestions">添加选中题目</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getExam, addExamQuestions, removeExamQuestion, getExamRanking } from '../api/exam'
import { getQuestions } from '../api/question'

const route = useRoute()
const examId = route.params.id

const exam = ref({})
const questions = ref([])
const ranking = ref([])
const showAddQuestion = ref(false)
const availableQuestions = ref([])
const selectedQuestions = ref([])
const searchKeyword = ref('')

const loadExam = async () => {
  try {
    const res = await getExam(examId)
    exam.value = res
    questions.value = res.questions || []
  } catch (error) {
    console.error('加载试卷失败:', error)
  }
}

const loadRanking = async () => {
  try {
    const res = await getExamRanking(examId)
    ranking.value = res.items || []
  } catch (error) {
    console.error('加载排名失败:', error)
  }
}

const loadAvailableQuestions = async () => {
  try {
    const res = await getQuestions({ keyword: searchKeyword.value, page_size: 100 })
    availableQuestions.value = res.items || []
  } catch (error) {
    console.error('加载题目失败:', error)
  }
}

const handleSelectionChange = (selection) => {
  selectedQuestions.value = selection
}

const handleAddQuestions = async () => {
  if (selectedQuestions.value.length === 0) {
    ElMessage.warning('请选择要添加的题目')
    return
  }
  try {
    await addExamQuestions(examId, selectedQuestions.value.map(q => q.id))
    ElMessage.success('添加成功')
    showAddQuestion.value = false
    loadExam()
  } catch (error) {
    console.error('添加失败:', error)
  }
}

const handleRemoveQuestion = async (row) => {
  try {
    await ElMessageBox.confirm('确定要从试卷中移除这道题目吗？', '提示', { type: 'warning' })
    await removeExamQuestion(examId, row.id)
    ElMessage.success('移除成功')
    loadExam()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('移除失败:', error)
    }
  }
}

onMounted(() => {
  loadExam()
  loadRanking()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.top-three {
  color: #f56c6c;
  font-weight: bold;
}
</style>
