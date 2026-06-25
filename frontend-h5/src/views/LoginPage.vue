<template>
  <div class="page login-page">
    <van-nav-bar title="登录" left-arrow @click-left="goBack" fixed placeholder />

    <div class="login-header">
      <div class="logo">
        <van-icon name="edit" size="48" color="#1989fa" />
      </div>
      <h2>在线答题系统</h2>
      <p>登录后参与更多考试</p>
    </div>

    <div class="login-form">
      <van-form @submit="onSubmit">
        <van-cell-group inset>
          <van-field
            v-model="form.username"
            name="username"
            label="用户名"
            placeholder="请输入用户名"
            :rules="[{ required: true, message: '请输入用户名' }]"
            clearable
          />
          <van-field
            v-model="form.password"
            type="password"
            name="password"
            label="密码"
            placeholder="请输入密码"
            :rules="[{ required: true, message: '请输入密码' }]"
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
            登录
          </van-button>
        </div>
      </van-form>

      <div class="login-footer">
        <span>还没有账号？</span>
        <router-link to="/register" class="link">立即注册</router-link>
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
  password: ''
})

async function onSubmit() {
  loading.value = true
  try {
    const result = await userStore.login(form)
    if (result.success) {
      showToast('登录成功')
      const redirect = route.query.redirect || '/'
      router.replace(redirect)
    } else {
      showToast(result.message || '登录失败')
    }
  } catch (error) {
    showToast('登录失败')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}
</script>

<style lang="scss" scoped>
.login-page {
  background-color: #f7f8fa;
  min-height: 100vh;
}

.login-header {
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

.login-form {
  padding: 0 16px;

  .form-actions {
    margin: 24px 0;
  }
}

.login-footer {
  text-align: center;
  font-size: 14px;
  color: #969799;

  .link {
    color: #1989fa;
    margin-left: 4px;
  }
}
</style>
