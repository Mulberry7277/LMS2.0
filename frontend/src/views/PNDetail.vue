<template>
  <div class="pn-detail">
    <div class="page-header">
      <el-button link @click="goBack" class="back-btn">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <div class="header-title">
        <el-icon class="header-icon"><Document /></el-icon>
        内存PN详情
      </div>
    </div>

    <div class="detail-container">
      <el-card class="detail-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="card-title">基本信息</span>
          </div>
        </template>
        
        <el-descriptions :column="2" border class="modern-descriptions">
          <el-descriptions-item label="PN代码">{{ productPN.pn_code }}</el-descriptions-item>
          <el-descriptions-item label="FRU">{{ productPN.fru }}</el-descriptions-item>
          <el-descriptions-item label="内存类型">{{ productPN.memory_type }}</el-descriptions-item>
          <el-descriptions-item label="容量">{{ productPN.capacity }}</el-descriptions-item>
          <el-descriptions-item label="代次">{{ productPN.generation }}</el-descriptions-item>
          <el-descriptions-item label="频率">{{ productPN.frequency }}</el-descriptions-item>
          <el-descriptions-item label="供应商">{{ productPN.supplier }}</el-descriptions-item>
          <el-descriptions-item label="供应商料号">{{ productPN.supplier_part_number }}</el-descriptions-item>
          <el-descriptions-item label="Die/Wafer Tech/Package" :span="2">
            {{ productPN.die_wafer_tech_package }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <div class="action-bar">
        <el-button type="primary" @click="handleEdit" class="edit-btn">
          <el-icon><Edit /></el-icon>
          编辑PN
        </el-button>
        <el-button type="danger" @click="handleDelete" class="delete-btn">
          <el-icon><Delete /></el-icon>
          删除PN
        </el-button>
      </div>
    </div>

    <el-dialog v-model="editDialogVisible" title="编辑PN" width="600px" class="modern-dialog">
      <el-form :model="editForm" :rules="editRules" ref="editFormRef" label-width="140px">
        <el-form-item label="PN代码" prop="pn_code">
          <el-input v-model="editForm.pn_code" placeholder="请输入PN代码" />
        </el-form-item>
        <el-form-item label="FRU" prop="fru">
          <el-input v-model="editForm.fru" placeholder="请输入FRU" />
        </el-form-item>
        <el-form-item label="内存类型" prop="memory_type">
          <el-input v-model="editForm.memory_type" placeholder="请输入内存类型" />
        </el-form-item>
        <el-form-item label="容量" prop="capacity">
          <el-input v-model="editForm.capacity" placeholder="请输入容量" />
        </el-form-item>
        <el-form-item label="代次" prop="generation">
          <el-input v-model="editForm.generation" placeholder="请输入代次" />
        </el-form-item>
        <el-form-item label="频率" prop="frequency">
          <el-input v-model="editForm.frequency" placeholder="请输入频率" />
        </el-form-item>
        <el-form-item label="供应商" prop="supplier">
          <el-select v-model="editForm.supplier" placeholder="请选择供应商" style="width: 100%">
            <el-option
              v-for="option in supplierOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="供应商料号" prop="supplier_part_number">
          <el-input v-model="editForm.supplier_part_number" placeholder="请输入供应商料号" />
        </el-form-item>
        <el-form-item label="Die/Wafer Tech/Package" prop="die_wafer_tech_package">
          <el-input v-model="editForm.die_wafer_tech_package" placeholder="请输入Die/Wafer Tech/Package" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false" class="cancel-btn">取消</el-button>
        <el-button type="primary" @click="confirmEdit" class="confirm-btn">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { productPNAPI } from '@/api/modules'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const productPN = ref({
  id: null,
  pn_code: '',
  fru: '',
  memory_type: '',
  capacity: '',
  generation: '',
  frequency: '',
  name: '',
  supplier: '',
  supplier_part_number: '',
  die_wafer_tech_package: '',
  category: ''
})

const editDialogVisible = ref(false)
const editFormRef = ref(null)
const editForm = ref({
  id: null,
  pn_code: '',
  fru: '',
  memory_type: '',
  capacity: '',
  generation: '',
  frequency: '',
  name: '',
  supplier: '',
  supplier_part_number: '',
  die_wafer_tech_package: ''
})

const supplierOptions = [
  { label: 'Samsung', value: 'Samsung' },
  { label: 'SK Hynix', value: 'SK Hynix' },
  { label: 'Micron', value: 'Micron' },
  { label: 'Ramaxel', value: 'Ramaxel' },
  { label: 'CXMT', value: 'CXMT' },
  { label: 'Kingston', value: 'Kingston' },
  { label: 'Tigo', value: 'Tigo' },
  { label: 'Longsys', value: 'Longsys' },
  { label: 'other', value: 'other' }
]

const editRules = {
  pn_code: [{ required: true, message: '请输入PN代码', trigger: 'blur' }]
}

const fetchProductPN = async () => {
  loading.value = true
  try {
    const response = await productPNAPI.get(route.params.id)
    productPN.value = response.data
    editForm.value = { ...response.data }
  } catch (error) {
    console.error('Failed to fetch product PN:', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.back()
}

const handleEdit = () => {
  editDialogVisible.value = true
}

const confirmEdit = async () => {
  if (!editFormRef.value) return
  
  await editFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await productPNAPI.update(editForm.value.id, editForm.value)
        ElMessage.success('PN更新成功')
        editDialogVisible.value = false
        fetchProductPN()
      } catch (error) {
        console.error('Failed to update product PN:', error)
      }
    }
  })
}

