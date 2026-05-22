<template>
  <div class="category-edit-container">
    <div class="page-header">
      <el-page-header @back="goBack" content="编辑分类" />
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

        <el-form-item label="图书数量">
          <el-input v-model="categoryForm.book_count" disabled />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            更新分类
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
const categoryFormRef = ref()
const loading = ref(false)

const categoryForm = reactive({
  name: '',
  description: '',
  book_count: 0
})

const categoryRules = {
  name: [
    { required: true, message: '请输入分类名称', trigger: 'blur' },
    { min: 1, max: 50, message: '分类名称长度在1-50个字符之间', trigger: 'blur' }
  ]
}

const getCategory = async () => {
  try {
    const response = await request.get(`/api/v1/category/${route.params.id}`)
    const category = response.data
    Object.assign(categoryForm, category)
  } catch (error) {
    ElMessage.error('获取分类信息失败')
    router.push('/categories')
  }
}

const handleSubmit = async () => {
  if (!categoryFormRef.value) return

  await categoryFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await request.put(`/api/v1/category/${route.params.id}`, categoryForm)
        ElMessage.success('更新分类成功')
        router.push('/categories')
      } catch (error) {
        ElMessage.error(error.response?.data?.msg || '更新失败')
      } finally {
        loading.value = false
      }
    }
  })
}

const goBack = () => {
  router.push('/categories')
}

onMounted(() => {
  getCategory()
})
</script>

<style scoped>
.category-edit-container {
  padding: 20px;
}
</style>