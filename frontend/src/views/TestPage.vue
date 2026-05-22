<template>
  <div class="test-page">
    <h1>测试页面</h1>
    <p>如果你能看到这个页面，说明路由工作正常。</p>

    <div class="test-section">
      <h2>用户信息</h2>
      <p>Token: {{ hasToken }}</p>
      <p>用户名: {{ user.username }}</p>
      <p>角色: {{ user.role }}</p>
    </div>

    <div class="test-section">
      <h2>操作按钮</h2>
      <el-button type="primary" @click="testLogin">测试登录</el-button>
      <el-button type="danger" @click="testLogout">测试退出</el-button>
    </div>

    <div class="test-section">
      <h2>调试信息</h2>
      <pre>{{ debugInfo }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../store/auth'

const authStore = useAuthStore()

const user = computed(() => authStore.user)
const hasToken = computed(() => !!authStore.token)
const debugInfo = ref({})

onMounted(() => {
  debugInfo.value = {
    localStorageToken: localStorage.getItem('token'),
    localStorageUser: localStorage.getItem('user'),
    authStoreUser: authStore.user,
    authStoreToken: authStore.token
  }
})

const testLogin = async () => {
  try {
    await authStore.login('admin', 'admin123')
    alert('登录成功')
    debugInfo.value = {
      localStorageToken: localStorage.getItem('token'),
      localStorageUser: localStorage.getItem('user'),
      authStoreUser: authStore.user,
      authStoreToken: authStore.token
    }
  } catch (error) {
    alert('登录失败: ' + error.message)
  }
}

const testLogout = () => {
  authStore.clearAuth()
  alert('退出成功')
  debugInfo.value = {
    localStorageToken: localStorage.getItem('token'),
    localStorageUser: localStorage.getItem('user'),
    authStoreUser: authStore.user,
    authStoreToken: authStore.token
  }
}
</script>

<style scoped>
.test-page {
  padding: 20px;
}

.test-section {
  background: #f5f7fa;
  padding: 20px;
  margin: 20px 0;
  border-radius: 8px;
}

pre {
  background: #fff;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>