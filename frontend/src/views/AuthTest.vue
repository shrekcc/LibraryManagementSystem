<template>
  <div class="auth-test">
    <h1>认证状态测试</h1>
    <div class="info-card">
      <h3>当前用户状态：</h3>
      <pre>{{ user }}</pre>
    </div>
    <div class="info-card">
      <h3>本地存储的token：</h3>
      <pre>{{ localStorage.getItem('token') }}</pre>
    </div>
    <div class="info-card">
      <h3>本地存储的user：</h3>
      <pre>{{ localStorage.getItem('user') }}</pre>
    </div>
    <el-button type="primary" @click="testLogin">测试登录</el-button>
    <el-button type="danger" @click="testLogout">测试退出</el-button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '../store/auth'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const user = ref({})

user.value = authStore.user

const testLogin = async () => {
  try {
    const response = await axios.post('/api/v1/user/login', null, {
      params: {
        username: 'admin',
        password: 'admin123'
      }
    })
    authStore.setAuth(response.data.access_token, response.data.user)
    ElMessage.success('登录成功')
    user.value = authStore.user
  } catch (error) {
    ElMessage.error('登录失败')
  }
}

const testLogout = () => {
  authStore.clearAuth()
  ElMessage.success('退出成功')
  user.value = authStore.user
}
</script>

<style scoped>
.auth-test {
  padding: 20px;
}

.info-card {
  background: #f5f7fa;
  padding: 15px;
  margin: 10px 0;
  border-radius: 4px;
}

.info-card h3 {
  margin: 0 0 10px 0;
}

pre {
  background: #fff;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>