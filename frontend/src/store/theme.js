import { defineStore } from 'pinia'

export const useThemeStore = defineStore('theme', {
  state: () => ({
    isDark: false
  }),

  getters: {
    currentTheme: (state) => state.isDark ? 'dark' : 'light'
  },

  actions: {
    toggleTheme() {
      this.isDark = !this.isDark
      this.applyTheme()
      this.saveThemePreference()
    },

    setTheme(theme) {
      this.isDark = theme === 'dark'
      this.applyTheme()
      this.saveThemePreference()
    },

    applyTheme() {
      const html = document.documentElement
      if (this.isDark) {
        html.setAttribute('data-theme', 'dark')
      } else {
        html.removeAttribute('data-theme')
      }
    },

    saveThemePreference() {
      localStorage.setItem('theme', this.currentTheme)
    },

    loadThemePreference() {
      const savedTheme = localStorage.getItem('theme')
      if (savedTheme) {
        this.setTheme(savedTheme)
      } else {
        // 检查系统偏好
        const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
        this.setTheme(prefersDark ? 'dark' : 'light')
      }
    }
  }
})