<template>
  <div class="sut-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>被测机 (SUT) 管理</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            添加SUT
          </el-button>
        </div>
      </template>

      <el-table :data="suts" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="SUT 名称" />
        <el-table-column prop="ip_address" label="IP 地址" />
        <el-table-column prop="mac_address" label="MAC 地址" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status === 'Testing' ? 'warning' : (row.status === 'Idle' ? 'success' : 'info')">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="editSUT(row)">编辑</el-button>
            <el-divider direction="vertical" />
            <el-button type="danger" link size="small" @click="deleteSUT(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showAddDialog" :title="form.id ? '编辑 SUT' : '添加 SUT'" width="400px" @closed="resetForm">
      <el-form :model="form" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name" :rules="[{ required: true, message: '必填' }]">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="IP 地址" prop="ip_address" :rules="[{ required: true, message: '必填' }]">
          <el-input v-model="form.ip_address" />
        </el-form-item>
        <el-form-item label="MAC 地址" prop="mac_address">
          <el-input v-model="form.mac_address" />
        </el-form-item>
        <el-form-item v-if="form.id" label="状态" prop="status">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="Idle" value="Idle" />
            <el-option label="Testing" value="Testing" />
            <el-option label="Offline" value="Offline" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveSUT">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { sutAPI } from '@/api/modules'
import { ElMessage, ElMessageBox } from 'element-plus'

const suts = ref([])
const showAddDialog = ref(false)
const formRef = ref(null)
const form = ref({
  id: null,
  name: '',
  ip_address: '',
  mac_address: '',
  status: 'Idle'
})

const fetchSUTs = async () => {
  const res = await sutAPI.list()
  suts.value = res.data
}

const editSUT = (row) => {
  form.value = { ...row }
  showAddDialog.value = true
}

const deleteSUT = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除吗？', '提示', { type: 'warning' })
    await sutAPI.delete(id)
    ElMessage.success('删除成功')
    fetchSUTs()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const saveSUT = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (form.value.id) {
          await sutAPI.update(form.value.id, form.value)
        } else {
          await sutAPI.create(form.value)
        }
        ElMessage.success('保存成功')
        showAddDialog.value = false
        fetchSUTs()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '保存失败')
      }
    }
  })
}

const resetForm = () => {
  form.value = { id: null, name: '', ip_address: '', mac_address: '', status: 'Idle' }
}

onMounted(() => {
  fetchSUTs()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
