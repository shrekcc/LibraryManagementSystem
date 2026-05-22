<template>
  <div class="debug-auth">
    <h3>认证调试信息</h3>
    <div class="debug-item">
      <strong>Token:</strong> {{ hasToken }}
    </div>
    <div class="debug-item">
      <strong>User ID:</strong> {{ user.id }}
    </div>
    <div class="debug-item">
      <strong>Username:</strong> {{ user.username }}
    </div>
    <div class="debug-item">
      <strong>Full Name:</strong> {{ user.full_name }}
    </div>
    <div class="debug-item">
      <strong>Role:</strong> {{ user.role }}
    </div>
    <div class="debug-actions">
      <el-button type="primary" @click="clearAuth">清除认证</el-button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../store/auth'

const authStore = useAuthStore()

const user = computed(() => authStore.user)
const hasToken = computed(() => !!authStore.token)

const clearAuth = () => {
  authStore.clearAuth()
}
</script>

<style scoped>
.debug-auth {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
  margin: 10px 0;
}

.debug-item {
  margin: 5px 0;
}

.debug-actions {
  margin-top: 15px;
}
</style>