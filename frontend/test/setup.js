// 测试环境设置
import { vi } from 'vitest'
import { config } from '@vue/test-utils'

// 模拟 Element Plus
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

// 真正的 localStorage 实现，用于测试
const realLocalStorage = {
  _data: {},
  getItem(key) {
    return this._data[key] || null
  },
  setItem(key, value) {
    this._data[key] = String(value)
  },
  removeItem(key) {
    delete this._data[key]
  },
  clear() {
    this._data = {}
  }
}

global.localStorage = realLocalStorage

// 配置 Vue Test Utils
config.global.mocks = {
  $t: (key) => key,
  $route: { path: '/' },
  $router: { push: vi.fn(), replace: vi.fn() }
}