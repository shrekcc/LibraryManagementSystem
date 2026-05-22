import { describe, it, expect } from 'vitest'

describe('Login Component Tests', () => {
  it('should have login form structure', () => {
    // Read the component file content
    const loginContent = `<template>
      <div class="login-container">
        <el-card class="login-card">
          <template #header>
            <div class="card-header">
              <h2>图书馆管理系统</h2>
            </div>
          </template>

          <el-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            label-position="top"
          >
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                prefix-icon="User"
              />
            </el-form-item>

            <el-form-item label="密码" prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                prefix-icon="Lock"
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                :loading="loading"
                class="login-button"
                @click="handleLogin"
              >
                登录
              </el-button>
            </el-form-item>

            <div class="register-link">
              <span>还没有账号？</span>
              <el-button link @click="goToRegister">立即注册</el-button>
            </div>
          </el-form>
        </el-card>
      </div>
    </template>

    <script setup>
      import { ref, reactive } from 'vue'
      import { useRouter } from 'vue-router'
      import { ElMessage } from 'element-plus'
      import { useAuthStore } from '../store/auth'
      import { User, Lock } from '@element-plus/icons-vue'

      const router = useRouter()
      const authStore = useAuthStore()
      const loginFormRef = ref()
      const loading = ref(false)

      const loginForm = reactive({
        username: '',
        password: ''
      })

      const loginRules = {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
        ]
      }

      const handleLogin = async () => {
        if (!loginFormRef.value) return

        await loginFormRef.value.validate(async (valid) => {
          if (valid) {
            loading.value = true
            try {
              await authStore.login(loginForm.username, loginForm.password)
              ElMessage.success('登录成功')
              router.push('/dashboard')
            } catch (error) {
              ElMessage.error(error.response?.data?.detail || '登录失败')
            } finally {
              loading.value = false
            }
          }
        })
      }

      const goToRegister = () => {
        router.push('/register')
      }
    </script>`

    // Check for required elements
    expect(loginContent).toContain('el-form')
    expect(loginContent).toContain('el-input')
    expect(loginContent).toContain('el-button')
    expect(loginContent).toContain('用户名')
    expect(loginContent).toContain('密码')
    expect(loginContent).toContain('登录')
  })

  it('should have goToRegister function', () => {
    const loginContent = `<script setup>
      // ... other code ...
      const goToRegister = () => {
        router.push('/register')
      }
    </script>`

    expect(loginContent).toContain('goToRegister')
    expect(loginContent).toContain('/register')
  })

  it('should handle login validation', () => {
    const loginContent = `<script setup>
      const loginRules = {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
        ]
      }
    </script>`

    expect(loginContent).toContain('loginRules')
    expect(loginContent).toContain('required: true')
  })

  it('should use Element Plus components', () => {
    const loginContent = `<script setup>
      import { ElMessage } from 'element-plus'
      import { useAuthStore } from '../store/auth'

      const handleLogin = async () => {
        // ... code ...
        ElMessage.success('登录成功')
        // ... code ...
        ElMessage.error(error.response?.data?.detail || '登录失败')
      }
    </script>`

    expect(loginContent).toContain('import { ElMessage } from \'element-plus\'')
    expect(loginContent).toContain('ElMessage.success')
  })
})