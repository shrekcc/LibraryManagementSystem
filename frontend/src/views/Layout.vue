<template>
  <div style="background: red; color: white; padding: 10px; margin-bottom: 10px;">
    Layout组件已加载！用户: {{ user.username }}
  </div>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '200px'" class="sidebar">
      <div class="logo-container">
        <div class="logo-icon" v-if="!isCollapse">
          <el-icon><Library /></el-icon>
        </div>
        <h2 v-if="!isCollapse">图书馆</h2>
      </div>

      <el-scrollbar>
        <el-menu
          :default-active="activeMenu"
          :collapse="isCollapse"
          class="el-menu-vertical"
          :router="true"
          :unique-opened="true"
          background-color="var(--component-bg)"
          text-color="var(--text-secondary)"
          active-text-color="var(--primary-color)"
        >
          <el-menu-item index="/dashboard">
            <el-icon><DataLine /></el-icon>
            <span>仪表盘</span>
          </el-menu-item>

          <el-sub-menu index="books">
            <template #title>
              <el-icon><Document /></el-icon>
              <span>图书管理</span>
            </template>
            <el-menu-item index="/books">
              <el-icon><Library /></el-icon>
              <span>图书列表</span>
            </el-menu-item>
            <el-menu-item index="/categories">
              <el-icon><Files /></el-icon>
              <span>分类管理</span>
            </el-menu-item>
          </el-sub-menu>

          <el-menu-item index="/borrow-records">
            <el-icon><Reading /></el-icon>
            <span>借阅记录</span>
          </el-menu-item>

          <template v-if="isStaffOrAdmin">
            <el-sub-menu index="system">
              <template #title>
                <el-icon><Setting /></el-icon>
                <span>系统管理</span>
              </template>
              <el-menu-item index="/users">
                <el-icon><UserFilled /></el-icon>
                <span>用户管理</span>
              </el-menu-item>
              <el-menu-item index="/stats">
                <el-icon><TrendCharts /></el-icon>
                <span>数据统计</span>
              </el-menu-item>
            </el-sub-menu>
          </template>

          <el-menu-item index="/profile">
            <el-icon><User /></el-icon>
            <span>个人中心</span>
          </el-menu-item>
        </el-menu>
      </el-scrollbar>
    </el-aside>

    <!-- 主容器 -->
    <el-container>
      <!-- 头部 -->
      <el-header class="header" style="position: relative; z-index: 100;">
        <div class="header-left">
          <el-icon
            class="menu-toggle"
            @click="toggleSidebar"
            :style="{ color: 'var(--text-primary)' }"
          >
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>{{ currentRoute }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <!-- 主题切换 -->
          <el-button
            circle
            size="small"
            @click="themeStore.toggleTheme()"
            :title="themeStore.isDark ? '切换浅色主题' : '切换深色主题'"
          >
            <el-icon><Moon v-if="themeStore.isDark" /><Sunny v-else /></el-icon>
          </el-button>

          <!-- 刷新按钮 -->
          <el-button circle size="small" @click="handleRefresh" title="刷新页面">
            <el-icon><Refresh /></el-icon>
          </el-button>

          <!-- 测试退出按钮 -->
          <el-button
            circle
            size="small"
            @click="handleCommand('logout')"
            title="测试退出"
            style="background: #f56c6c; color: white;"
          >
            <el-icon><SwitchButton /></el-icon>
          </el-button>

          <!-- 通知下拉菜单 -->
          <el-dropdown @command="handleCommand" trigger="click" @visible-change="handleDropdownVisible">
            <span class="user-dropdown">
              <el-avatar
                :size="32"
                :src="user.avatar"
                class="user-avatar"
              >
                {{ getUserInitials() }}
              </el-avatar>
              <span class="user-info" v-if="!isCollapse">
                <span class="username">{{ user.full_name || user.username }}</span>
                <el-tag
                  :type="formatUserRole(user.role).type"
                  size="small"
                  style="margin-left: 8px;"
                >
                  {{ formatUserRole(user.role).text }}
                </el-tag>
              </span>
              <el-icon><CaretBottom /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  <span>个人中心</span>
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  <span>退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 主要内容区 -->
      <el-main class="main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <keep-alive>
              <component :is="Component" />
            </keep-alive>
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import {
  DataLine,
  Document,
  Reading,
  Files,
  Calendar,
  Setting,
  User,
  UserFilled,
  CaretBottom,
  Refresh,
  SwitchButton,
  Fold,
  Expand,
  Library,
  TrendCharts,
  Moon,
  Sunny,
  ArrowLeft
} from '@element-plus/icons-vue'
import { useAuthStore } from '../store/auth'
import { formatDate, formatUserRole } from '../utils/format'
import { useThemeStore } from '../store/theme'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const themeStore = useThemeStore()
const isCollapse = ref(false)

const user = computed(() => {
  // 临时测试数据 - 如果真实数据为空，使用这个
  if (Object.keys(authStore.user).length === 0) {
    return {
      username: 'admin',
      full_name: '系统管理员',
      role: 'admin'
    }
  }
  return authStore.user
})

const activeMenu = computed(() => route.path)
const currentRoute = computed(() => {
  const routeMap = {
    '/dashboard': '仪表盘',
    '/books': '图书列表',
    '/categories': '分类管理',
    '/borrow-records': '借阅记录',
    '/users': '用户管理',
    '/stats': '数据统计',
    '/profile': '个人中心'
  }
  return routeMap[route.path] || '未找到页面'
})

const isStaffOrAdmin = computed(() => {
  return user.value.role === 'admin' || user.value.role === 'staff'
})

const toggleSidebar = () => {
  isCollapse.value = !isCollapse.value
  localStorage.setItem('sidebar-collapse', isCollapse.value.toString())
}

const handleRefresh = () => {
  ElMessage.info('刷新成功')
  // 实际刷新页面内容
  const currentPath = route.path
  router.replace({ path: '/redirect' + currentPath })
}

const handleDropdownVisible = (visible) => {
  console.log('Dropdown visible:', visible)
  console.log('Current user:', user.value)
  console.log('Auth store user:', authStore.user)
}

const getUserInitials = () => {
  if (!user.value) return ''
  const name = user.value.full_name || user.value.username || ''
  const initials = name.charAt(0).toUpperCase()
  console.log('getUserInitials called:', { user: user.value, name, initials })
  return initials
}

const handleCommand = async (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'theme':
      themeStore.toggleTheme()
      break
    case 'logout':
      try {
        await ElMessageBox.confirm(
          '确定要退出登录吗？',
          '提示',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        console.log('执行退出...')
        authStore.clearAuth()
        console.log('清除认证后的用户状态:', authStore.user)
        ElMessage.success('已退出登录')
        router.push('/login')
      } catch (error) {
        // 取消退出
      }
      break
  }
}

// 监听路由变化，滚动到顶部
watch(
  () => route.path,
  () => {
    window.scrollTo(0, 0)
  }
)

// 监听用户数据变化
watch(user, (newUser) => {
  console.log('User data changed:', newUser)
  console.log('Auth store user:', authStore.user)
  console.log('Local storage user:', localStorage.getItem('user'))
}, { immediate: true })

// 初始化侧边栏状态
onMounted(() => {
  const savedCollapse = localStorage.getItem('sidebar-collapse')
  if (savedCollapse) {
    isCollapse.value = savedCollapse === 'true'
  }

  // 检查本地存储的用户数据
  const storedUser = localStorage.getItem('user')
  if (storedUser) {
    console.log('Stored user data:', JSON.parse(storedUser))
  }
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  background: var(--bg-color);
}

/* 强制显示用户下拉菜单 */
.el-dropdown {
  z-index: 9999 !important;
}

:deep(.el-dropdown-menu) {
  z-index: 9999 !important;
}

:deep(.el-popper) {
  z-index: 9999 !important;
}

/* 测试样式，让下拉菜单更明显 */
.user-dropdown {
  position: relative;
  z-index: 9999;
}
</style>

/* 侧边栏样式 */
.sidebar {
  background: var(--component-bg);
  border-right: 1px solid var(--border-color);
  transition: width var(--transition-normal);
  overflow: hidden;
}

.logo-container {
  height: var(--el-header-height);
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--component-bg);
  border-bottom: 1px solid var(--border-color);
  padding: 0 var(--spacing-md);
}

.logo-icon {
  font-size: 24px;
  color: var(--primary-color);
  margin-right: 8px;
}

.logo-container h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
}

