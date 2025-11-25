import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 30000
})

// 标记是否已经处理了登录过期
let isHandlingLoginExpired = false

// 请求拦截器
request.interceptors.request.use(
  config => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response) {
      const { status, config } = error.response
      
      // 判断是否是登录请求
      const isLoginRequest = config.url.includes('/login')
      
      switch (status) {
        case 401:
          // 如果是登录请求失败，不显示"登录已过期"
          if (!isLoginRequest && !isHandlingLoginExpired) {
            isHandlingLoginExpired = true
            
            // 立即清理用户信息和跳转
            const userStore = useUserStore()
            userStore.userLogout()
            
            // 如果已经在登录页，不显示提示
            if (router.currentRoute.value.path !== '/login') {
              ElMessageBox.alert('您的登录已过期，请重新登录', '提示', {
                confirmButtonText: '确定',
                type: 'warning',
                showClose: false,
                callback: () => {
                  router.push('/login').then(() => {
                    // 跳转完成后重置标记
                    setTimeout(() => {
                      isHandlingLoginExpired = false
                    }, 1000)
                  })
                }
              })
            } else {
              // 已经在登录页，直接重置标记
              setTimeout(() => {
                isHandlingLoginExpired = false
              }, 1000)
            }
          }
          // 登录请求的错误由组件自己处理
          break
        case 403:
          ElMessage.error('没有权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 500:
          ElMessage.error('服务器错误')
          break
        default:
          // 只在非登录请求时显示通用错误
          if (!isLoginRequest) {
            ElMessage.error(error.response.data.message || '请求失败')
          }
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时，请稍后重试')
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    return Promise.reject(error)
  }
)

export default request
