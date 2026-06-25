<template>
  <div class="exam-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>试卷列表</span>
          <el-button type="primary" icon="Plus" @click="goToCreate">创建试卷</el-button>
        </div>
      </template>

      <!-- 筛选 -->
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="试卷名称">
          <el-input v-model="filters.title" placeholder="搜索试卷" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="草稿" value="draft" />
            <el-option label="已发布" value="published" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="Search" @click="handleSearch">搜索</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table v-loading="loading" :data="tableData" border stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="试卷名称" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="goToDetail(row.id)">{{ row.title }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="questionCount" label="题目数" width="100" />
        <el-table-column prop="totalScore" label="总分" width="80" />
        <el-table-column prop="timeLimit" label="时长(分钟)" width="110" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagMap[row.status]">{{ statusMap[row.status] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="submitCount" label="答题人数" width="100" />
        <el-table-column prop="createdAt" label="创建时间" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link icon="View" @click="goToDetail(row.id)">查看</el-button>
            <el-button type="primary" link icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button
              :type="row.status === 'published' ? 'warning' : 'success'"
              link
              @click="handleToggleStatus(row)"
            >
              {{ row.status === 'published' ? '关闭' : '发布' }}
            </el-button>
            <el-button type="danger" link icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-area">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          layout="total, prev, pager, next"
          @current-change="fetchData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])

const filters = reactive({ title: '', status: '' })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

const statusMap = { draft: '草稿', published: '已发布', closed: '已关闭' }
const statusTagMap = { draft: 'info', published: 'success', closed: 'danger' }

const mockData = Array.from({ length: 25 }, (_, i) => ({
  id: i + 1,
  title: `2024年${['春季', '秋季', '模拟'][i % 3]}${['期末', '期中', '单元'][i % 3]}考试`,
  questionCount: 20 + (i % 5) * 10,
  totalScore: 100,
  timeLimit: 60 + (i % 3) * 30,
  status: ['draft', 'published', 'closed'][i % 3],
  submitCount: Math.floor(Math.random() * 200),
  createdAt: '2024-06-' + String(20 - i).padStart(2, '0') + ' 10:00:00'
}))

const fetchData = () => {
  loading.value = true
  setTimeout(() => {
    let data = [...mockData]
    if (filters.title) data = data.filter(d => d.title.includes(filters.title))
    if (filters.status) data = data.filter(d => d.status === filters.status)
    pagination.total = data.length
    tableData.value = data.slice(0, pagination.pageSize)
    loading.value = false
  }, 300)
}

fetchData()

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const goToCreate = () => router.push('/exams/create')
const goToDetail = (id) => router.push(`/exams/${id}`)

const handleEdit = (row) => {
  ElMessage.info(`编辑试卷: ${row.title}`)
}

const handleToggleStatus = (row) => {
  const action = row.status === 'published' ? '关闭' : '发布'
  ElMessageBox.confirm(`确定${action}该试卷吗？`, '提示', { type: 'warning' }).then(() => {
    row.status = row.status === 'published' ? 'closed' : 'published'
    ElMessage.success(`${action}成功`)
  })
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定删除该试卷吗？', '提示', { type: 'warning' }).then(() => {
    ElMessage.success('删除成功')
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

.filter-form {
  margin-bottom: 16px;
}

.pagination-area {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
