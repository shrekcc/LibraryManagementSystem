<template>
  <div class="borrow-records-container">
    <div class="page-header">
      <h2>借阅记录</h2>
    </div>

    <el-card>
      <el-table
        v-loading="loading"
        :data="borrowRecords"
        border
        style="width: 100%"
      >
        <el-table-column prop="book_title" label="书名" width="200" />
        <el-table-column prop="book_author" label="作者" width="150" />
        <el-table-column prop="borrower_name" label="借阅人" width="120" />
        <el-table-column prop="borrow_date" label="借阅日期" width="120">
          <template #default="{ row }">
            {{ formatDate(row.borrow_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="due_date" label="应还日期" width="120">
          <template #default="{ row }">
            {{ formatDate(row.due_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="return_date" label="实际还书日期" width="120">
          <template #default="{ row }">
            {{ row.return_date ? formatDate(row.return_date) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="!row.return_date && row.status === 'borrowed'"
              size="small"
              type="primary"
              @click="returnBook(row)"
            >
              归还
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../utils/request'
import { formatDate } from '../utils/format'

const borrowRecords = ref([])
const loading = ref(false)

const getBorrowRecords = async () => {
  loading.value = true
  try {
    const response = await request.get('/api/v1/borrow')
    borrowRecords.value = response.data
  } catch (error) {
    ElMessage.error('获取借阅记录失败')
  } finally {
    loading.value = false
  }
}

const returnBook = async (record) => {
  try {
    await request.put(`/api/v1/borrow/${record.id}/return`)
    ElMessage.success('图书归还成功')
    getBorrowRecords()
  } catch (error) {
    ElMessage.error(error.response?.data?.msg || '归还失败')
  }
}

const getStatusType = (status) => {
  const statusMap = {
    'borrowed': 'warning',
    'returned': 'success',
    'overdue': 'danger'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    'borrowed': '借阅中',
    'returned': '已归还',
    'overdue': '逾期'
  }
  return statusMap[status] || status
}

onMounted(() => {
  getBorrowRecords()
})
</script>

<style scoped>
.borrow-records-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
}
</style>