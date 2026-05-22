<template>
  <div class="profile-container">
    <div class="page-header">
      <h2>个人中心</h2>
    </div>

    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <div class="avatar-section">
            <el-avatar :size="100" :src="user.avatar || ''">
              {{ user.username?.charAt(0).toUpperCase() }}
            </el-avatar>
            <h3>{{ user.full_name || user.username }}</h3>
            <el-tag :type="formatUserRole(user.role).type" size="small">
              {{ formatUserRole(user.role).text }}
            </el-tag>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card>
          <template #header>
            <span>基本信息</span>
          </template>

          <el-form
            ref="profileFormRef"
            :model="profileForm"
            :rules="profileRules"
            label-width="120px"
          >
            <el-form-item label="用户名" prop="username">
              <el-input v-model="profileForm.username" disabled />
            </el-form-item>

            <el-form-item label="邮箱" prop="email">
              <el-input v-model="profileForm.email" />
            </el-form-item>

            <el-form-item label="姓名" prop="full_name">
              <el-input v-model="profileForm.full_name" />
            </el-form-item>

            <el-form-item label="新密码">
              <el-input
                v-model="profileForm.password"
                type="password"
                placeholder="不修改请留空"
                show-password
              />
            </el-form-item>

            <el-form-item label="确认密码">
              <el-input
                v-model="profileForm.confirm_password"
                type="password"
                placeholder="请再次输入新密码"
                show-password
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="handleSubmit" :loading="loading">
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card style="margin-top: 20px;">
          <template #header>
            <span>借阅统计</span>
          </template>

          <el-row :gutter="20">
            <el-col :span="8">
              <div class="stat-item">
                <div class="stat-value">{{ stats.total_borrows || 0 }}</div>
                <div class="stat-label">总借阅</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="stat-item">
                <div class="stat-value">{{ stats.active_borrows || 0 }}</div>
                <div class="stat-label">借阅中</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="stat-item">
                <div class="stat-value">{{ stats.overdue_borrows || 0 }}</div>
                <div class="stat-label">逾期</div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../store/auth'
import request from '../utils/request'
import { formatDate, formatUserRole } from '../utils/format'

const authStore = useAuthStore()
const profileFormRef = ref()
const loading = ref(false)
const user = JSON.parse(localStorage.getItem('user') || '{}')
const stats = ref({})

const profileForm = reactive({
  username: user.username || '',
  email: user.email || '',
  full_name: user.full_name || '',
  password: '',
  confirm_password: ''
})

const profileRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  full_name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  confirm_password: [
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

function validateConfirmPassword(rule, value, callback) {
  if (profileForm.password && value !== profileForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const handleSubmit = async () => {
  if (!profileFormRef.value) return

  await profileFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const updateData = {
          email: profileForm.email,
          full_name: profileForm.full_name
        }

        if (profileForm.password) {
          updateData.password = profileForm.password
        }

        await authStore.updateProfile(updateData)
        ElMessage.success('个人信息更新成功')
      } catch (error) {
        ElMessage.error(error.response?.data?.msg || '更新失败')
      } finally {
        loading.value = false
      }
    }
  })
}

const getBorrowStats = async () => {
  try {
    const response = await request.get('/api/v1/borrow/statistics')
    stats.value = response.data
  } catch (error) {
    console.error('获取借阅统计失败:', error)
  }
}

onMounted(() => {
  getBorrowStats()
})
</script>

<style scoped>
.profile-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
}

.avatar-section {
  text-align: center;
  padding: 20px;
}

.avatar-section h3 {
  margin: 10px 0 5px;
  font-size: 18px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 5px;
}

.stat-label {
  color: #666;
  font-size: 14px;
}
</style>