<template>
  <div class="dashboard-container">
    <!-- 欢迎信息 -->
    <div class="welcome-section">
      <h1>欢迎回来，{{ user.full_name || user.username }}！</h1>
      <p>今天是 {{ formatDate(new Date()) }}，祝您阅读愉快！</p>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-section">
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card elevation-1" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon primary">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.books?.total_books || 0 }}</div>
              <div class="stat-label">图书总数</div>
              <div class="stat-trend positive">
                <el-icon><TrendCharts /></el-icon>
                较上月 +{{ stats.books?.growth || 0 }}%
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card elevation-1" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon success">
              <el-icon><Box /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.books?.available_books || 0 }}</div>
              <div class="stat-label">可借图书</div>
              <div class="stat-trend neutral">
                占总数 {{ Math.round((stats.books?.available_books / stats.books?.total_books) * 100) || 0 }}%
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card elevation-1" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon warning">
              <el-icon><Reading /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.borrows?.active_borrows || 0 }}</div>
              <div class="stat-label">借阅中</div>
              <div class="stat-trend warning" v-if="stats.borrows?.overdue_borrows > 0">
                <el-icon><Warning /></el-icon>
                {{ stats.borrows.overdue_borrows }} 本逾期
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="stat-card elevation-1" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon info">
              <el-icon><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.users?.total_users || 0 }}</div>
              <div class="stat-label">用户总数</div>
              <div class="stat-trend positive">
                <el-icon><UserFilled /></el-icon>
                {{ stats.users?.active_users || 0 }} 活跃用户
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="charts-section">
      <el-col :xs="24" :lg="16">
        <el-card class="chart-card elevation-2" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>月度借阅趋势</span>
              <el-radio-group v-model="borrowChartPeriod" size="small">
                <el-radio-button value="week">本周</el-radio-button>
                <el-radio-button value="month">本月</el-radio-button>
                <el-radio-button value="year">本年</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="borrowChartRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="8">
        <el-card class="chart-card elevation-2" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>热门分类</span>
            </div>
          </template>
          <div ref="categoryChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近活动和待办事项 -->
    <el-row :gutter="20" class="activity-section">
      <el-col :xs="24" :lg="12">
        <el-card class="activity-card elevation-1" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最近借阅</span>
              <el-button link @click="viewAllBorrows">查看全部</el-button>
            </div>
          </template>
          <div v-if="recentBorrows.length" class="activity-list">
            <div
              v-for="borrow in recentBorrows"
              :key="borrow.id"
              class="activity-item"
              :class="{ overdue: isOverdue(borrow) }"
            >
              <div class="activity-icon">
                <el-icon><Reading /></el-icon>
              </div>
              <div class="activity-content">
                <div class="activity-title">{{ borrow.book?.title || '未知图书' }}</div>
                <div class="activity-meta">
                  <span>借阅时间：{{ formatDate(borrow.borrow_date) }}</span>
                  <el-tag
                    :type="isOverdue(borrow) ? 'danger' : 'success'"
                    size="small"
                  >
                    {{ isOverdue(borrow) ? '已逾期' : '借阅中' }}
                  </el-tag>
                </div>
              </div>
              <div class="activity-action">
                <el-button
                  v-if="!borrow.return_date"
                  type="primary"
                  size="small"
                  @click="returnBook(borrow)"
                >
                  归还
                </el-button>
              </div>
            </div>
          </div>
          <div v-else class="empty-data">
            <el-empty description="暂无借阅记录" />
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card class="activity-card elevation-1" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>系统通知</span>
              <el-badge :value="notifications.length" class="notification-badge" />
            </div>
          </template>
          <div v-if="notifications.length" class="notification-list">
            <div
              v-for="notification in notifications"
              :key="notification.id"
              class="notification-item"
              :class="notification.type"
            >
              <el-icon><InfoFilled /></el-icon>
              <div class="notification-content">
                <div class="notification-title">{{ notification.title }}</div>
                <div class="notification-message">{{ notification.message }}</div>
                <div class="notification-time">{{ formatDate(notification.created_at) }}</div>
              </div>
            </div>
          </div>
          <div v-else class="empty-data">
            <el-empty description="暂无新通知" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Document,
  Box,
  Reading,
  User,
  UserFilled,
  TrendCharts,
  Warning,
  InfoFilled,
  ArrowUp,
  ArrowDown
} from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import request from '../utils/request'
import { formatDate } from '../utils/format'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const authStore = useAuthStore()
const user = computed(() => authStore.user)

