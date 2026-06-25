import axios from 'axios'
import { ElMessage } from 'element-plus'

const service = axios.create({
  baseURL: '/api',
  timeout: 15000
})

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code !== 200) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
    return res
  },
  (error) => {
    if (error.response) {
      switch (error.response.status) {
        case 401:
          ElMessage.error('未授权，请重新登录')
          localStorage.removeItem('token')
          window.location.href = '/login'
          break
        case 403:
          ElMessage.error('拒绝访问')
          break
        case 404:
          ElMessage.error('请求资源不存在')
          break
        case 500:
          ElMessage.error('服务器错误')
          break
        default:
          ElMessage.error(error.message)
      }
    } else {
      ElMessage.error('网络错误')
    }
    return Promise.reject(error)
  }
)

export default service

// 题目相关 API
export const questionApi = {
  getList: (params) => service.get('/questions', { params }),
  getById: (id) => service.get(`/questions/${id}`),
  create: (data) => service.post('/questions', data),
  update: (id, data) => service.put(`/questions/${id}`, data),
  delete: (id) => service.delete(`/questions/${id}`),
  import: (data) => service.post('/questions/import', data)
}

// 试卷相关 API
export const examApi = {
  getList: (params) => service.get('/exams', { params }),
  getById: (id) => service.get(`/exams/${id}`),
  create: (data) => service.post('/exams', data),
  update: (id, data) => service.put(`/exams/${id}`, data),
  delete: (id) => service.delete(`/exams/${id}`),
  publish: (id) => service.post(`/exams/${id}/publish`),
  close: (id) => service.post(`/exams/${id}/close`)
}

// 用户相关 API
export const userApi = {
  getList: (params) => service.get('/users', { params }),
  getById: (id) => service.get(`/users/${id}`),
  create: (data) => service.post('/users', data),
  update: (id, data) => service.put(`/users/${id}`, data),
  delete: (id) => service.delete(`/users/${id}`),
  getRecords: (id, params) => service.get(`/users/${id}/records`, { params })
}

// 统计相关 API
export const statsApi = {
  getOverview: () => service.get('/stats/overview'),
  getTrend: (params) => service.get('/stats/trend', { params }),
  getExamRank: () => service.get('/stats/exam-rank'),
  getUserRank: () => service.get('/stats/user-rank')
}

// 认证相关 API
export const authApi = {
  login: (data) => service.post('/auth/login', data),
  logout: () => service.post('/auth/logout'),
  getUserInfo: () => service.get('/auth/user-info')
}
