<template>
  <div class="notifications">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>通知中心</span>
          <el-button type="primary" link @click="markAllAsRead" :disabled="notifications.length === 0">
            全部标记为已读
          </el-button>
        </div>
      </template>
      
      <el-empty v-if="notifications.length === 0" description="暂无通知" />
      
      <el-timeline v-else>
        <el-timeline-item
          v-for="notification in notifications"
          :key="notification.id"
          :timestamp="formatTime(notification.created_at)"
          placement="top"
        >
          <el-card
            class="notification-card"
            :class="{ unread: notification.is_read === 0, 'delay-alert': notification.notification_type === 'delay' }"
          >
            <div class="notification-content">
              <div class="notification-message">{{ notification.message }}</div>
              <div class="notification-actions">
                <el-button
                  v-if="notification.notification_type === 'delay' && notification.related_wo"
                  type="warning"
                  size="small"
                  @click="goReschedule(notification)"
                >
                  查看影响 / 重新排期
                </el-button>
                <el-button
                  v-if="notification.is_read === 0"
                  type="primary"
                  link
                  @click="markAsRead(notification.id)"
                >
                  标记为已读
                </el-button>
                <el-tag v-if="notification.related_wo" size="small">{{ notification.related_wo }}</el-tag>
              </div>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { notificationAPI } from '@/api/modules'

const router = useRouter()

const notifications = ref([])

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) {
    return '刚刚'
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  } else {
    return date.toLocaleDateString()
  }
}

const fetchNotifications = async () => {
  try {
    const response = await notificationAPI.list({ limit: 50 })
    notifications.value = response.data
  } catch (error) {
    console.error('Failed to fetch notifications:', error)
  }
}

const markAsRead = async (id) => {
  try {
    await notificationAPI.markAsRead(id)
    ElMessage.success('已标记为已读')
    fetchNotifications()
  } catch (error) {
    console.error('Failed to mark notification as read:', error)
  }
}

const markAllAsRead = async () => {
  try {
    await notificationAPI.markAllAsRead()
    ElMessage.success('已全部标记为已读')
    fetchNotifications()
  } catch (error) {
    console.error('Failed to mark all notifications as read:', error)
  }
}

const goReschedule = async (notification) => {
  // 标记为已读（若未读）
  if (notification.is_read === 0) {
    try { await notificationAPI.markAsRead(notification.id) } catch (_) {}
  }
  router.push({ path: '/reschedule', query: { wo_id: notification.related_wo } })
}

onMounted(() => {
  fetchNotifications()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.notification-card {
  margin-bottom: 10px;
  transition: all 0.3s;
}

.notification-card.unread {
  border-left: 4px solid #409eff;
  background-color: #f0f7ff;
}

.notification-card.delay-alert {
  border-left: 4px solid #e6a23c;
  background-color: #fdf6ec;
}

.notification-card.delay-alert.unread {
  border-left: 4px solid #e6a23c;
  background-color: #fdf1e0;
}

.notification-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.notification-message {
  flex: 1;
  font-size: 14px;
  color: #333;
}

.notification-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
</style>
