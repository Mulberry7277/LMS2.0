<template>
  <el-container class="layout-container">
    <el-aside width="240px" class="glass-sidebar">
      <div class="logo">
        <div class="logo-icon">
          <el-icon :size="32"><DataBoard /></el-icon>
        </div>
        <div class="logo-text">
          <h3>LMS</h3>
          <span>实验室管理系统</span>
        </div>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        class="modern-menu"
      >
        <el-menu-item index="/dashboard" class="menu-item">
          <el-icon class="menu-icon"><DataBoard /></el-icon>
          <span class="menu-text">仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/notifications" class="menu-item">
          <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="badge-item">
            <el-icon class="menu-icon"><Bell /></el-icon>
            <span class="menu-text">通知中心</span>
          </el-badge>
        </el-menu-item>
        <el-menu-item v-if="authStore.hasRole(['SA', 'LA'])" index="/master-data" class="menu-item">
          <el-icon class="menu-icon"><Setting /></el-icon>
          <span class="menu-text">基础数据</span>
        </el-menu-item>
        <el-menu-item v-if="authStore.hasRole(['SA', 'LA'])" index="/sut-management" class="menu-item">
          <el-icon class="menu-icon"><Monitor /></el-icon>
          <span class="menu-text">被测机管理</span>
        </el-menu-item>
        <el-menu-item v-if="authStore.hasRole(['SA', 'LA'])" index="/test-items" class="menu-item">
          <el-icon class="menu-icon"><Connection /></el-icon>
          <span class="menu-text">测试项配置</span>
        </el-menu-item>
        <el-menu-item v-if="authStore.hasRole(['SA', 'LA'])" index="/work-orders/create" class="menu-item">
          <el-icon class="menu-icon"><DocumentAdd /></el-icon>
          <span class="menu-text">创建工单</span>
        </el-menu-item>
        <el-menu-item index="/change-password" class="menu-item">
          <el-icon class="menu-icon"><Lock /></el-icon>
          <span class="menu-text">修改密码</span>
        </el-menu-item>
        <el-menu-item v-if="authStore.hasRole('SA')" index="/user-management" class="menu-item">
          <el-icon class="menu-icon"><UserFilled /></el-icon>
          <span class="menu-text">用户管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="glass-header">
        <div class="header-content">
          <div class="page-info">
            <el-icon class="page-icon"><Location /></el-icon>
            <span class="page-title">{{ pageTitle }}</span>
          </div>
          <div class="user-info">
            <el-dropdown @command="handleCommand" trigger="click">
              <div class="user-dropdown">
                <el-avatar :size="40" class="user-avatar">{{ authStore.user?.username?.charAt(0).toUpperCase() || 'U' }}</el-avatar>
                <div class="user-details">
                  <div class="user-name">{{ authStore.user?.username }}</div>
                  <el-tag size="small" :type="getRoleType(authStore.userRole)" class="user-role">
                    {{ getRoleText(authStore.userRole) }}
                  </el-tag>
                </div>
                <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
              </div>
              <template #dropdown>
                <el-dropdown-menu class="user-dropdown-menu">
                  <el-dropdown-item command="logout">
                    <el-icon><SwitchButton /></el-icon>
                    退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </el-header>
      
      <el-main class="modern-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { notificationAPI } from '@/api/modules'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const unreadCount = ref(0)

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const titles = {
    '/dashboard': '仪表盘',
    '/notifications': '通知中心',
    '/master-data': '基础数据管理',
    '/work-orders/create': '创建工单',
    '/change-password': '修改密码',
    '/user-management': '用户管理'
  }
  return titles[route.path] || 'Lab Management System'
})

const getRoleType = (role) => {
  const types = {
    SA: 'danger',
    LA: 'warning',
    LT: 'success',
    PO: 'info'
  }
  return types[role] || 'info'
}

const getRoleText = (role) => {
  const texts = {
    SA: '系统管理员',
    LA: '实验室管理员',
    LT: '实验室测试员',
    PO: '项目经理'
  }
  return texts[role] || role
}

const handleCommand = (command) => {
  if (command === 'logout') {
    authStore.logout()
    router.push('/login')
  }
}

const fetchUnreadCount = async () => {
  try {
    const response = await notificationAPI.getUnreadCount()
    unreadCount.value = response.data.count
  } catch (error) {
    console.error('Failed to fetch unread count:', error)
  }
}

onMounted(() => {
  fetchUnreadCount()
})

