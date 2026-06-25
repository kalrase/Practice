<template>
  <div class="question-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>题库管理</span>
          <div class="header-actions">
            <el-input v-model="searchKeyword" placeholder="搜索题目" style="width: 200px; margin-right: 10px" clearable />
            <el-select v-model="filterType" placeholder="题目类型" style="width: 120px; margin-right: 10px" clearable>
              <el-option label="单选题" value="single" />
              <el-option label="多选题" value="multiple" />
            </el-select>
            <el-button type="primary" @click="$router.push('/questions/import')">
              <el-icon><Upload /></el-icon> 导入题库
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="questions" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'single' ? 'primary' : 'success'">
              {{ row.type === 'single' ? '单选题' : '多选题' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
        <el-table-column prop="answer" label="正确答案" width="100" />
        <el-table-column prop="score" label="分值" width="80" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadQuestions"
        @current-change="loadQuestions"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑题目" width="600px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="题目类型">
          <el-select v-model="editForm.type">
            <el-option label="单选题" value="single" />
            <el-option label="多选题" value="multiple" />
          </el-select>
        </el-form-item>
        <el-form-item label="题目内容">
          <el-input v-model="editForm.content" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="选项A">
          <el-input v-model="editForm.option_a" />
        </el-form-item>
        <el-form-item label="选项B">
          <el-input v-model="editForm.option_b" />
        </el-form-item>
        <el-form-item label="选项C">
          <el-input v-model="editForm.option_c" />
        </el-form-item>
        <el-form-item label="选项D">
          <el-input v-model="editForm.option_d" />
        </el-form-item>
        <el-form-item label="正确答案">
          <el-input v-model="editForm.answer" placeholder="单选：A/B/C/D，多选：AB/AC/AD等" />
        </el-form-item>
        <el-form-item label="分值">
          <el-input-number v-model="editForm.score" :min="1" :max="100" />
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
import { ref, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getQuestions, updateQuestion, deleteQuestion } from '../api/question'

const questions = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
const filterType = ref('')

const editDialogVisible = ref(false)
const editForm = ref({})

const loadQuestions = async () => {
  loading.value = true
  try {
    const res = await getQuestions({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: searchKeyword.value,
      type: filterType.value
    })
    questions.value = res.items || []
    total.value = res.total || 0
  } catch (error) {
    console.error('加载题目失败:', error)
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
    await updateQuestion(editForm.value.id, editForm.value)
    ElMessage.success('保存成功')
    editDialogVisible.value = false
    loadQuestions()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这道题目吗？', '提示', { type: 'warning' })
    await deleteQuestion(row.id)
    ElMessage.success('删除成功')
    loadQuestions()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

watch([searchKeyword, filterType], () => {
  currentPage.value = 1
  loadQuestions()
})

onMounted(loadQuestions)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}
</style>
