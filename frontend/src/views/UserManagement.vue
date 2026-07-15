<template>
  <div class="user-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            添加用户
          </el-button>
        </div>
      </template>
      
      <el-table :data="users" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="role" label="角色" width="120">
          <template #default="{ row }">
            <el-tag :type="getRoleType(row.role)">{{ row.role }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="warning" link @click="handleResetPassword(row)">重置密码</el-button>
            <el-button v-if="row.id !== currentUser.id" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog v-model="showAddDialog" title="添加用户" width="500px">
      <el-form :model="addForm" :rules="addRules" ref="addFormRef" label-width="100px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="addForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="addForm.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="addForm.role" placeholder="请选择角色">
            <el-option label="System Admin (SA)" value="SA" />
            <el-option label="Lab Admin (LA)" value="LA" />
            <el-option label="Lab Tester (LT)" value="LT" />
            <el-option label="Project Owner (PO)" value="PO" />
          </el-select>
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="addForm.email" placeholder="请输入邮箱" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleAddUser" :loading="addLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showResetDialog" title="重置密码" width="500px">
      <el-form :model="resetForm" :rules="resetRules" ref="resetFormRef" label-width="120px">
        <el-form-item label="用户名">
          <el-input v-model="resetForm.username" disabled />
        </el-form-item>
        <el-form-item label="新密码" prop="new_password">
          <el-input v-model="resetForm.new_password" type="password" placeholder="请输入新密码" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm_password">
          <el-input v-model="resetForm.confirm_password" type="password" placeholder="请再次输入新密码" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showResetDialog = false">取消</el-button>
        <el-button type="primary" @click="handleConfirmReset" :loading="resetLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { authAPI } from '@/api/modules'

const authStore = useAuthStore()
const currentUser = authStore.user

const loading = ref(false)
const users = ref([])

const showAddDialog = ref(false)
const addFormRef = ref(null)
const addLoading = ref(false)
const addForm = reactive({
  username: '',
  password: '',
  role: 'LT',
  email: ''
})

const showResetDialog = ref(false)
const resetFormRef = ref(null)
const resetLoading = ref(false)
const resetForm = reactive({
  user_id: null,
  username: '',
  new_password: '',
  confirm_password: ''
})

const addRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
  email: [{ type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== resetForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const resetRules = {
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const getRoleType = (role) => {
  const types = {
    SA: 'danger',
    LA: 'warning',
    LT: 'success',
    PO: 'info'
  }
  return types[role] || 'info'
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const response = await authAPI.getAllUsers()
    users.value = response.data
  } catch (error) {
    console.error('Failed to fetch users:', error)
  } finally {
    loading.value = false
  }
}

const handleAddUser = async () => {
  if (!addFormRef.value) return
  
  await addFormRef.value.validate(async (valid) => {
    if (valid) {
      addLoading.value = true
      try {
        await authAPI.register(addForm)
        ElMessage.success('用户添加成功')
        showAddDialog.value = false
        addForm.username = ''
        addForm.password = ''
        addForm.email = ''
        fetchUsers()
      } catch (error) {
        console.error('Failed to add user:', error)
      } finally {
        addLoading.value = false
      }
    }
  })
}

const handleResetPassword = (user) => {
  resetForm.user_id = user.id
  resetForm.username = user.username
  resetForm.new_password = ''
  resetForm.confirm_password = ''
  showResetDialog.value = true
}

const handleConfirmReset = async () => {
  if (!resetFormRef.value) return
  
  await resetFormRef.value.validate(async (valid) => {
    if (valid) {
      resetLoading.value = true
      try {
        await authAPI.resetPassword(resetForm.user_id, {
          new_password: resetForm.new_password
        })
        ElMessage.success('密码重置成功')
        showResetDialog.value = false
      } catch (error) {
        console.error('Failed to reset password:', error)
      } finally {
        resetLoading.value = false
      }
    }
  })
}

const handleDelete = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户 "${user.username}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    try {
      await authAPI.deleteUser(user.id)
      ElMessage.success('用户删除成功')
      fetchUsers()
    } catch (error) {
      console.error('Failed to delete user:', error)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete cancelled:', error)
    }
  }
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.user-management {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
