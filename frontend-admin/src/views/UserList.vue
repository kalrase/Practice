<template>
  <div class="user-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-input v-model="searchKeyword" placeholder="搜索用户" style="width: 200px" clearable />
        </div>
      </template>

      <el-table :data="users" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="phone" label="手机号" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="handleViewDetail(row)">详情</el-button>
            <el-button size="small" :type="row.is_active ? 'danger' : 'success'" @click="handleToggleStatus(row)">
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadUsers"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 用户详情对话框 -->
    <el-dialog v-model="detailVisible" title="用户详情" width="80%">
      <el-descriptions :column="2" border style="margin-bottom: 20px">
        <el-descriptions-item label="用户名">{{ currentUser.username }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ currentUser.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ currentUser.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="注册时间">{{ currentUser.created_at }}</el-descriptions-item>
      </el-descriptions>

      <h4>答题记录</h4>
      <el-table :data="userAnswers" style="width: 100%; margin-top: 10px">
        <el-table-column prop="exam_title" label="试卷名称" />
        <el-table-column prop="score" label="得分" width="100" />
        <el-table-column prop="total_score" label="总分" width="100" />
        <el-table-column prop="accuracy" label="正确率" width="100">
          <template #default="{ row }">
            {{ row.total_score ? Math.round(row.score / row.total_score * 100) : 0 }}%
          </template>
        </el-table-column>
        <el-table-column prop="duration" label="用时" width="100" />
        <el-table-column prop="completed_at" label="完成时间" width="180" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUsers, updateUser, getUserStats } from '../api/user'

const users = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')

const detailVisible = ref(false)
const currentUser = ref({})
const userAnswers = ref([])

const loadUsers = async () => {
  loading.value = true
  try {
    const res = await getUsers({ page: currentPage.value, page_size: pageSize.value, keyword: searchKeyword.value })
    users.value = res.items || []
    total.value = res.total || 0
  } catch (error) {
    console.error('加载用户失败:', error)
  } finally {
    loading.value = false
  }
}

const handleViewDetail = async (row) => {
  currentUser.value = row
  detailVisible.value = true
  try {
    const res = await getUserStats(row.id)
    userAnswers.value = res.answers || []
  } catch (error) {
    console.error('获取用户详情失败:', error)
  }
}

const handleToggleStatus = async (row) => {
  const action = row.is_active ? '禁用' : '启用'
  try {
    await ElMessageBox.confirm(`确定要${action}该用户吗？`, '提示', { type: 'warning' })
    await updateUser(row.id, { is_active: !row.is_active })
    ElMessage.success(`${action}成功`)
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(`${action}失败:`, error)
    }
  }
}

watch(searchKeyword, () => {
  currentPage.value = 1
  loadUsers()
})

onMounted(loadUsers)
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
