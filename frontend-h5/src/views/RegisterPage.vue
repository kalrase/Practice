<template>
  <div class="page register-page">
    <van-nav-bar title="注册" left-arrow @click-left="goBack" fixed placeholder />

    <div class="register-header">
      <div class="logo">
        <van-icon name="user-add" size="48" color="#1989fa" />
      </div>
      <h2>创建账号</h2>
      <p>注册后参与更多考试</p>
    </div>

    <div class="register-form">
      <van-form @submit="onSubmit">
        <van-cell-group inset>
          <van-field
            v-model="form.username"
            name="username"
            label="用户名"
            placeholder="请输入用户名"
            :rules="[
              { required: true, message: '请输入用户名' },
              { pattern: /^[a-zA-Z0-9_]{4,16}$/, message: '用户名为4-16位字母、数字或下划线' }
            ]"
            clearable
          />
          <van-field
            v-model="form.nickname"
            name="nickname"
            label="昵称"
            placeholder="请输入昵称"
            :rules="[{ required: true, message: '请输入昵称' }]"
            clearable
          />
          <van-field
            v-model="form.password"
            type="password"
            name="password"
            label="密码"
            placeholder="请输入密码"
            :rules="[
              { required: true, message: '请输入密码' },
              { validator: v => v.length >= 6, message: '密码至少6位' }
            ]"
            clearable
          />
          <van-field
            v-model="form.confirmPassword"
            type="password"
            name="confirmPassword"
            label="确认密码"
            placeholder="请再次输入密码"
            :rules="[
              { required: true, message: '请确认密码' },
              { validator: v => v === form.password, message: '两次密码不一致' }
            ]"
            clearable
          />
        </van-cell-group>

        <div class="form-actions">
          <van-button
            round
            block
            type="primary"
            native-type="submit"
            :loading="loading"
          >
            注册
          </van-button>
        </div>
      </van-form>

      <div class="register-footer">
        <span>已有账号？</span>
        <router-link to="/login" class="link">去登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { showToast } from 'vant'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const form = reactive({
  username: '',
  nickname: '',
  password: '',
  confirmPassword: ''
})

async function onSubmit() {
  loading.value = true
  try {
    const result = await userStore.register({
      username: form.username,
      nickname: form.nickname,
      password: form.password
    })
    if (result.success) {
      showToast('注册成功')
      // 获取重定向地址
      const redirect = route.query.redirect || '/'
      router.replace(redirect)
    } else {
      showToast(result.message || '注册失败')
    }
  } catch (error) {
    showToast('注册失败')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}
</script>

<style lang="scss" scoped>
.register-page {
  background-color: #f7f8fa;
  min-height: 100vh;
}

.register-header {
  text-align: center;
  padding: 40px 0 32px;

  .logo {
    margin-bottom: 16px;
  }

  h2 {
    font-size: 22px;
    font-weight: 600;
    color: #323233;
    margin-bottom: 8px;
  }

  p {
    font-size: 14px;
    color: #969799;
  }
}

.register-form {
  padding: 0 16px;

  .form-actions {
    margin: 24px 0;
  }
}

.register-footer {
  text-align: center;
  font-size: 14px;
  color: #969799;

  .link {
    color: #1989fa;
    margin-left: 4px;
  }
}
</style>