.el-menu-vertical {
  border-right: none;
}

.el-menu-vertical:not(.el-menu--collapse) {
  width: 200px;
}

/* 头部样式 */
.header {
  background: var(--component-bg);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--spacing-lg);
  height: var(--el-header-height);
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.menu-toggle {
  font-size: 20px;
  cursor: pointer;
  transition: transform var(--transition-fast);
}

.menu-toggle:hover {
  transform: scale(1.1);
}

.header-right {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  cursor: pointer;
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-md);
  transition: background-color var(--transition-fast);
}

.user-dropdown:hover {
  background: var(--bg-color);
}

.user-avatar {
  background-color: var(--primary-color) !important;
  color: white !important;
  font-weight: bold !important;
  font-size: 14px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  border: 1px solid solid !important;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
}

.user-info {
  display: flex;
  align-items: center;
}

.username {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 500;
}

/* 主内容区样式 */
.main {
  background: var(--bg-color);
  overflow-y: auto;
  padding: 0;
}

/* 动画效果 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--transition-normal);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    z-index: 1000;
    transform: translateX(-100%);
    transition: transform var(--transition-normal);
  }

  .sidebar.is-mobile-show {
    transform: translateX(0);
  }

  .header {
    padding: 0 var(--spacing-md);
  }

  .user-info {
    display: none;
  }
}
</style>