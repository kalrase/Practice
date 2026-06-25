<template>
  <div class="question-import">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>导入题库</span>
          <el-button icon="Download" @click="downloadTemplate">下载模板</el-button>
        </div>
      </template>

      <!-- 步骤条 -->
      <el-steps :active="step" finish-status="success" style="margin-bottom: 30px">
        <el-step title="上传文件" />
        <el-step title="数据预览" />
        <el-step title="导入完成" />
      </el-steps>

      <!-- 步骤1：上传文件 -->
      <div v-if="step === 0">
        <ExcelUploader @upload-success="handleUploadSuccess" />
      </div>

      <!-- 步骤2：数据预览 -->
      <div v-if="step === 1">
        <el-alert
          title="请确认以下数据是否正确"
          type="info"
          :closable="false"
          show-icon
          style="margin-bottom: 16px"
        />
        <el-table :data="previewData" border max-height="400">
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column prop="content" label="题目内容" min-width="300" show-overflow-tooltip />
          <el-table-column prop="type" label="类型" width="100">
            <template #default="{ row }">
              <el-tag>{{ typeMap[row.type] || row.type }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="optionA" label="选项A" width="150" show-overflow-tooltip />
          <el-table-column prop="optionB" label="选项B" width="150" show-overflow-tooltip />
          <el-table-column prop="optionC" label="选项C" width="150" show-overflow-tooltip />
          <el-table-column prop="optionD" label="选项D" width="150" show-overflow-tooltip />
          <el-table-column prop="answer" label="答案" width="100" />
          <el-table-column prop="difficulty" label="难度" width="80" />
        </el-table>
        <div style="margin-top: 20px; text-align: right">
          <el-button @click="step = 0">上一步</el-button>
          <el-button type="primary" :loading="importing" @click="handleImport">
            确认导入 ({{ previewData.length }} 条)
          </el-button>
        </div>
      </div>

      <!-- 步骤3：导入完成 -->
      <div v-if="step === 2" class="result-area">
        <el-result
          icon="success"
          title="导入成功"
          :sub-title="`成功导入 ${importResult.success} 道题目，失败 ${importResult.fail} 道`"
        >
          <template #extra>
            <el-button type="primary" @click="goToList">查看题目列表</el-button>
            <el-button @click="resetImport">继续导入</el-button>
          </template>
        </el-result>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import ExcelUploader from '@/components/ExcelUploader.vue'
import * as XLSX from 'xlsx'

const router = useRouter()
const step = ref(0)
const previewData = ref([])
const importing = ref(false)
const importResult = ref({ success: 0, fail: 0 })

const typeMap = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题' }

const handleUploadSuccess = (data) => {
  previewData.value = data
  step.value = 1
}

const handleImport = async () => {
  importing.value = true
  try {
    // 模拟导入
    await new Promise(resolve => setTimeout(resolve, 1500))
    importResult.value = { success: previewData.value.length, fail: 0 }
    step.value = 2
    ElMessage.success('导入成功')
  } catch (error) {
    ElMessage.error('导入失败')
  } finally {
    importing.value = false
  }
}

const goToList = () => {
  router.push('/questions')
}

const resetImport = () => {
  step.value = 0
  previewData.value = []
}

const downloadTemplate = () => {
  const headers = ['题目内容', '题目类型', '选项A', '选项B', '选项C', '选项D', '答案', '难度', '分类']
  const ws = XLSX.utils.aoa_to_sheet([headers])
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, '题目模板')
  XLSX.writeFile(wb, '题目导入模板.xlsx')
  ElMessage.success('模板下载成功')
}
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.result-area {
  padding: 40px 0;
}
</style>
