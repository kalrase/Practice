<template>
  <div class="exam-form">
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑试卷' : '创建试卷' }}</span>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        style="max-width: 800px"
      >
        <el-form-item label="试卷名称" prop="title">
          <el-input v-model="form.title" placeholder="请输入试卷名称" />
        </el-form-item>
        <el-form-item label="试卷说明" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="4"
            placeholder="请输入试卷说明"
          />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="考试时长" prop="timeLimit">
              <el-input-number v-model="form.timeLimit" :min="10" :max="300" :step="10" />
              <span style="margin-left: 8px; color: #909399">分钟</span>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="总分" prop="totalScore">
              <el-input-number v-model="form.totalScore" :min="10" :max="1000" :step="10" />
              <span style="margin-left: 8px; color: #909399">分</span>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="及格分数" prop="passScore">
              <el-input-number v-model="form.passScore" :min="0" :max="form.totalScore" :step="5" />
              <span style="margin-left: 8px; color: #909399">分</span>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最大次数" prop="maxAttempts">
              <el-input-number v-model="form.maxAttempts" :min="1" :max="10" />
              <span style="margin-left: 8px; color: #909399">次</span>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="开始时间" prop="startTime">
          <el-date-picker
            v-model="form.startTime"
            type="datetime"
            placeholder="选择开始时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束时间" prop="endTime">
          <el-date-picker
            v-model="form.endTime"
            type="datetime"
            placeholder="选择结束时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="试卷状态">
          <el-radio-group v-model="form.status">
            <el-radio value="draft">草稿</el-radio>
            <el-radio value="published">立即发布</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '创建试卷' }}
          </el-button>
          <el-button @click="handleCancel">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const formRef = ref(null)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)

const form = reactive({
  title: '',
  description: '',
  timeLimit: 90,
  totalScore: 100,
  passScore: 60,
  maxAttempts: 1,
  startTime: '',
  endTime: '',
  status: 'draft'
})

const rules = {
  title: [{ required: true, message: '请输入试卷名称', trigger: 'blur' }],
  timeLimit: [{ required: true, message: '请设置考试时长', trigger: 'change' }],
  totalScore: [{ required: true, message: '请设置总分', trigger: 'change' }],
  passScore: [{ required: true, message: '请设置及格分数', trigger: 'change' }]
}

const handleSubmit = async () => {
  await formRef.value.validate()
  submitting.value = true

  try {
    await new Promise(resolve => setTimeout(resolve, 500))
    ElMessage.success(isEdit.value ? '修改成功' : '创建成功')
    router.push('/exams')
  } catch (error) {
    ElMessage.error('操作失败')
  } finally {
    submitting.value = false
  }
}

const handleCancel = () => {
  router.push('/exams')
}
</script>

<style scoped>
</style>
