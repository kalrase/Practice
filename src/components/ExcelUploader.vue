<template>
  <div class="excel-uploader">
    <el-upload
      ref="uploadRef"
      class="upload-area"
      drag
      :auto-upload="false"
      :limit="1"
      accept=".xlsx,.xls"
      :on-change="handleFileChange"
      :on-exceed="handleExceed"
      :on-remove="handleRemove"
    >
      <el-icon class="el-icon--upload"><Upload /></el-icon>
      <div class="el-upload__text">
        将文件拖到此处，或<em>点击上传</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">
          仅支持 .xlsx / .xls 格式文件，文件大小不超过 10MB
        </div>
      </template>
    </el-upload>

    <div v-if="parsedData.length > 0" class="parsed-info">
      <el-alert
        :title="`已解析 ${parsedData.length} 条数据`"
        type="success"
        :closable="false"
        show-icon
      />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'

const emit = defineEmits(['upload-success'])

const uploadRef = ref(null)
const parsedData = ref([])

const handleFileChange = (file) => {
  const isValidType = file.raw.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
    file.raw.type === 'application/vnd.ms-excel'

  if (!isValidType) {
    ElMessage.error('仅支持 .xlsx / .xls 格式文件')
    uploadRef.value.clearFiles()
    return
  }

  const isLt10M = file.raw.size / 1024 / 1024 < 10
  if (!isLt10M) {
    ElMessage.error('文件大小不能超过 10MB')
    uploadRef.value.clearFiles()
    return
  }

  parseExcel(file.raw)
}

const handleExceed = () => {
  ElMessage.warning('只能上传一个文件，请先移除已上传的文件')
}

const handleRemove = () => {
  parsedData.value = []
}

const parseExcel = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    try {
      const data = new Uint8Array(e.target.result)
      const workbook = XLSX.read(data, { type: 'array' })
      const firstSheet = workbook.Sheets[workbook.SheetNames[0]]
      const jsonData = XLSX.utils.sheet_to_json(firstSheet, { header: 1 })

      if (jsonData.length < 2) {
        ElMessage.error('Excel文件为空或格式不正确')
        return
      }

      const headers = jsonData[0]
      const rows = jsonData.slice(1)

      const result = rows
        .filter(row => row.some(cell => cell !== undefined && cell !== ''))
        .map(row => {
          const item = {}
          headers.forEach((header, index) => {
            const key = mapHeaderToKey(header)
            if (key) {
              item[key] = row[index] || ''
            }
          })
          return item
        })

      if (result.length === 0) {
        ElMessage.error('未解析到有效数据')
        return
      }

      parsedData.value = result
      emit('upload-success', result)
      ElMessage.success(`成功解析 ${result.length} 条数据`)
    } catch (error) {
      ElMessage.error('文件解析失败，请检查文件格式')
      console.error('Excel parse error:', error)
    }
  }
  reader.readAsArrayBuffer(file)
}

const mapHeaderToKey = (header) => {
  const map = {
    '题目内容': 'content',
    '题目类型': 'type',
    '类型': 'type',
    '选项A': 'optionA',
    'A': 'optionA',
    '选项B': 'optionB',
    'B': 'optionB',
    '选项C': 'optionC',
    'C': 'optionC',
    '选项D': 'optionD',
    'D': 'optionD',
    '答案': 'answer',
    '难度': 'difficulty',
    '分类': 'category',
    '解析': 'analysis'
  }
  return map[header] || null
}
</script>

<style scoped>
.upload-area {
  width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
  width: 100%;
  height: 200px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.parsed-info {
  margin-top: 16px;
}
</style>
