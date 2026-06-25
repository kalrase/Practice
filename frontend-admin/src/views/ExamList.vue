<template>
  <div class="exam-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>试卷管理</span>
          <el-button type="primary" @click="$router.push('/exams/create')">
            <el-icon><Plus /></el-icon> 创建试卷
          </el-button>
        </div>
      </template>

      <el-table :data="exams" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="试卷名称" />
        <el-table-column prop="duration" label="时长(分钟)" width="100" />
        <el-table-column prop="question_count" label="题目数量" width="100" />
        <el-table-column prop="need_login" label="访问类型" width="120">
          <template #default="{ row }">
            <el-tag :type="row.need_login ? 'warning' : 'success'">
              {{ row.need_login ? '需要登录' : '开放访问' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-switch v-model="row.is_active" @change="handleStatusChange(row)" />
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/exams/${row.id}`)">详情</el-button>
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadExams"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑试卷" width="500px">
      <el-form :model="editForm" label-width="120px">
        <el-form-item label="试卷名称">
          <el-input v-model="editForm.title" />
        </el-form-item>
        <el-form-item label="试卷描述">
          <el-input v-model="editForm.description" type="textarea" />
        </el-form-item>
        <el-form-item label="考试时长(分钟)">
          <el-input-number v-model="editForm.duration" :min="1" :max="300" />
        </el-form-item>
        <el-form-item label="抽题数量">
          <el-input-number v-model="editForm.question_count" :min="1" :max="200" />
        </el-form-item>
        <el-form-item label="访问类型">
          <el-radio-group v-model="editForm.need_login">
            <el-radio :value="false">开放访问</el-radio>
            <el-radio :value="true">需要登录</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getExams, updateExam, deleteExam } from '../api/exam'

const exams = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const editDialogVisible = ref(false)
const editForm = ref({})

const loadExams = async () => {
  loading.value = true
  try {
    const res = await getExams({ page: currentPage.value, page_size: pageSize.value })
    exams.value = res.items || []
    total.value = res.total || 0
  } catch (error) {
    console.error('加载试卷失败:', error)
  } finally {
    loading.value = false
  }
}

const handleEdit = (row) => {
  editForm.value = { ...row }
  editDialogVisible.value = true
}

const handleSave = async () => {
  try {
    await updateExam(editForm.value.id, editForm.value)
    ElMessage.success('保存成功')
    editDialogVisible.value = false
    loadExams()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这份试卷吗？', '提示', { type: 'warning' })
    await deleteExam(row.id)
    ElMessage.success('删除成功')
    loadExams()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

const handleStatusChange = async (row) => {
  try {
    await updateExam(row.id, { is_active: row.is_active })
    ElMessage.success('状态更新成功')
  } catch (error) {
    row.is_active = !row.is_active
    console.error('状态更新失败:', error)
  }
}

onMounted(loadExams)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
