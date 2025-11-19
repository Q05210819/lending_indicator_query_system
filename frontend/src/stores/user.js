import { defineStore } from 'pinia'
import { ref } from 'vue'
import { login, logout, getUserInfo } from '@/api/user'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(null)
  const menus = ref([])

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUser = (userData) => {
    user.value = userData
  }

  const setMenus = (menuData) => {
    menus.value = menuData
  }

  const userLogin = async (credentials) => {
    const res = await login(credentials)
    setToken(res.access)
    setUser(res.user)
    return res
  }

  const userLogout = async () => {
    try {
      await logout()
    } catch (error) {
      // 忽略登出接口错误
    }
    token.value = ''
    user.value = null
    menus.value = []
    localStorage.removeItem('token')
  }

  const fetchUserInfo = async () => {
    const res = await getUserInfo()
    setUser(res)
    return res
  }

  return {
    token,
    user,
    menus,
    setToken,
    setUser,
    setMenus,
    userLogin,
    userLogout,
    fetchUserInfo
  }
})
