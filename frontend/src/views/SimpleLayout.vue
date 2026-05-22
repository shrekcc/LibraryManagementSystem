<template>
  <div class="simple-layout">
    <div class="header">
      <h1>图书馆管理系统测试</h1>
      <div class="user-actions">
        <span v-if="user.username">欢迎, {{ user.username }} ({{ user.role }})</span>
        <el-button v-if="hasToken" type="danger" @click="logout">退出登录</el-button>
        <el-button v-else type="primary" @click="login">登录</el-button>
      </div>
    </div>

    <div class="content">
      <h2>功能导航</h2>
      <div class="nav-grid">
        <el-button @click="$router.push('/dashboard')">仪表盘</el-button>
        <el-button @click="$router.push('/books')">图书管理</el-button>
        <el-button @click="$router.push('/users')" v-if="isAdmin">用户管理</el-button>
        <el-button @click="$router.push('/stats')">数据统计</el-button>
        <el-button @click="$router.push('/test')">测试页面</el-button>
      </div>

      <h3>调试信息</h3>
      <div class="debug">
        <p>Token存在: {{ hasToken }}</p>
        <p>用户信息: {{ JSON.stringify(user, null, 2) }}</p>
        <p>本地存储Token: {{ localStorage.getItem('token') }}</p>
        <p>本地存储User: {{ localStorage.getItem('user') }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../store/auth'

const authStore = useAuthStore()

const user = computed(() => authStore.user)
const hasToken = computed(() => !!authStore.token)
const isAdmin = computed(() => user.value.role === 'admin')

onMounted(() => {
  console.log('SimpleLayout mounted')
  console.log('Auth store:', authStore)
})

const login = async () => {
  try {
    await authStore.login('admin', 'admin123')
    alert('登录成功')
  } catch (error) {
    alert('登录失败: ' + error.message)
  }
}

const logout = () => {
  authStore.clearAuth()
  alert('退出成功')
}
</script>

<style scoped>
.simple-layout {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 0;
  border-bottom: 1px solid #eee;
  margin-bottom: 20px;
}

.user-actions {
  display: flex;
  gap: 10px;
  align-items: center;
}

.content {
  margin-top: 20px;
}

.nav-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin: 20px 0;
}

.debug {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin: 20px 0;
}

pre {
  background: white;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>