const handleDelete = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要删除PN"${productPN.value.pn_code}"吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await productPNAPI.delete(productPN.value.id)
    ElMessage.success('PN删除成功')
    router.push('/master-data')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete product PN:', error)
    }
  }
}

onMounted(() => {
  fetchProductPN()
})
</script>

<style scoped>
.pn-detail {
  padding: 24px;
  background: #f8f9fa;
  min-height: 100vh;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 24px;
}

.back-btn {
  font-size: 14px;
  font-weight: 500;
  color: #409eff;
  padding: 8px 16px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.back-btn:hover {
  background: rgba(64, 158, 255, 0.1);
}

.header-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.header-icon {
  font-size: 20px;
  color: #409eff;
}

.detail-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-card {
  border-radius: 12px;
  border: none;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.modern-descriptions {
  margin-top: 0;
}

.modern-descriptions :deep(.el-descriptions__label) {
  background: #f5f7fa;
  font-weight: 500;
  color: #606266;
  width: 140px;
}

.modern-descriptions :deep(.el-descriptions__content) {
  color: #303133;
  font-size: 14px;
}

.action-bar {
  display: flex;
  gap: 16px;
  padding: 20px 24px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.edit-btn {
  background: #409eff;
  border: none;
  color: #fff;
  padding: 8px 24px;
  font-weight: 500;
  font-size: 14px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.edit-btn:hover {
  opacity: 0.9;
}

.delete-btn {
  background: #f56c6c;
  border: none;
  color: #fff;
  padding: 8px 24px;
  font-weight: 500;
  font-size: 14px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.delete-btn:hover {
  opacity: 0.9;
}

.modern-dialog :deep(.el-dialog__header) {
  background: #f5f7fa;
  padding: 20px 24px;
  border-bottom: 1px solid #ebeef5;
}

.modern-dialog :deep(.el-dialog__title) {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.modern-dialog :deep(.el-dialog__body) {
  padding: 24px;
}

.cancel-btn {
  background: #fff;
  border: 1px solid #dcdfe6;
  color: #606266;
}

.confirm-btn {
  background: #409eff;
  border: none;
  color: #fff;
}
</style>