import { defineStore } from 'pinia'
import { ref } from 'vue'
import { login, logout, getUserInfo } from '@/api/user'

export const useUserStore = defineStore('user', () => {
  // 从 localStorage 恢复用户信息
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const menus = ref(JSON.parse(localStorage.getItem('menus') || '[]'))

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUser = (userData) => {
    user.value = userData
    // 持久化用户信息到 localStorage
    if (userData) {
      localStorage.setItem('user', JSON.stringify(userData))
    } else {
      localStorage.removeItem('user')
    }
  }

  const setMenus = (menuData) => {
    menus.value = menuData
    // 持久化菜单信息到 localStorage
    if (menuData) {
      localStorage.setItem('menus', JSON.stringify(menuData))
    } else {
      localStorage.removeItem('menus')
    }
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
    localStorage.removeItem('user')
    localStorage.removeItem('menus')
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
