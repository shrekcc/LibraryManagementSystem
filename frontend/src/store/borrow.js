import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useBorrowStore = defineStore('borrow', () => {
  const recentBorrows = ref([])
  const loading = ref(false)

  async function fetchRecentBorrows() {
    loading.value = true
    try {
      // Mock data
      recentBorrows.value = [
        {
          id: 1,
          book: { title: '测试图书', author: '测试作者' },
          user: { username: 'testuser', full_name: '测试用户' },
          borrow_date: '2023-12-25',
          due_date: '2024-01-08',
          status: 'borrowed'
        }
      ]
    } catch (error) {
      console.error('Failed to fetch recent borrows:', error)
    } finally {
      loading.value = false
    }
  }

  return {
    recentBorrows,
    loading,
    fetchRecentBorrows
  }
})