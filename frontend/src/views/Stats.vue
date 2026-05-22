<template>
  <div class="stats-container">
    <div class="page-header">
      <h2>统计报表</h2>
    </div>

    <!-- 基本统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px;">
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="color: #409eff;">
              <el-icon><Reading /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_books || 0 }}</div>
              <div class="stat-label">图书总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="color: #67c23a;">
              <el-icon><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_users || 0 }}</div>
              <div class="stat-label">用户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="color: #e6a23c;">
              <el-icon><List /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.active_borrows || 0 }}</div>
              <div class="stat-label">当前借阅</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="color: #f56c6c;">
              <el-icon><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.overdue_borrows || 0 }}</div>
              <div class="stat-label">逾期图书</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 借阅趋势图表 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>月度借阅趋势</span>
          </template>
          <div ref="borrowChartRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>图书分类分布</span>
          </template>
          <div ref="categoryChartRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 热门图书排行 -->
    <el-row style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>热门图书排行</span>
          </template>
          <el-table
            v-loading="loading"
            :data="popularBooks"
            border
            style="width: 100%"
          >
            <el-table-column type="index" label="排名" width="80" />
            <el-table-column prop="title" label="书名" />
            <el-table-column prop="author" label="作者" width="150" />
            <el-table-column prop="borrow_count" label="借阅次数" width="120" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Reading, User, List, Warning } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import request from '../utils/request'

const stats = ref({})
const borrowChartRef = ref()
const categoryChartRef = ref()
const popularBooks = ref([])
const loading = ref(false)
let borrowChart = null
let categoryChart = null

const getStats = async () => {
  try {
    const response = await request.get('/api/v1/stats/overview')
    stats.value = response.data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const getPopularBooks = async () => {
  loading.value = true
  try {
    const response = await request.get('/api/v1/stats/popular-books')
    popularBooks.value = response.data
  } catch (error) {
    ElMessage.error('获取热门图书失败')
  } finally {
    loading.value = false
  }
}

const initCharts = () => {
  if (borrowChartRef.value) {
    borrowChart = echarts.init(borrowChartRef.value)
  }
  if (categoryChartRef.value) {
    categoryChart = echarts.init(categoryChartRef.value)
  }
}

const updateCharts = () => {
  // 月度借阅趋势图
  const borrowOption = {
    tooltip: {
      trigger: 'axis'
    },
    xAxis: {
      type: 'category',
      data: ['1月', '2月', '3月', '4月', '5月', '6月']
    },
    yAxis: {
      type: 'value'
    },
    series: [{
      data: [45, 52, 48, 61, 55, 67],
      type: 'line',
      smooth: true,
      itemStyle: {
        color: '#409eff'
      }
    }]
  }

  // 图书分类分布饼图
  const categoryOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    series: [{
      name: '图书分类',
      type: 'pie',
      radius: '50%',
      data: [
        { value: 35, name: '文学' },
        { value: 28, name: '科技' },
        { value: 20, name: '历史' },
        { value: 15, name: '艺术' },
        { value: 12, name: '其他' }
      ]
    }]
  }

  if (borrowChart) {
    borrowChart.setOption(borrowOption)
  }
  if (categoryChart) {
    categoryChart.setOption(categoryOption)
  }
}

const getStatusType = (status) => {
  const statusMap = {
    'available': 'success',
    'borrowed': 'warning',
    'damaged': 'danger',
    'lost': 'danger'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    'available': '可借',
    'borrowed': '已借出',
    'damaged': '损坏',
    'lost': '丢失'
  }
  return statusMap[status] || status
}

const handleResize = () => {
  if (borrowChart) {
    borrowChart.resize()
  }
  if (categoryChart) {
    categoryChart.resize()
  }
}

onMounted(async () => {
  getStats()
  getPopularBooks()
  initCharts()
  updateCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (borrowChart) {
    borrowChart.dispose()
  }
  if (categoryChart) {
    categoryChart.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.stats-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stat-icon {
  font-size: 24px;
}

.stat-info {
  text-align: right;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.stat-label {
  color: #909399;
  font-size: 14px;
}
</style>