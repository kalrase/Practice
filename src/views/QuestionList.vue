<template>
  <div class="question-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>题目列表</span>
          <div class="header-actions">
            <el-button type="primary" icon="Plus" @click="handleAdd">新增题目</el-button>
            <el-button type="success" icon="Upload" @click="goToImport">导入题目</el-button>
            <el-button type="danger" icon="Delete" :disabled="!selectedIds.length" @click="handleBatchDelete">
              批量删除
            </el-button>
          </div>
        </div>
      </template>

      <!-- 筛选区域 -->
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="题目类型">
          <el-select v-model="filters.type" placeholder="全部" clearable style="width: 120px">
            <el-option label="单选题" value="single" />
            <el-option label="多选题" value="multiple" />
            <el-option label="判断题" value="judge" />
            <el-option label="填空题" value="fill" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="filters.difficulty" placeholder="全部" clearable style="width: 100px">
            <el-option label="简单" value="easy" />
            <el-option label="中等" value="medium" />
            <el-option label="困难" value="hard" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="filters.category" placeholder="请输入分类" clearable style="width: 150px" />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="搜索题目" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="Search" @click="handleSearch">搜索</el-button>
          <el-button icon="Refresh" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table
        v-loading="loading"
        :data="tableData"
        border
        stripe
        @selection-change="handleSelectionChange"
        @sort-change="handleSortChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" sortable="custom" />
        <el-table-column prop="content" label="题目内容" min-width="300" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="handlePreview(row)">{{ row.content }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="typeTagMap[row.type]">{{ typeMap[row.type] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="100">
          <template #default="{ row }">
            <el-tag :type="diffTagMap[row.difficulty]">{{ diffMap[row.difficulty] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="120" />
        <el-table-column prop="createdAt" label="创建时间" width="180" sortable="custom" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="primary" link icon="View" @click="handlePreview(row)">预览</el-button>
            <el-button type="danger" link icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-area">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 预览弹窗 -->
    <el-dialog v-model="previewVisible" title="题目预览" width="600px">
      <QuestionPreview v-if="previewData" :question="previewData" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import QuestionPreview from '@/components/QuestionPreview.vue'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const selectedIds = ref([])
const previewVisible = ref(false)
const previewData = ref(null)

const filters = reactive({
  type: '',
  difficulty: '',
  category: '',
  keyword: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const sortParams = reactive({
  prop: '',
  order: ''
})

const typeMap = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题' }
const typeTagMap = { single: '', multiple: 'success', judge: 'warning', fill: 'danger' }
const diffMap = { easy: '简单', medium: '中等', hard: '困难' }
const diffTagMap = { easy: 'success', medium: 'warning', hard: 'danger' }

// 模拟数据
const mockData = Array.from({ length: 86 }, (_, i) => ({
  id: i + 1,
  content: `这是一道测试题目的内容，编号为 ${i + 1}，用于展示题目列表功能。`,
  type: ['single', 'multiple', 'judge', 'fill'][i % 4],
  difficulty: ['easy', 'medium', 'hard'][i % 3],
  category: ['数学', '英语', '物理', '化学', '语文'][i % 5],
  createdAt: '2024-06-' + String(20 - (i % 20)).padStart(2, '0') + ' 10:00:00'
}))

const fetchData = () => {
  loading.value = true
  setTimeout(() => {
    let data = [...mockData]
    if (filters.type) data = data.filter(d => d.type === filters.type)
    if (filters.difficulty) data = data.filter(d => d.difficulty === filters.difficulty)
    if (filters.category) data = data.filter(d => d.category.includes(filters.category))
    if (filters.keyword) data = data.filter(d => d.content.includes(filters.keyword))

    pagination.total = data.length
    const start = (pagination.page - 1) * pagination.pageSize
    tableData.value = data.slice(start, start + pagination.pageSize)
    loading.value = false
  }, 300)
}

fetchData()

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  filters.type = ''
  filters.difficulty = ''
  filters.category = ''
  filters.keyword = ''
  handleSearch()
}

const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.id)
}

const handleSortChange = ({ prop, order }) => {
  sortParams.prop = prop
  sortParams.order = order
  fetchData()
}

const handleAdd = () => {
  ElMessage.info('新增题目功能开发中')
}

const goToImport = () => {
  router.push('/questions/import')
}

const handleEdit = (row) => {
  ElMessage.info(`编辑题目 ID: ${row.id}`)
}

const handlePreview = (row) => {
  previewData.value = row
  previewVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定删除该题目吗？', '提示', { type: 'warning' }).then(() => {
    ElMessage.success('删除成功')
    fetchData()
  })
}

const handleBatchDelete = () => {
  ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 道题目吗？`, '提示', { type: 'warning' }).then(() => {
    ElMessage.success('批量删除成功')
    fetchData()
  })
}
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.filter-form {
  margin-bottom: 16px;
}

.pagination-area {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