// 响应式数据
const stats = ref({})
const recentBorrows = ref([])
const notifications = ref([])
const borrowChartRef = ref()
const categoryChartRef = ref()
let borrowChart = null
let categoryChart = null
const borrowChartPeriod = ref('month')

// 计算属性
const isStaffOrAdmin = computed(() => {
  return user.value.role === 'admin' || user.value.role === 'staff'
})

// 获取统计数据
const getStats = async () => {
  try {
    const response = await request.get('/v1/stats/dashboard')
    // request拦截器已经直接返回了response.data
    stats.value = response
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 获取最近借阅
const getRecentBorrows = async () => {
  try {
    const response = await request.get('/v1/borrow/my')
    recentBorrows.value = response.slice(0, 5)
  } catch (error) {
    console.error('获取借阅记录失败:', error)
  }
}

// 获取系统通知
const getNotifications = async () => {
  if (!isStaffOrAdmin.value) return

  try {
    // 模拟通知数据
    notifications.value = [
      {
        id: 1,
        type: 'warning',
        title: '图书即将到期',
        message: '《Vue.js实战》还有2天到期，请及时归还',
        created_at: new Date().toISOString()
      },
      {
        id: 2,
        type: 'info',
        title: '新书上架',
        message: '本月新增图书50本，欢迎借阅',
        created_at: new Date(Date.now() - 86400000).toISOString()
      }
    ]
  } catch (error) {
    console.error('获取通知失败:', error)
  }
}

// 判断是否逾期
const isOverdue = (borrow) => {
  return borrow.status === 'active' && new Date(borrow.due_date) < new Date()
}

// 归还图书
const returnBook = async (borrow) => {
  try {
    await request.put(`/v1/borrow/${borrow.id}/return`)
    ElMessage.success('归还成功')
    getRecentBorrows()
    getStats()
  } catch (error) {
    ElMessage.error('归还失败')
  }
}

// 查看所有借阅
const viewAllBorrows = () => {
  router.push('/borrow-records')
}

// 初始化图表
const initCharts = () => {
  if (borrowChartRef.value) {
    borrowChart = echarts.init(borrowChartRef.value)
  }
  if (categoryChartRef.value) {
    categoryChart = echarts.init(categoryChartRef.value)
  }
}

// 更新图表
const updateCharts = () => {
  // 借阅趋势图
  const borrowOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'line'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: ['1月', '2月', '3月', '4月', '5月', '6月']
    },
    yAxis: {
      type: 'value'
    },
    series: [{
      data: [45, 52, 48, 61, 55, 67],
      type: 'line',
      smooth: true,
      areaStyle: {
        opacity: 0.3
      },
      itemStyle: {
        color: '#409eff'
      },
      lineStyle: {
        width: 3
      }
    }]
  }

  // 分类饼图
  const categoryOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center'
    },
    series: [{
      name: '图书分类',
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['40%', '50%'],
      data: [
        { value: 35, name: '文学', itemStyle: { color: '#409eff' } },
        { value: 28, name: '科技', itemStyle: { color: '#67c23a' } },
        { value: 20, name: '历史', itemStyle: { color: '#e6a23c' } },
        { value: 15, name: '艺术', itemStyle: { color: '#f56c6c' } },
        { value: 12, name: '其他', itemStyle: { color: '#909399' } }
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

// 处理窗口大小变化
const handleResize = () => {
  if (borrowChart) {
    borrowChart.resize()
  }
  if (categoryChart) {
    categoryChart.resize()
  }
}

// 生命周期钩子
onMounted(() => {
  getStats()
  getRecentBorrows()
  getNotifications()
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
.dashboard-container {
  padding: var(--spacing-lg);
  min-height: 100vh;
  background: var(--bg-color);
}

.welcome-section {
  margin-bottom: var(--spacing-xl);
  animation: fadeIn 0.5s ease;
}

.welcome-section h1 {
  font-size: 28px;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.welcome-section p {
  color: var(--text-secondary);
  font-size: 16px;
}

.stats-section {
  margin-bottom: var(--spacing-xl);
}

.stat-card {
  border-radius: var(--border-radius-lg);
  overflow: hidden;
  transition: all var(--transition-normal);
}

.stat-card:hover {
  transform: translateY(-4px);
}

.stat-content {
  display: flex;
  align-items: center;
  padding: var(--spacing-md);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: var(--border-radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  margin-right: var(--spacing-md);
  color: white;
}

.stat-icon.primary {
  background: linear-gradient(135deg, #409eff, #69c0ff);
}

.stat-icon.success {
  background: linear-gradient(135deg, #67c23a, #95de64);
}

.stat-icon.warning {
  background: linear-gradient(135deg, #e6a23c, #ebb563);
}

.stat-icon.info {
  background: linear-gradient(135deg, #909399, #b1b3b8);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: var(--text-primary);
  line-height: 1;
}

.stat-label {
  color: var(--text-secondary);
  font-size: 14px;
  margin-top: 4px;
}

.stat-trend {
  font-size: 12px;
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.stat-trend.positive {
  color: var(--success-color);
}

.stat-trend.warning {
  color: var(--warning-color);
}

.stat-trend.neutral {
  color: var(--text-secondary);
}

.charts-section {
  margin-bottom: var(--spacing-xl);
}

.chart-card {
  border-radius: var(--border-radius-lg);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.chart-container {
  height: 300px;
}

.activity-section {
  .activity-card {
    border-radius: var(--border-radius-lg);
  }
}

.activity-list,
.notification-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.activity-item {
  display: flex;
  align-items: center;
  padding: var(--spacing-md);
  background: var(--bg-color);
  border-radius: var(--border-radius-md);
  transition: all var(--transition-fast);
}

.activity-item:hover {
  background: var(--primary-light);
  transform: translateX(4px);
}

.activity-item.overdue {
  border-left: 4px solid var(--error-color);
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--primary-color);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: var(--spacing-md);
}

.activity-content {
  flex: 1;
}

.activity-title {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.activity-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.activity-action {
  margin-left: var(--spacing-md);
}

.notification-item {
  display: flex;
  align-items: flex-start;
  padding: var(--spacing-md);
  background: var(--bg-color);
  border-radius: var(--border-radius-md);
  border-left: 4px solid;
}

.notification-item.warning {
  border-left-color: var(--warning-color);
}

.notification-item.info {
  border-left-color: var(--info-color);
}

.notification-item.danger {
  border-left-color: var(--error-color);
}

.notification-content {
  flex: 1;
  margin-left: var(--spacing-md);
}

.notification-title {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.notification-message {
  color: var(--text-secondary);
  font-size: 14px;
  margin-bottom: 4px;
}

.notification-time {
  font-size: 12px;
  color: var(--text-disabled);
}

.empty-data {
  padding: var(--spacing-xl) 0;
  text-align: center;
}

.elevation-1 {
  box-shadow: var(--shadow-sm);
}

.elevation-2 {
  box-shadow: var(--shadow-md);
}

@media (max-width: 768px) {
  .dashboard-container {
    padding: var(--spacing-md);
  }

  .stat-value {
    font-size: 24px;
  }

  .chart-container {
    height: 200px;
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>