<template>
  <div class="minimal">
    <div class="header">
      <h1>图书馆管理系统</h1>
      <div v-if="username" class="user-info">
        <span>欢迎, {{ username }}</span>
        <el-button type="danger" size="small" @click="logout">退出</el-button>
      </div>
    </div>

    <div class="nav">
      <el-button @click="goTo('dashboard')">仪表盘</el-button>
      <el-button @click="goTo('books')">图书管理</el-button>
      <el-button v-if="role === 'admin'" @click="goTo('users')">用户管理</el-button>
      <el-button @click="goTo('stats')">统计</el-button>
    </div>

    <div class="content">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const authStore = useAuthStore()

const username = computed(() => authStore.user.username || '未登录')
const role = computed(() => authStore.user.role || '')

const logout = () => {
  authStore.clearAuth()
  router.push('/login')
}

const goTo = (path) => {
  router.push(path)
}
</script>

<style>
.minimal {
  font-family: Arial, sans-serif;
}

.header {
  background: #1890ff;
  color: white;
  padding: 15px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav {
  padding: 15px 20px;
  background: #f0f2f5;
  border-bottom: 1px solid #d9d9d9;
}

.nav .el-button {
  margin-right: 10px;
}

.content {
  padding: 20px;
}
</style>