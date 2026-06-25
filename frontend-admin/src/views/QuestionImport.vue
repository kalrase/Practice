<template>
  <div class="question-import">
    <el-card>
      <template #header>
        <span>导入题库</span>
      </template>

      <el-alert
        title="Excel模板说明"
        type="info"
        :closable="false"
        style="margin-bottom: 20px"
      >
        <template #default>
          <p>请按照以下格式准备Excel文件：</p>
          <ul>
            <li>A列：题目类型（单选/多选）</li>
            <li>B列：题目内容</li>
            <li>C列：选项A</li>
            <li>D列：选项B</li>
            <li>E列：选项C</li>
            <li>F列：选项D</li>
            <li>G列：正确答案（单选：A/B/C/D，多选：AB/AC/AD等）</li>
            <li>H列：分值（可选，默认1分）</li>
          </ul>
          <el-button type="primary" link @click="downloadTemplate">下载模板</el-button>
        </template>
      </el-alert>

      <el-upload
        class="upload-area"
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        :file-list="fileList"
        accept=".xlsx,.xls"
        :limit="1"
      >
        <el-icon class="el-icon--upload"><Upload /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 .xlsx / .xls 文件
          </div>
        </template>
      </el-upload>

      <div class="action-bar" v-if="fileList.length > 0">
        <el-button type="primary" :loading="importing" @click="handleImport">
          开始导入
        </el-button>
        <el-button @click="handlePreview">预览数据</el-button>
      </div>

      <!-- 导入结果 -->
      <el-card v-if="importResult" style="margin-top: 20px">
        <template #header>
          <span>导入结果</span>
        </template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="成功数量">
            <el-tag type="success">{{ importResult.success }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="失败数量">
            <el-tag type="danger">{{ importResult.failed }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
        <div v-if="importResult.errors && importResult.errors.length > 0" style="margin-top: 10px">
          <p>错误信息：</p>
          <ul>
            <li v-for="(error, index) in importResult.errors" :key="index" style="color: #f56c6c">
              {{ error }}
            </li>
          </ul>
        </div>
      </el-card>

      <!-- 预览数据 -->
      <el-dialog v-model="previewVisible" title="数据预览" width="80%">
        <el-table :data="previewData" style="width: 100%" max-height="400">
          <el-table-column prop="type" label="类型" width="80" />
          <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
          <el-table-column prop="option_a" label="选项A" width="120" />
          <el-table-column prop="option_b" label="选项B" width="120" />
          <el-table-column prop="option_c" label="选项C" width="120" />
          <el-table-column prop="option_d" label="选项D" width="120" />
          <el-table-column prop="answer" label="答案" width="80" />
          <el-table-column prop="score" label="分值" width="80" />
        </el-table>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'
import { importQuestionsData } from '../api/question'

const fileList = ref([])
const importing = ref(false)
const importResult = ref(null)
const previewVisible = ref(false)
const previewData = ref([])
let parsedData = []

const handleFileChange = (file) => {
  fileList.value = [file]
  parseExcel(file.raw)
}

const parseExcel = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    try {
      const data = new Uint8Array(e.target.result)
      const workbook = XLSX.read(data, { type: 'array' })
      const firstSheet = workbook.Sheets[workbook.SheetNames[0]]
      const jsonData = XLSX.utils.sheet_to_json(firstSheet, { header: 1 })

      // 跳过表头，解析数据
      parsedData = jsonData.slice(1).map((row, index) => {
        if (!row || row.length < 7) return null
        return {
          type: row[0] === '多选' || row[0] === 'multiple' ? 'multiple' : 'single',
          content: row[1] || '',
          option_a: row[2] || '',
          option_b: row[3] || '',
          option_c: row[4] || '',
          option_d: row[5] || '',
          answer: (row[6] || '').toUpperCase(),
          score: row[7] ? Number(row[7]) : 1
        }
      }).filter(item => item && item.content)

      console.log('解析到', parsedData.length, '条数据')
    } catch (error) {
      ElMessage.error('Excel文件解析失败')
      console.error(error)
    }
  }
  reader.readAsArrayBuffer(file)
}

const handlePreview = () => {
  previewData.value = parsedData
  previewVisible.value = true
}

const handleImport = async () => {
  if (parsedData.length === 0) {
    ElMessage.warning('没有可导入的数据')
    return
  }

  importing.value = true
  try {
    const res = await importQuestionsData(parsedData)
    importResult.value = {
      success: res.success_count,
      failed: res.fail_count,
      errors: res.errors
    }
    ElMessage.success(`导入完成：成功${res.success_count}条，失败${res.fail_count}条`)
    fileList.value = []
    parsedData = []
  } catch (error) {
    console.error('导入失败:', error)
  } finally {
    importing.value = false
  }
}

const downloadTemplate = () => {
  // 创建模板数据
  const templateData = [
    ['题目类型', '题目内容', '选项A', '选项B', '选项C', '选项D', '正确答案', '分值'],
    ['单选', '以下哪个是中国的首都？', '北京', '上海', '广州', '深圳', 'A', 1],
    ['多选', '以下哪些是水果？', '苹果', '白菜', '香蕉', '胡萝卜', 'AC', 2]
  ]

  const ws = XLSX.utils.aoa_to_sheet(templateData)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, '题库')
  XLSX.writeFile(wb, '题库导入模板.xlsx')
}
</script>

<style scoped>
.upload-area {
  text-align: center;
}

.action-bar {
  margin-top: 20px;
  text-align: center;
}
</style>
