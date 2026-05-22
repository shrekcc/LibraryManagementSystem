import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from './auth'
import axios from 'axios'

// Mock axios
vi.mock('axios')

describe('Auth Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
    // Mock localStorage methods
    const localStorageMock = {
      getItem: vi.fn(),
      setItem: vi.fn(),
      removeItem: vi.fn(),
      clear: vi.fn()
    }
    global.localStorage = localStorageMock
  })

  describe('login', () => {
    it('should login successfully', async () => {
      const authStore = useAuthStore()

      // Mock successful response
      axios.post.mockResolvedValueOnce({
        data: {
          access_token: 'mock-token',
          token_type: 'bearer',
          user: {
            id: 1,
            username: 'testuser',
            email: 'test@example.com',
            full_name: 'Test User',
            role: 'user'
          }
        }
      })

      await authStore.login('testuser', 'password123')

      expect(authStore.token).toBe('mock-token')
      expect(authStore.user).toEqual({
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        full_name: 'Test User',
        role: 'user'
      })
      expect(localStorage.setItem).toHaveBeenCalledWith('token', 'mock-token')
      expect(localStorage.setItem).toHaveBeenCalledWith('user', JSON.stringify({
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        full_name: 'Test User',
        role: 'user'
      }))
    })

    it('should handle login error', async () => {
      const authStore = useAuthStore()

      // Mock error response
      const errorResponse = {
        response: {
          status: 401,
          data: { detail: 'Invalid credentials' }
        }
      }
      axios.post.mockRejectedValueOnce(errorResponse)

      await expect(authStore.login('wronguser', 'wrongpass'))
        .rejects
        .toThrow()

      expect(authStore.token).toBe('')
      expect(authStore.user).toEqual({})
    })
  })

  describe('register', () => {
    it('should register successfully', async () => {
      const authStore = useAuthStore()

      const userData = {
        username: 'newuser',
        email: 'new@example.com',
        full_name: 'New User',
        password: 'password123',
        role: 'user'
      }

      // Mock successful response
      axios.post.mockResolvedValueOnce({
        data: {
          id: 2,
          username: 'newuser',
          email: 'new@example.com',
          full_name: 'New User',
          role: 'user',
          is_active: true,
          created_at: '2023-12-25T10:00:00'
        }
      })

      const result = await authStore.register(userData)

      expect(result).toEqual({
        id: 2,
        username: 'newuser',
        email: 'new@example.com',
        full_name: 'New User',
        role: 'user',
        is_active: true,
        created_at: '2023-12-25T10:00:00'
      })
    })
  })

  describe('clearAuth', () => {
    it('should clear authentication data', () => {
      const authStore = useAuthStore()

      // Set some data
      authStore.token = 'mock-token'
      authStore.user = { id: 1, username: 'testuser' }
      localStorage.setItem('token', 'mock-token')
      localStorage.setItem('user', JSON.stringify({ id: 1, username: 'testuser' }))

      authStore.clearAuth()

      expect(authStore.token).toBe('')
      expect(authStore.user).toEqual({})
      expect(localStorage.removeItem).toHaveBeenCalledWith('token')
      expect(localStorage.removeItem).toHaveBeenCalledWith('user')
    })
  })
})