import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, register as registerApi, getUserInfo as getUserInfoApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const username = computed(() => userInfo.value?.username || '')
  const nickname = computed(() => userInfo.value?.nickname || '未登录')

  function setToken(newToken) {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  function setUserInfo(info) {
    userInfo.value = info
  }

  function clearUser() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  async function login(loginData) {
    try {
      // 后端直接返回 { token: "...", token_type: "bearer" }
      const res = await loginApi(loginData)
      if (res.token) {
        setToken(res.token)
        await fetchUserInfo()
        return { success: true }
      }
      return { success: false, message: '登录失败' }
    } catch (error) {
      return { success: false, message: error.response?.data?.detail || error.message || '登录失败' }
    }
  }

  async function register(registerData) {
    try {
      // 后端直接返回 { token: "...", token_type: "bearer" }
      const res = await registerApi(registerData)
      if (res.token) {
        setToken(res.token)
        await fetchUserInfo()
        return { success: true }
      }
      return { success: false, message: '注册失败' }
    } catch (error) {
      return { success: false, message: error.response?.data?.detail || error.message || '注册失败' }
    }
  }

  async function fetchUserInfo() {
    try {
      // 后端直接返回用户信息对象
      const res = await getUserInfoApi()
      setUserInfo(res)
    } catch (error) {
      console.error('获取用户信息失败:', error)
    }
  }

  function logout() {
    clearUser()
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    username,
    nickname,
    login,
    register,
    fetchUserInfo,
    logout,
    setToken,
    setUserInfo,
    clearUser
  }
})
