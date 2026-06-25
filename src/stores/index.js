import { defineStore } from 'pinia'
import { ref } from 'vue'

// 用户 store
export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref({
    id: 1,
    name: '管理员',
    role: 'admin',
    avatar: ''
  })

  const setToken = (val) => {
    token.value = val
    localStorage.setItem('token', val)
  }

  const clearToken = () => {
    token.value = ''
    localStorage.removeItem('token')
  }

  const logout = () => {
    clearToken()
    userInfo.value = {}
  }

  return {
    token,
    userInfo,
    setToken,
    clearToken,
    logout
  }
})

// 应用 store
export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const loading = ref(false)

  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  return {
    sidebarCollapsed,
    loading,
    toggleSidebar
  }
})
