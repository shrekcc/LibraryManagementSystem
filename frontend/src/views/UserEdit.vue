<template>
  <div class="user-edit-container">
    <div class="page-header">
      <el-page-header @back="goBack" content="编辑用户" />
    </div>

    <el-card>
      <el-form
        ref="userFormRef"
        :model="userForm"
        :rules="userRules"
        label-width="120px"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="userForm.username"
            disabled
          />
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input
            v-model="userForm.email"
            placeholder="请输入邮箱"
          />
        </el-form-item>

        <el-form-item label="姓名" prop="full_name">
          <el-input
            v-model="userForm.full_name"
            placeholder="请输入姓名"
          />
        </el-form-item>

        <el-form-item label="角色" prop="role">
          <el-select v-model="userForm.role" placeholder="请选择角色">
            <el-option label="管理员" value="admin" />
            <el-option label="员工" value="staff" />
            <el-option label="普通用户" value="user" />
          </el-select>
        </el-form-item>

        <el-form-item label="状态" prop="is_active">
          <el-switch
            v-model="userForm.is_active"
            active-text="激活"
            inactive-text="禁用"
          />
        </el-form-item>

        <el-form-item label="新密码">
          <el-input
            v-model="userForm.password"
            type="password"
            placeholder="不修改请留空"
            show-password
          />
        </el-form-item>

        <el-form-item label="确认密码">
          <el-input
            v-model="userForm.confirm_password"
            type="password"
            placeholder="请再次输入新密码"
            show-password
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            更新用户
          </el-button>
          <el-button @click="goBack">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../utils/request'

const route = useRoute()
const router = useRouter()
const userFormRef = ref()
const loading = ref(false)

const userForm = reactive({
  username: '',
  email: '',
  full_name: '',
  role: 'user',
  is_active: true,
  password: '',
  confirm_password: ''
})

const userRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  full_name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ],
  confirm_password: [
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

function validateConfirmPassword(rule, value, callback) {
  if (userForm.password && value !== userForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const getUser = async () => {
  try {
    const response = await request.get(`/api/v1/user/${route.params.id}`)
    const user = response.data
    Object.assign(userForm, user)
    userForm.password = ''
    userForm.confirm_password = ''
  } catch (error) {
    ElMessage.error('获取用户信息失败')
    router.push('/users')
  }
}

const handleSubmit = async () => {
  if (!userFormRef.value) return

  await userFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const updateData = {
          email: userForm.email,
          full_name: userForm.full_name,
          role: userForm.role,
          is_active: userForm.is_active
        }

        if (userForm.password) {
          updateData.password = userForm.password
        }

        await request.put(`/api/v1/user/${route.params.id}`, updateData)
        ElMessage.success('更新用户成功')
        router.push('/users')
      } catch (error) {
        ElMessage.error(error.response?.data?.msg || '更新失败')
      } finally {
        loading.value = false
      }
    }
  })
}

const goBack = () => {
  router.push('/users')
}

onMounted(() => {
  getUser()
})
</script>

<style scoped>
.user-edit-container {
  padding: 20px;
}
</style>