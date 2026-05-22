import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useDashboardStore = defineStore('dashboard', () => {
  const stats = ref({
    total_books: 0,
    available_books: 0,
    borrowed_books: 0,
    total_users: 0,
    active_users: 0
  })
  const loading = ref(false)

  async function fetchStats() {
    loading.value = true
    try {
      // Mock data
      stats.value = {
        total_books: 100,
        available_books: 85,
        borrowed_books: 15,
        total_users: 50,
        active_users: 30
      }
    } catch (error) {
      console.error('Failed to fetch stats:', error)
    } finally {
      loading.value = false
    }
  }

  return {
    stats,
    loading,
    fetchStats
  }
})