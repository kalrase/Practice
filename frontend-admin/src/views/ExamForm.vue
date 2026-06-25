<template>
  <div class="exam-form">
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑试卷' : '创建试卷' }}</span>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="试卷名称" prop="title">
          <el-input v-model="form.title" placeholder="请输入试卷名称" />
        </el-form-item>
        <el-form-item label="试卷描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入试卷描述" />
        </el-form-item>
        <el-form-item label="考试时长" prop="duration">
          <el-input-number v-model="form.duration" :min="1" :max="300" />
          <span style="margin-left: 10px">分钟</span>
        </el-form-item>
        <el-form-item label="抽题数量" prop="question_count">
          <el-input-number v-model="form.question_count" :min="1" :max="200" />
          <span style="margin-left: 10px">题</span>
        </el-form-item>
        <el-form-item label="访问类型" prop="need_login">
          <el-radio-group v-model="form.need_login">
            <el-radio :value="false">开放访问（无需登录）</el-radio>
            <el-radio :value="true">需要登录</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="试卷状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            {{ isEdit ? '保存修改' : '创建试卷' }}
          </el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getExam, createExam, updateExam } from '../api/exam'

const route = useRoute()
const router = useRouter()
const formRef = ref(null)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)

const form = ref({
  title: '',
  description: '',
  duration: 60,
  question_count: 10,
  need_login: false,
  is_active: true
})

const rules = {
  title: [{ required: true, message: '请输入试卷名称', trigger: 'blur' }],
  duration: [{ required: true, message: '请设置考试时长', trigger: 'blur' }],
  question_count: [{ required: true, message: '请设置抽题数量', trigger: 'blur' }]
}

onMounted(async () => {
  if (isEdit.value) {
    try {
      const res = await getExam(route.params.id)
      form.value = res
    } catch (error) {
      console.error('获取试卷信息失败:', error)
      ElMessage.error('获取试卷信息失败')
      router.back()
    }
  }
})

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    submitting.value = true

    if (isEdit.value) {
      await updateExam(route.params.id, form.value)
      ElMessage.success('修改成功')
    } else {
      await createExam(form.value)
      ElMessage.success('创建成功')
    }
    router.push('/exams')
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitting.value = false
  }
}
</script>
