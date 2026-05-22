<template>
  <div class="dashboard">
    <h2>仪表盘</h2>

    <div class="stats-grid">
      <div class="stat-card">
        <h3>图书总数</h3>
        <p class="stat-value">{{ stats.books?.total_books || 0 }}</p>
      </div>

      <div class="stat-card">
        <h3>可借图书</h3>
        <p class="stat-value">{{ stats.books?.available_books || 0 }}</p>
      </div>

      <div class="stat-card">
        <h3>借阅中</h3>
        <p class="stat-value">{{ stats.borrows?.active_borrows || 0 }}</p>
      </div>

      <div class="stat-card">
        <h3>用户总数</h3>
        <p class="stat-value">{{ stats.users?.total_users || 0 }}</p>
      </div>
    </div>

    <div class="actions">
      <el-button type="primary" @click="getStats">刷新数据</el-button>
    </div>

    <div class="debug">
      <h3>调试信息</h3>
      <p>Token: {{ hasToken }}</p>
      <p>用户: {{ JSON.stringify(user, null, 2) }}</p>
      <pre>{{ stats }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '../store/auth'
import request from '../utils/request'

const authStore = useAuthStore()
const user = computed(() => authStore.user)
const hasToken = computed(() => !!authStore.token)

const stats = ref({})

const getStats = async () => {
  try {
    const response = await request.get('/v1/stats/dashboard')
    stats.value = response
    console.log('Stats loaded:', response)
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

onMounted(() => {
  getStats()
})
</script>

<style>
.dashboard {
  padding: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin: 20px 0;
}

.stat-card {
  background: white;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
}

.stat-card h3 {
  margin: 0 0 10px 0;
  color: #595959;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #1890ff;
}

.actions {
  margin: 20px 0;
}

.debug {
  background: #f5f7fa;
  padding: 15px;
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