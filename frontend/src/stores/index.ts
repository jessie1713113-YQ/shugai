/**
 * Pinia 状态管理
 * 全局状态：认证信息、用户数据
 * 100% 对应原 Django session/user 体系
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_superuser ?? false)
  const username = computed(() => user.value?.username ?? '')

  async function login(payload: { username: string; password: string }) {
    const res = await authApi.login(payload)
    const data = res.data.data  // 统一格式: {success, message, data: {access_token, user}}
    token.value = data.access_token
    user.value = data.user
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data.user))
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  async function fetchProfile() {
    const res = await authApi.profile()
    user.value = res.data.data
    localStorage.setItem('user', JSON.stringify(user.value))
  }

  return { token, user, isLoggedIn, isAdmin, username, login, logout, fetchProfile }
})