import axios from 'axios'
import { Toast } from 'vant'
import router from '@/router'

const service = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

service.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

service.interceptors.response.use(
  response => {
    // 后端直接返回数据，不需要检查 code 字段
    return response.data
  },
  error => {
    if (error.response) {
      switch (error.response.status) {
        case 401:
          localStorage.removeItem('token')
          router.push('/login')
          Toast.fail('登录已过期，请重新登录')
          break
        case 403:
          Toast.fail('没有权限访问')
          break
        case 404:
          Toast.fail('请求的资源不存在')
          break
        case 500:
          Toast.fail('服务器错误')
          break
        default:
          Toast.fail(error.response.data?.detail || error.message || '请求失败')
      }
    } else {
      Toast.fail('网络连接失败')
    }
    return Promise.reject(error)
  }
)

export default service
