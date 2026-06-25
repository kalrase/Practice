<template>
  <div class="settings-page">
    <el-card>
      <template #header>
        <span>系统设置</span>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 基本设置 -->
        <el-tab-pane label="基本设置" name="basic">
          <el-form
            ref="basicFormRef"
            :model="basicForm"
            label-width="120px"
            style="max-width: 600px; margin-top: 20px"
          >
            <el-form-item label="系统名称">
              <el-input v-model="basicForm.siteName" />
            </el-form-item>
            <el-form-item label="系统描述">
              <el-input v-model="basicForm.siteDesc" type="textarea" :rows="3" />
            </el-form-item>
            <el-form-item logo="Logo">
              <el-upload
                class="logo-uploader"
                action="#"
                :show-file-list="false"
                :auto-upload="false"
              >
                <el-button type="primary">上传Logo</el-button>
              </el-upload>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSaveBasic">保存设置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 考试设置 -->
        <el-tab-pane label="考试设置" name="exam">
          <el-form
            :model="examForm"
            label-width="150px"
            style="max-width: 600px; margin-top: 20px"
          >
            <el-form-item label="默认考试时长">
              <el-input-number v-model="examForm.defaultTimeLimit" :min="10" :max="300" :step="10" />
              <span style="margin-left: 8px; color: #909399">分钟</span>
            </el-form-item>
            <el-form-item label="默认及格分数">
              <el-input-number v-model="examForm.defaultPassScore" :min="0" :max="100" />
              <span style="margin-left: 8px; color: #909399">分</span>
            </el-form-item>
            <el-form-item label="允许重考次数">
              <el-input-number v-model="examForm.maxAttempts" :min="1" :max="10" />
              <span style="margin-left: 8px; color: #909399">次</span>
            </el-form-item>
            <el-form-item label="提交后显示答案">
              <el-switch v-model="examForm.showAnswerAfterSubmit" />
            </el-form-item>
            <el-form-item label="随机题目顺序">
              <el-switch v-model="examForm.randomQuestionOrder" />
            </el-form-item>
            <el-form-item label="随机选项顺序">
              <el-switch v-model="examForm.randomOptionOrder" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSaveExam">保存设置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 邮件设置 -->
        <el-tab-pane label="邮件设置" name="email">
          <el-form
            :model="emailForm"
            label-width="120px"
            style="max-width: 600px; margin-top: 20px"
          >
            <el-form-item label="SMTP服务器">
              <el-input v-model="emailForm.smtpHost" placeholder="smtp.example.com" />
            </el-form-item>
            <el-form-item label="SMTP端口">
              <el-input-number v-model="emailForm.smtpPort" :min="1" :max="65535" />
            </el-form-item>
            <el-form-item label="发件人邮箱">
              <el-input v-model="emailForm.fromEmail" placeholder="noreply@example.com" />
            </el-form-item>
            <el-form-item label="邮箱密码">
              <el-input v-model="emailForm.password" type="password" show-password />
            </el-form-item>
            <el-form-item label="启用SSL">
              <el-switch v-model="emailForm.enableSSL" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSaveEmail">保存设置</el-button>
              <el-button @click="handleTestEmail">发送测试邮件</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 存储设置 -->
        <el-tab-pane label="存储设置" name="storage">
          <el-form
            :model="storageForm"
            label-width="120px"
            style="max-width: 600px; margin-top: 20px"
          >
            <el-form-item label="存储类型">
              <el-radio-group v-model="storageForm.type">
                <el-radio value="local">本地存储</el-radio>
                <el-radio value="oss">阿里云OSS</el-radio>
                <el-radio value="cos">腾讯云COS</el-radio>
              </el-radio-group>
            </el-form-item>
            <template v-if="storageForm.type !== 'local'">
              <el-form-item label="AccessKey">
                <el-input v-model="storageForm.accessKey" />
              </el-form-item>
              <el-form-item label="SecretKey">
                <el-input v-model="storageForm.secretKey" type="password" show-password />
              </el-form-item>
              <el-form-item label="Bucket">
                <el-input v-model="storageForm.bucket" />
              </el-form-item>
              <el-form-item label="Region">
                <el-input v-model="storageForm.region" />
              </el-form-item>
            </template>
            <el-form-item>
              <el-button type="primary" @click="handleSaveStorage">保存设置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'

const activeTab = ref('basic')

const basicForm = reactive({
  siteName: '题库管理系统',
  siteDesc: '在线题库管理与考试系统'
})

const examForm = reactive({
  defaultTimeLimit: 90,
  defaultPassScore: 60,
  maxAttempts: 3,
  showAnswerAfterSubmit: true,
  randomQuestionOrder: false,
  randomOptionOrder: false
})

const emailForm = reactive({
  smtpHost: '',
  smtpPort: 465,
  fromEmail: '',
  password: '',
  enableSSL: true
})

const storageForm = reactive({
  type: 'local',
  accessKey: '',
  secretKey: '',
  bucket: '',
  region: ''
})

const handleSaveBasic = () => {
  ElMessage.success('基本设置保存成功')
}

const handleSaveExam = () => {
  ElMessage.success('考试设置保存成功')
}

const handleSaveEmail = () => {
  ElMessage.success('邮件设置保存成功')
}

const handleTestEmail = () => {
  ElMessage.success('测试邮件已发送')
}

const handleSaveStorage = () => {
  ElMessage.success('存储设置保存成功')
}
</script>

<style scoped>
</style>
