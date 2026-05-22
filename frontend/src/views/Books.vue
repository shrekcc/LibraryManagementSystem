<template>
  <div class="books-container">
    <div class="page-header">
      <h2>图书管理</h2>
      <el-button type="primary" @click="goToAddBook">
        <el-icon><Plus /></el-icon>
        添加图书
      </el-button>
    </div>

    <el-card>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="搜索">
          <el-input
            v-model="searchForm.search"
            placeholder="搜索书名、作者、ISBN"
            style="width: 200px"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchForm.category_id" placeholder="选择分类" clearable>
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="选择状态" clearable>
            <el-option label="可借" value="available" />
            <el-option label="已借出" value="borrowed" />
            <el-option label="已预约" value="reserved" />
            <el-option label="损坏" value="damaged" />
            <el-option label="丢失" value="lost" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        v-loading="loading"
        :data="books"
        border
        style="width: 100%"
      >
        <el-table-column prop="isbn" label="ISBN" width="150" />
        <el-table-column prop="title" label="书名" min-width="200" />
        <el-table-column prop="author" label="作者" width="150" />
        <el-table-column prop="publisher" label="出版社" width="150" />
        <el-table-column label="分类" width="120">
          <template #default="{ row }">
            {{ row.category?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="库存" width="120">
          <template #default="{ row }">
            <span>{{ row.available_copies }} / {{ row.total_copies }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag
              :type="formatStatus(row.status).type"
              size="small"
            >
              {{ formatStatus(row.status).text }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="row.available_copies > 0"
              size="small"
              type="primary"
              @click="borrowBook(row)"
            >
              借阅
            </el-button>
            <el-button
              size="small"
              @click="editBook(row)"
            >
              编辑
            </el-button>
            <el-button
              v-if="user.role === 'admin' || user.role === 'staff'"
              size="small"
              type="danger"
              @click="deleteBook(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '../utils/request'
import { formatDate, formatStatus } from '../utils/format'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('user') || '{}')

const books = ref([])
const categories = ref([])
const loading = ref(false)

const searchForm = reactive({
  search: '',
  category_id: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

const getBooks = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.size,
      limit: pagination.size,
      search: searchForm.search || undefined,
      category_id: searchForm.category_id || undefined,
      status: searchForm.status || undefined
    }
    const response = await request.get('/api/v1/book', { params })
    books.value = response.data
    pagination.total = parseInt(response.headers.get('x-total-count') || '0')
  } catch (error) {
    ElMessage.error('获取图书列表失败')
  } finally {
    loading.value = false
  }
}

const getCategories = async () => {
  try {
    const response = await request.get('/api/v1/category')
    categories.value = response.data
  } catch (error) {
    ElMessage.error('获取分类列表失败')
  }
}

const handleSearch = () => {
  pagination.page = 1
  getBooks()
}

const resetSearch = () => {
  searchForm.search = ''
  searchForm.category_id = ''
  searchForm.status = ''
  handleSearch()
}

const handleSizeChange = (val) => {
  pagination.size = val
  getBooks()
}

const handleCurrentChange = (val) => {
  pagination.page = val
  getBooks()
}

const goToAddBook = () => {
  router.push('/books/add')
}

const editBook = (book) => {
  router.push(`/books/${book.id}/edit`)
}

const borrowBook = async (book) => {
  try {
    await request.post(`/api/v1/book/${book.id}/borrow`)
    ElMessage.success(`成功借阅《${book.title}》`)
    getBooks()
  } catch (error) {
    ElMessage.error(error.response?.data?.msg || '借阅失败')
  }
}

const deleteBook = async (book) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除《${book.title}》吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await request.delete(`/api/v1/book/${book.id}`)
    ElMessage.success('删除成功')
    getBooks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getBooks()
  getCategories()
})
</script>

<style scoped>
.books-container {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.search-form {
  margin-bottom: 20px;
}
</style>