<template>
  <div class="categories-container">
    <div class="page-header">
      <h2>分类管理</h2>
      <el-button type="primary" @click="goToAddCategory">
        <el-icon><Plus /></el-icon>
        添加分类
      </el-button>
    </div>

    <el-card>
      <el-table
        v-loading="loading"
        :data="categories"
        border
        style="width: 100%"
      >
        <el-table-column prop="name" label="分类名称" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="图书数量" width="120">
          <template #default="{ row }">
            <span>{{ row.book_count || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              @click="editCategory(row)"
            >
              编辑
            </el-button>
            <el-button
              v-if="user.role === 'admin'"
              size="small"
              type="danger"
              @click="deleteCategory(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '../utils/request'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('user') || '{}')
const categories = ref([])
const loading = ref(false)

const getCategories = async () => {
  loading.value = true
  try {
    const response = await request.get('/api/v1/category')
    categories.value = response.data
  } catch (error) {
    ElMessage.error('获取分类列表失败')
  } finally {
    loading.value = false
  }
}

const goToAddCategory = () => {
  router.push('/categories/add')
}

const editCategory = (category) => {
  router.push(`/categories/${category.id}/edit`)
}

const deleteCategory = async (category) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除"${category.name}"分类吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await request.delete(`/api/v1/category/${category.id}`)
    ElMessage.success('删除成功')
    getCategories()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getCategories()
})
</script>

<style scoped>
.categories-container {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>