import api from './index'

export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getCurrentUser: () => api.get('/auth/me'),
  getAllUsers: () => api.get('/auth/users'),
  changePassword: (data) => api.post('/auth/change-password', data),
  resetPassword: (userId, data) => api.post(`/auth/reset-password/${userId}`, data),
  deleteUser: (userId) => api.delete(`/auth/users/${userId}`)
}

export const workOrderAPI = {
  list: (params) => api.get('/work-orders', { params }),
  get: (id) => api.get(`/work-orders/${id}`),
  create: (data) => api.post('/work-orders', data),
  update: (id, data) => api.put(`/work-orders/${id}`, data),
  delete: (id) => api.delete(`/work-orders/${id}`),
  deletePreview: (ids) => api.get(`/work-orders/delete-preview?ids=${ids}`),
  deleteAndApply: (data) => api.post('/work-orders/delete-and-apply', data),
  bulkReschedule: (data) => api.post('/work-orders/bulk-reschedule', data),
  reOptimize: () => api.post('/work-orders/re-optimize'),
  archive: (id) => api.post(`/work-orders/${id}/archive`),
  addRemark: (id, data) => api.post(`/work-orders/${id}/remarks`, data),
  deleteRemark: (id, remarkId) => api.delete(`/work-orders/${id}/remarks/${remarkId}`),
}


export const productPNAPI = {
  list: (params) => api.get('/product-pns', { params }),
  get: (id) => api.get(`/product-pns/${id}`),
  getUsage: (id) => api.get(`/product-pns/${id}/usage`),
  create: (data) => api.post('/product-pns', data),
  update: (id, data) => api.put(`/product-pns/${id}`, data),
  delete: (id) => api.delete(`/product-pns/${id}`),
  import: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/product-pns/import', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}

export const projectAPI = {
  list: (params) => api.get('/projects', { params }),
  get: (id) => api.get(`/projects/${id}`),
  getUsage: (id) => api.get(`/projects/${id}/usage`),
  create: (data) => api.post('/projects', data),
  update: (id, data) => api.put(`/projects/${id}`, data),
  delete: (id) => api.delete(`/projects/${id}`),
  clone: (id) => api.post(`/projects/${id}/clone`),
  generateProjId: () => api.get('/projects/generate-proj-id'),
  import: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/projects/import', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}

export const chamberAPI = {
  list: (params) => api.get('/chambers', { params }),
  create: (data) => api.post('/chambers', data),
  update: (id, data) => api.put(`/chambers/${id}`, data),
  delete: (id) => api.delete(`/chambers/${id}`)
}

export const chamberAllocationAPI = {
  list: (params) => api.get('/chamber-allocations', { params }),
  create: (data) => api.post('/chamber-allocations', data),
  update: (id, data) => api.patch(`/chamber-allocations/${id}`, data),
  delete: (id) => api.delete(`/chamber-allocations/${id}`)
}

export const notificationAPI = {
  list: (params) => api.get('/notifications', { params }),
  getUnreadCount: () => api.get('/notifications/unread-count'),
  markAsRead: (id) => api.put(`/notifications/${id}/read`),
  markAllAsRead: () => api.put('/notifications/read-all')
}

export const sutAPI = {
  list: (params) => api.get('/suts', { params }),
  create: (data) => api.post('/suts', data),
  update: (id, data) => api.put(`/suts/${id}`, data),
  delete: (id) => api.delete(`/suts/${id}`)
}

export const testItemAPI = {
  list: (params) => api.get('/test-items', { params }),
  create: (data) => api.post('/test-items', data),
  update: (id, data) => api.put(`/test-items/${id}`, data),
  delete: (id) => api.delete(`/test-items/${id}`)
}

export const automatedTestAPI = {
  execute: (data) => api.post('/automated-tests/execute', data),
  getExecutions: (woId) => api.get(`/automated-tests/executions/${woId}`),
  getLogs: (executionId) => api.get(`/automated-tests/logs/${executionId}`)
}
