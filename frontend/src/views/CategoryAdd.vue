<template>
  <div class="category-add-container">
    <div class="page-header">
      <el-page-header @back="goBack" content="添加分类" />
    </div>

    <el-card>
      <el-form
        ref="categoryFormRef"
        :model="categoryForm"
        :rules="categoryRules"
        label-width="120px"
      >
        <el-form-item label="分类名称" prop="name">
          <el-input
            v-model="categoryForm.name"
            placeholder="请输入分类名称"
            maxlength="50"
          />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="categoryForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入分类描述"
            maxlength="500"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            添加分类
          </el-button>
          <el-button @click="goBack">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../utils/request'

const router = useRouter()
const categoryFormRef = ref()
const loading = ref(false)

const categoryForm = reactive({
  name: '',
  description: ''
})

const categoryRules = {
  name: [
    { required: true, message: '请输入分类名称', trigger: 'blur' },
    { min: 1, max: 50, message: '分类名称长度在1-50个字符之间', trigger: 'blur' }
  ]
}

const handleSubmit = async () => {
  if (!categoryFormRef.value) return

  await categoryFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await request.post('/api/v1/category', categoryForm)
        ElMessage.success('添加分类成功')
        router.push('/categories')
      } catch (error) {
        ElMessage.error(error.response?.data?.msg || '添加失败')
      } finally {
        loading.value = false
      }
    }
  })
}

const goBack = () => {
  router.push('/categories')
}
</script>

<style scoped>
.category-add-container {
  padding: 20px;
}
</style>