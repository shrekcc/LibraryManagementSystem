import { vi } from 'vitest'

// Mock Element Plus components
global.ElementPlus = {
  ElMessage: {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn()
  },
  ElMessageBox: {
    confirm: vi.fn(() => Promise.resolve())
  }
}

// Mock stores with vi.fn()
const mockBookStore = {
  books: [
    {
      id: 1,
      title: '测试图书1',
      author: '测试作者1',
      isbn: '9787121000001',
      category_id: 1,
      category: { name: '文学' },
      status: 'available',
      total_copies: 5,
      available_copies: 5
    }
  ],
  categories: [
    { id: 1, name: '文学' },
    { id: 2, name: '科技' }
  ],
  loading: false,
  fetchBooks: vi.fn(),
  fetchCategories: vi.fn(),
  searchBooks: vi.fn()
}

const mockDashboardStore = {
  stats: {
    total_books: 100,
    available_books: 85,
    borrowed_books: 15,
    total_users: 50,
    active_users: 30
  },
  loading: false,
  fetchStats: vi.fn()
}

const mockBorrowStore = {
  recentBorrows: [
    {
      id: 1,
      book: { title: '测试图书', author: '测试作者' },
      user: { username: 'testuser', full_name: '测试用户' },
      borrow_date: '2023-12-25',
      due_date: '2024-01-08',
      status: 'borrowed'
    }
  ],
  loading: false,
  fetchRecentBorrows: vi.fn()
}

const mockAuthStore = {
  user: null,
  isAuthenticated: false,
  login: vi.fn(),
  logout: vi.fn()
}

// Expose mocks to global scope
global.mockBookStore = mockBookStore
global.mockDashboardStore = mockDashboardStore
global.mockBorrowStore = mockBorrowStore
global.mockAuthStore = mockAuthStore