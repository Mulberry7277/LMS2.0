import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard'
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue')
      },
      {
        path: 'work-orders/create',
        name: 'CreateWorkOrder',
        component: () => import('@/views/CreateWorkOrder.vue')
      },
      {
        path: 'work-orders/:id',
        name: 'WorkOrderDetail',
        component: () => import('@/views/WorkOrderDetail.vue')
      },
      {
        path: 'notifications',
        name: 'Notifications',
        component: () => import('@/views/Notifications.vue')
      },
      {
        path: 'master-data',
        name: 'MasterData',
        component: () => import('@/views/MasterData.vue')
      },
      {
        path: 'product-pns/:id',
        name: 'PNDetail',
        component: () => import('@/views/PNDetail.vue')
      },
      {
        path: 'change-password',
        name: 'ChangePassword',
        component: () => import('@/views/ChangePassword.vue')
      },
      {
        path: 'user-management',
        name: 'UserManagement',
        component: () => import('@/views/UserManagement.vue')
      },
      {
        path: 'reschedule',
        name: 'Reschedule',
        component: () => import('@/views/RescheduleWorkOrders.vue')
      },
      {
        path: 'delete-reschedule',
        name: 'DeleteReschedule',
        component: () => import('@/views/DeleteReschedule.vue')
      },
      {
        path: 'sut-management',
        name: 'SUTManagement',
        component: () => import('@/views/SUTManagement.vue')
      },
      {
        path: 'test-items',
        name: 'TestItemsManagement',
        component: () => import('@/views/TestItemsManagement.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && authStore.isAuthenticated) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
