import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))

  // 初始化时打印日志
  console.log('Auth store initialized:', {
    token: token.value,
    user: user.value,
    localStorageToken: localStorage.getItem('token'),
    localStorageUser: localStorage.getItem('user')
  })

  function setAuth(tokenValue, userData) {
    console.log('setAuth called with:', { tokenValue, userData })
    token.value = tokenValue
    user.value = userData
    localStorage.setItem('token', tokenValue)
    localStorage.setItem('user', JSON.stringify(userData))
    axios.defaults.headers.common['Authorization'] = `Bearer ${tokenValue}`
    console.log('Auth set. User value:', user.value)
    console.log('localStorage user:', localStorage.getItem('user'))
  }

  function clearAuth() {
    console.log('Clearing auth...')
    token.value = ''
    user.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    delete axios.defaults.headers.common['Authorization']
    console.log('Auth cleared. Current state:', {
      token: token.value,
      user: user.value,
      localStorageToken: localStorage.getItem('token'),
      localStorageUser: localStorage.getItem('user')
    })
  }

  async function login(username, password) {
    try {
      const response = await axios.post('/api/v1/user/login', null, {
        params: {
          username,
          password
        }
      })
      setAuth(response.data.access_token, response.data.user)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async function register(userData) {
    try {
      const response = await axios.post('/api/v1/user/register', userData, {
        headers: {
          'Content-Type': 'application/json'
        }
      })
      return response.data
    } catch (error) {
      throw error
    }
  }

  async function updateProfile(profileData) {
    try {
      const response = await axios.put('/api/v1/user/me', profileData)
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    token,
    user,
    login,
    register,
    updateProfile,
    clearAuth
  }
})