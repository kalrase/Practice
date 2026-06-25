<template>
  <div class="page mine-page">
    <van-nav-bar title="我的" fixed placeholder />

    <div class="user-card">
      <div class="avatar">
        <van-icon name="user-o" size="40" color="#fff" />
      </div>
      <div class="user-info">
        <h3>{{ userStore.isLoggedIn ? (userStore.userInfo?.username || '用户') : '未登录' }}</h3>
        <p v-if="userStore.isLoggedIn">{{ userStore.userInfo?.email || '在线答题系统' }}</p>
      </div>
      <van-button
        v-if="!userStore.isLoggedIn"
        type="primary"
        size="small"
        round
        @click="goLogin"
      >
        登录
      </van-button>
    </div>

    <div class="menu-section">
      <van-cell-group inset>
        <van-cell title="答题记录" icon="records" is-link @click="goToRecords" />
        <van-cell title="错题本" icon="warn-o" is-link @click="goToWrongQuestions" />
        <van-cell title="收藏题目" icon="star-o" is-link @click="goToFavorites" />
      </van-cell-group>
    </div>

    <div class="menu-section">
      <van-cell-group inset>
        <van-cell title="修改密码" icon="lock" is-link @click="showPasswordDialog = true" />
      </van-cell-group>
    </div>

    <div v-if="userStore.isLoggedIn" class="logout-section">
      <van-button plain block type="danger" round @click="onLogout">
        退出登录
      </van-button>
    </div>

    <!-- 修改密码对话框 -->
    <van-popup v-model:show="showPasswordDialog" position="bottom" round>
      <div class="password-dialog">
        <div class="dialog-header">
          <h3>修改密码</h3>
          <van-icon name="cross" @click="showPasswordDialog = false" />
        </div>
        <van-form @submit="onChangePassword">
          <van-cell-group inset>
            <van-field
              v-model="passwordForm.oldPassword"
              type="password"
              label="原密码"
              placeholder="请输入原密码"
              :rules="[{ required: true, message: '请输入原密码' }]"
            />
            <van-field
              v-model="passwordForm.newPassword"
              type="password"
              label="新密码"
              placeholder="请输入新密码"
              :rules="[
                { required: true, message: '请输入新密码' },
                { validator: v => v.length >= 6, message: '密码至少6位' }
              ]"
            />
            <van-field
              v-model="passwordForm.confirmPassword"
              type="password"
              label="确认密码"
              placeholder="请再次输入新密码"
              :rules="[
                { required: true, message: '请确认密码' },
                { validator: v => v === passwordForm.newPassword, message: '两次密码不一致' }
              ]"
            />
          </van-cell-group>
          <div class="dialog-footer">
            <van-button type="primary" block native-type="submit" :loading="changingPassword">
              确认修改
            </van-button>
          </div>
        </van-form>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { showToast, showConfirmDialog } from 'vant'
import { changePassword } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const showPasswordDialog = ref(false)
const changingPassword = ref(false)
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

function goLogin() {
  router.push('/login')
}

function goToRecords() {
  router.push('/records')
}

function goToWrongQuestions() {
  router.push('/wrong-questions')
}

function goToFavorites() {
  router.push('/favorite-questions')
}

async function onChangePassword() {
  changingPassword.value = true
  try {
    await changePassword({
      old_password: passwordForm.oldPassword,
      new_password: passwordForm.newPassword
    })
    showToast('密码修改成功')
    showPasswordDialog.value = false
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
  } catch (error) {
    showToast(error.response?.data?.detail || '修改失败')
  } finally {
    changingPassword.value = false
  }
}

async function onLogout() {
  try {
    await showConfirmDialog({
      title: '退出登录',
      message: '确定退出登录吗？'
    })
    userStore.logout()
    showToast('已退出登录')
    router.replace('/login')
  } catch {
    // 取消
  }
}
</script>

<style lang="scss" scoped>
.mine-page {
  background-color: #f7f8fa;
  min-height: 100vh;
}

.user-card {
  background: linear-gradient(135deg, #1989fa 0%, #3b82f6 100%);
  padding: 32px 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  color: #fff;

  .avatar {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .user-info {
    flex: 1;

    h3 {
      font-size: 18px;
      font-weight: 600;
      margin-bottom: 4px;
    }

    p {
      font-size: 13px;
      opacity: 0.8;
    }
  }
}

.menu-section {
  margin: 16px 0;
}

.logout-section {
  padding: 24px 16px;
}

.password-dialog {
  padding: 16px;

  .dialog-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    h3 {
      font-size: 16px;
      font-weight: 600;
    }
  }

  .dialog-footer {
    margin-top: 16px;
  }
}
</style>
