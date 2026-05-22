import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useBookStore = defineStore('books', () => {
  const books = ref([])
  const categories = ref([])
  const loading = ref(false)

  async function fetchBooks() {
    loading.value = true
    try {
      // Mock data
      books.value = [
        {
          id: 1,
          title: '测试图书1',
          author: '测试作者1',
          isbn: '9787121000001',
          category_id: 1,
          status: 'available',
          total_copies: 5,
          available_copies: 5
        },
        {
          id: 2,
          title: '测试图书2',
          author: '测试作者2',
          isbn: '9787121000002',
          category_id: 2,
          status: 'borrowed',
          total_copies: 3,
          available_copies: 0
        }
      ]
    } catch (error) {
      console.error('Failed to fetch books:', error)
    } finally {
      loading.value = false
    }
  }

  async function fetchCategories() {
    loading.value = true
    try {
      // Mock data
      categories.value = [
        { id: 1, name: '文学' },
        { id: 2, name: '科技' },
        { id: 3, name: '历史' }
      ]
    } catch (error) {
      console.error('Failed to fetch categories:', error)
    } finally {
      loading.value = false
    }
  }

  async function searchBooks(query) {
    loading.value = true
    try {
      // Mock search
      if (query) {
        books.value = books.value.filter(book =>
          book.title.includes(query) ||
          book.author.includes(query) ||
          book.isbn.includes(query)
        )
      }
    } catch (error) {
      console.error('Failed to search books:', error)
    } finally {
      loading.value = false
    }
  }

  return {
    books,
    categories,
    loading,
    fetchBooks,
    fetchCategories,
    searchBooks
  }
})