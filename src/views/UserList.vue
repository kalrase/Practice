<template>
  <div class="user-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-button type="primary" icon="Plus" @click="handleAdd">新增用户</el-button>
        </div>
      </template>

      <!-- 筛选 -->
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="用户名">
          <el-input v-model="filters.name" placeholder="搜索用户" clearable style="width: 180px" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="filters.role" placeholder="全部" clearable style="width: 120px">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable style="width: 100px">
            <el-option label="正常" value="active" />
            <el-option label="禁用" value="disabled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="Search" @click="handleSearch">搜索</el-button>
          <el-button icon="Refresh" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table v-loading="loading" :data="tableData" border stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="用户名" width="120">
          <template #default="{ row }">
            <el-link type="primary" @click="goToDetail(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" min-width="200" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="roleTagMap[row.role]">{{ roleMap[row.role] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="examCount" label="答题次数" width="100" />
        <el-table-column prop="avgScore" label="平均分" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-switch
              v-model="row.status"
              active-value="active"
              inactive-value="disabled"
              @change="handleStatusChange(row)"
            />
          </template>
        </el-table-column>
        <el-table-column prop="lastLogin" label="最后登录" width="180" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link icon="View" @click="goToDetail(row.id)">查看</el-button>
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
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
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

const filters = reactive({ name: '', role: '', status: '' })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

const roleMap = { admin: '管理员', teacher: '教师', student: '学生' }
const roleTagMap = { admin: 'danger', teacher: 'warning', student: '' }

const mockData = Array.from({ length: 50 }, (_, i) => ({
  id: i + 1,
  name: ['张三', '李四', '王五', '赵六', '钱七', '孙八', '周九', '吴十'][i % 8],
  email: `user${i + 1}@example.com`,
  role: ['admin', 'teacher', 'student'][i % 3],
  examCount: Math.floor(Math.random() * 30),
  avgScore: Math.floor(Math.random() * 40) + 60,
  status: i % 5 === 0 ? 'disabled' : 'active',
  lastLogin: '2024-06-' + String(20 - (i % 20)).padStart(2, '0') + ' 10:00:00'
}))

const fetchData = () => {
  loading.value = true
  setTimeout(() => {
    let data = [...mockData]
    if (filters.name) data = data.filter(d => d.name.includes(filters.name))
    if (filters.role) data = data.filter(d => d.role === filters.role)
    if (filters.status) data = data.filter(d => d.status === filters.status)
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
  filters.name = ''
  filters.role = ''
  filters.status = ''
  handleSearch()
}

const goToDetail = (id) => router.push(`/users/${id}`)

const handleAdd = () => {
  ElMessage.info('新增用户功能开发中')
}

const handleStatusChange = (row) => {
  ElMessage.success(`用户 ${row.name} 已${row.status === 'active' ? '启用' : '禁用'}`)
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除用户 ${row.name} 吗？`, '提示', { type: 'warning' }).then(() => {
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