watch(() => route.path, () => {
  fetchUnreadCount()
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  background: transparent;
}

.glass-sidebar {
  background: var(--glass-bg);
  backdrop-filter: var(--glass-backdrop);
  -webkit-backdrop-filter: var(--glass-backdrop);
  border-right: var(--glass-border);
  box-shadow: 4px 0 24px var(--glass-shadow);
  z-index: 10;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: transparent;
  border-bottom: var(--glass-border);
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: rgba(58, 123, 213, 0.1);
  border: 1px solid var(--tech-accent-blue);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--tech-accent-blue);
  box-shadow: 0 0 10px rgba(58, 123, 213, 0.2);
}

.logo-text {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.logo-text h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(90deg, var(--tech-text-primary), var(--tech-accent-blue));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  line-height: 1.2;
  letter-spacing: 1px;
}

.logo-text span {
  font-size: 10px;
  color: var(--tech-text-secondary);
  font-weight: 400;
  letter-spacing: 0.5px;
}

.modern-menu {
  border: none;
  background: transparent;
  padding: 12px;
  flex: 1;
}

.menu-item {
  margin-bottom: 8px;
  border-radius: 8px;
  padding: 0 12px;
  height: 44px;
  display: flex;
  align-items: center;
  transition: all 0.3s ease;
  color: var(--tech-text-secondary);
}

.menu-item:hover {
  background: rgba(58, 123, 213, 0.05);
  color: var(--tech-text-primary);
}

.menu-item.is-active {
  background: rgba(58, 123, 213, 0.1);
  border: 1px solid var(--tech-border);
  box-shadow: inset 0 0 10px rgba(58, 123, 213, 0.05);
  color: var(--tech-accent-blue);
}

.menu-icon {
  font-size: 18px;
  margin-right: 12px;
  transition: all 0.3s ease;
}

.menu-item.is-active .menu-icon {
  color: var(--tech-accent-blue);
  filter: drop-shadow(0 0 5px rgba(58, 123, 213, 0.3));
}

.menu-text {
  font-size: 14px;
  font-weight: 500;
  transition: color 0.3s ease;
}

.badge-item {
  margin-right: 8px;
}

.badge-item :deep(.el-badge__content) {
  background: #ff0055;
  border: none;
  box-shadow: 0 0 8px rgba(255, 0, 85, 0.5);
}

.glass-header {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: var(--glass-border);
  padding: 0 24px;
  height: 72px;
  display: flex;
  align-items: center;
  z-index: 5;
  box-shadow: 0 2px 10px rgba(0,0,0,0.02);
}

.header-content {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-icon {
  font-size: 20px;
  color: var(--tech-accent-blue);
  filter: drop-shadow(0 0 5px rgba(58, 123, 213, 0.3));
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--tech-text-primary);
  letter-spacing: 0.5px;
}

.user-info {
  display: flex;
  align-items: center;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 6px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: rgba(58, 123, 213, 0.05);
  border: 1px solid transparent;
}

.user-dropdown:hover {
  background: rgba(58, 123, 213, 0.1);
  border-color: var(--tech-border);
}

.user-avatar {
  background: transparent;
  border: 1px solid var(--tech-accent-blue);
  color: var(--tech-accent-blue);
  font-weight: 600;
  box-shadow: 0 0 8px rgba(58, 123, 213, 0.2);
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--tech-text-primary);
}

.user-role {
  font-size: 11px;
  font-weight: 500;
  padding: 2px 8px;
  border-radius: 4px;
  background: var(--tech-accent-blue);
  color: #fff;
}

.dropdown-icon {
  font-size: 14px;
  color: var(--tech-text-secondary);
  transition: all 0.2s ease;
}

.user-dropdown:hover .dropdown-icon {
  color: var(--tech-accent-blue);
}

.user-dropdown-menu {
  background: var(--tech-bg-secondary) !important;
  border: var(--glass-border) !important;
  border-radius: 8px;
  box-shadow: var(--glass-shadow) !important;
  padding: 8px;
}

.user-dropdown-menu :deep(.el-dropdown-menu__item) {
  padding: 10px 16px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 500;
  color: var(--tech-text-primary);
  transition: all 0.2s ease;
}

.user-dropdown-menu :deep(.el-dropdown-menu__item:hover) {
  background: rgba(58, 123, 213, 0.08);
  color: var(--tech-accent-blue);
}

.modern-main {
  background: transparent;
  padding: 24px;
  overflow: auto;
  position: relative;
}
</style>
