<template>
  <div class="test-item-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>测试项目配置</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            添加测试项目
          </el-button>
        </div>
      </template>

      <el-table :data="testItems" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="测试名称" width="200" />
        <el-table-column prop="command" label="执行指令/脚本" />
        <el-table-column prop="estimated_minutes" label="预计耗时(分)" width="120" />
        <el-table-column prop="description" label="说明" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="editItem(row)">编辑</el-button>
            <el-divider direction="vertical" />
            <el-button type="danger" link size="small" @click="deleteItem(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showAddDialog" :title="form.id ? '编辑测试项' : '添加测试项'" width="500px" @closed="resetForm">
      <el-form :model="form" ref="formRef" label-width="120px">
        <el-form-item label="测试名称" prop="name" :rules="[{ required: true, message: '必填' }]">
          <el-input v-model="form.name" placeholder="例如: Memtest86, StressAppTest" />
        </el-form-item>
        <el-form-item label="执行指令" prop="command" :rules="[{ required: true, message: '必填' }]">
          <el-input type="textarea" v-model="form.command" rows="3" placeholder="例如: ./run_test.sh --duration 24h" />
        </el-form-item>
        <el-form-item label="预计耗时(分)" prop="estimated_minutes">
          <el-input-number v-model="form.estimated_minutes" :min="0" />
        </el-form-item>
        <el-form-item label="说明" prop="description">
          <el-input type="textarea" v-model="form.description" rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveItem">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { testItemAPI } from '@/api/modules'
import { ElMessage, ElMessageBox } from 'element-plus'

const testItems = ref([])
const showAddDialog = ref(false)
const formRef = ref(null)
const form = ref({
  id: null,
  name: '',
  command: '',
  estimated_minutes: 0,
  description: ''
})

const fetchItems = async () => {
  const res = await testItemAPI.list()
  testItems.value = res.data
}

const editItem = (row) => {
  form.value = { ...row }
  showAddDialog.value = true
}

const deleteItem = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除吗？', '提示', { type: 'warning' })
    await testItemAPI.delete(id)
    ElMessage.success('删除成功')
    fetchItems()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const saveItem = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (form.value.id) {
          await testItemAPI.update(form.value.id, form.value)
        } else {
          await testItemAPI.create(form.value)
        }
        ElMessage.success('保存成功')
        showAddDialog.value = false
        fetchItems()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '保存失败')
      }
    }
  })
}

const resetForm = () => {
  form.value = { id: null, name: '', command: '', estimated_minutes: 0, description: '' }
}

onMounted(() => {
  fetchItems()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
