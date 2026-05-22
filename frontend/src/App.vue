<template>
  <el-config-provider :locale="zhCn" namespace="el" size="default">
    <router-view />
  </el-config-provider>
</template>

<script setup>
import { ElConfigProvider } from 'element-plus'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import { useThemeStore } from './store/theme'
import { onMounted } from 'vue'

// 初始化主题
const themeStore = useThemeStore()

onMounted(() => {
  themeStore.loadThemePreference()
})
</script>

<style>
@import './styles/index.scss';
@import './styles/theme.scss';

#app {
  width: 100%;
  height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: var(--bg-color);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 4px;
  transition: background-color var(--transition-fast);
}

::-webkit-scrollbar-thumb:hover {
  background: var(--text-disabled);
}

/* Element Plus 组件样式覆盖 */
.el-card {
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-lg);
}

.el-button {
  border-radius: var(--border-radius-md);
  font-weight: 500;
}

.el-input {
  .el-input__wrapper {
    border-radius: var(--border-radius-md);
    box-shadow: none;
    transition: all var(--transition-fast);
  }

  &:hover .el-input__wrapper {
    box-shadow: var(--shadow-sm);
  }

  &.is-focus .el-input__wrapper {
    box-shadow: 0 0 0 2px var(--primary-light);
  }
}

.el-table {
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  overflow: hidden;

  th {
    background: var(--bg-color);
    color: var(--text-primary);
    font-weight: 600;
  }

  .el-table__row {
    transition: background-color var(--transition-fast);

    &:hover {
      background-color: var(--primary-light);
    }
  }
}

.el-pagination {
  margin-top: var(--spacing-lg);
  justify-content: center;
}

.el-dialog {
  border-radius: var(--border-radius-lg);
}

.el-message-box {
  border-radius: var(--border-radius-md);
}

/* 响应式优化 */
@media (max-width: 768px) {
  .el-table {
    .el-table__header-wrapper,
    .el-table__body-wrapper {
      overflow-x: auto;
    }
  }
}

/* 动画优化 */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all var(--transition-normal);
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>