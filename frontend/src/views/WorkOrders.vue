<template>
  <div class="work-orders">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>工单管理</span>
          <div class="header-buttons">
            <el-button type="success" :loading="exportLoading" @click="exportWorkOrders">
              <el-icon><Download /></el-icon>
              导出 Excel
            </el-button>
            <el-button type="primary" @click="$router.push('/work-orders/create')" v-if="authStore.hasRole(['SA', 'LA'])">
              <el-icon><Plus /></el-icon>
              创建工单
            </el-button>
          </div>
        </div>
      </template>
      
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane label="待认领" name="Planning" />
        <el-tab-pane label="进行中" name="In_Progress" />
        <el-tab-pane label="审批中" name="Reviewing" />
        <el-tab-pane label="已完成" name="Closed" />
        <el-tab-pane label="已归档" name="Archived" />

      </el-tabs>
      
      <el-table :data="workOrders" v-loading="loading" stripe border class="modern-table">
        <el-table-column prop="id" label="工单号" min-width="130" resizable />
        <el-table-column label="PN" min-width="160" resizable>
          <template #default="{ row }">
            <div class="pn-cell-wrapper">
              <span class="pn-code-link" @click.stop="$router.push(`/pn/${row.pn_id}`)">{{ row.pn_code }}</span>
              <div class="pn-tooltip-card">
                <div class="pn-tooltip-title">{{ row.pn_code }}</div>
                <table class="pn-tooltip-table">
                  <tbody>
                    <tr v-if="row.pn_memory_type"><td class="pt-label">类型</td><td>{{ row.pn_memory_type }}</td></tr>
                    <tr v-if="row.pn_category"><td class="pt-label">分类</td><td>{{ row.pn_category }}</td></tr>
                    <tr v-if="row.pn_capacity"><td class="pt-label">容量</td><td>{{ row.pn_capacity }}</td></tr>
                    <tr v-if="row.pn_generation"><td class="pt-label">代际</td><td>{{ row.pn_generation }}</td></tr>
                    <tr v-if="row.pn_frequency"><td class="pt-label">频率</td><td>{{ row.pn_frequency }}</td></tr>
                    <tr v-if="row.pn_supplier"><td class="pt-label">供应商</td><td>{{ row.pn_supplier }}</td></tr>
                    <tr v-if="row.pn_fru"><td class="pt-label">FRU</td><td>{{ row.pn_fru }}</td></tr>
                    <tr v-if="row.pn_die_wafer"><td class="pt-label">Die/Wafer</td><td class="pt-die">{{ row.pn_die_wafer }}</td></tr>
                  </tbody>
                </table>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="project_code" label="项目" min-width="140" resizable />
        <el-table-column prop="chamber_count" label="温箱数" width="80" align="center" resizable />
        <el-table-column prop="priority" label="优先级" width="90" align="center" resizable>
          <template #default="{ row }">
            <el-dropdown v-if="authStore.hasRole(['SA', 'LA']) && ['Planning', 'In_Progress'].includes(row.status)" trigger="click" @command="(cmd) => handlePriorityChange(row, cmd)">
              <span class="el-dropdown-link" style="cursor: pointer; display: inline-flex; align-items: center; gap: 4px;">
                <el-tag v-if="row.priority === 3" type="danger" effect="dark" size="small">加急</el-tag>
                <el-tag v-else-if="row.priority === 2" type="warning" size="small">高优先</el-tag>
                <span v-else style="color: #909399; font-size: 13px;">普通</span>
                <el-icon size="14" color="#909399"><EditPen /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item :command="3">加急</el-dropdown-item>
                  <el-dropdown-item :command="2">高</el-dropdown-item>
                  <el-dropdown-item :command="1">普通</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <div v-else style="display: inline-flex; align-items: center;">
              <el-tag v-if="row.priority === 3" type="danger" effect="dark" size="small">加急</el-tag>
              <el-tag v-else-if="row.priority === 2" type="warning" size="small">高优先</el-tag>
              <span v-else style="color: #909399; font-size: 13px;">普通</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120" align="center" resizable>
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip resizable>
          <template #default="{ row }">
            <span v-if="row.remark" style="color: #606266; font-size: 13px;">{{ row.remark }}</span>
            <span v-else style="color: #c0c4cc; font-style: italic; font-size: 12px;">—</span>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="创建时间" width="150" align="center" resizable />
        <el-table-column prop="start_date" label="计划开始" width="110" align="center" resizable />
        <el-table-column prop="end_date" label="计划结束" width="110" align="center" resizable />
        <el-table-column prop="actual_start_date" label="实际开始" width="110" align="center" resizable>
          <template #default="{ row }">
            <span :style="row.actual_start_date ? '' : 'color:#c0c4cc;font-style:italic'">
              {{ row.actual_start_date || '—' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="actual_end_date" label="实际结束" width="110" align="center" resizable>
          <template #default="{ row }">
            <span :style="row.actual_end_date ? '' : 'color:#c0c4cc;font-style:italic'">
              {{ row.actual_end_date || '—' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button v-if="row.status === 'Planning' && authStore.hasRole('LT')" type="success" link @click="handleClaim(row)">认领</el-button>
            <el-button v-if="row.status === 'In_Progress' && authStore.hasRole('LT')" type="danger" link @click="handleReturn(row)">退回</el-button>
            <el-button v-if="row.status === 'Reviewing' && authStore.hasRole('PO')" type="warning" link @click="handleReview(row)">审批</el-button>
            <el-button v-if="row.status === 'In_Progress' && authStore.hasRole('LT')" type="primary" link @click="handleSubmitReport(row)">提交报告</el-button>
            <el-button v-if="row.status !== 'Closed' && row.status !== 'Archived' && authStore.hasRole(['SA', 'LA'])" type="info" link @click="handleArchive(row)">归档</el-button>

          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog v-model="claimDialogVisible" title="认领任务" width="500px">
      <el-form :model="claimForm" ref="claimFormRef" label-width="110px">
        <el-form-item label="工单号">
          <el-input v-model="claimForm.wo_id" disabled />
        </el-form-item>
        <el-form-item label="实际开始时间" prop="actual_start_date">
          <el-date-picker
            v-model="claimForm.actual_start_date"
            type="date"
            placeholder="默认为今天"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="claimDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmClaim">确认认领</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="reportDialogVisible" title="提交报告" width="500px">
      <el-form :model="reportForm" :rules="reportRules" ref="reportFormRef" label-width="110px">
        <el-form-item label="工单号">
          <el-input v-model="reportForm.wo_id" disabled />
        </el-form-item>
        <el-form-item label="实际结束时间" prop="actual_end_date">
          <el-date-picker
            v-model="reportForm.actual_end_date"
            type="date"
            placeholder="默认为今天"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="报告链接" prop="report_url">
          <el-input v-model="reportForm.report_url" placeholder="请输入SharePoint报告链接" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reportDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmSubmitReport">提交报告</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="reviewDialogVisible" title="审批报告" width="500px">
      <el-form :model="reviewForm" ref="reviewFormRef" label-width="100px">
        <el-form-item label="工单号">
          <el-input v-model="reviewForm.wo_id" disabled />
        </el-form-item>
        <el-form-item label="报告链接">
          <el-link :href="reviewForm.report_url" target="_blank" type="primary">查看报告</el-link>
        </el-form-item>
        <el-form-item label="审批结果">
          <el-radio-group v-model="reviewForm.approved">
            <el-radio :label="true">通过</el-radio>
            <el-radio :label="false">拒绝</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="拒绝原因" v-if="!reviewForm.approved">
          <el-input v-model="reviewForm.rejection_reason" type="textarea" :rows="3" placeholder="请输入拒绝原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmReview">确认审批</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { workOrderAPI } from '@/api/modules'
import * as XLSX from 'xlsx'

const authStore = useAuthStore()

const loading = ref(false)
const exportLoading = ref(false)
const activeTab = ref('all')
const workOrders = ref([])

const todayStr = () => new Date().toISOString().split('T')[0]

const claimDialogVisible = ref(false)
const claimFormRef = ref(null)
const claimForm = ref({
  wo_id: '',
  actual_start_date: ''
})

const reportDialogVisible = ref(false)
const reportFormRef = ref(null)
const reportForm = ref({
  wo_id: '',
  actual_end_date: '',
  report_url: ''
})
const reportRules = {
  report_url: [{ required: true, message: '请输入报告链接', trigger: 'blur' }]
}

const reviewDialogVisible = ref(false)
const reviewFormRef = ref(null)
const reviewForm = ref({
  wo_id: '',
  report_url: '',
  approved: true,
  rejection_reason: ''
})

const getStatusType = (status) => {
  const types = {
    Planning: 'warning',
    In_Progress: 'primary',
    Reviewing: 'warning',
    Closed: 'success',
    Archived: 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    Planning: '待认领',
    In_Progress: '进行中',
    Reviewing: '审批中',
    Closed: '已完成',
    Archived: '已归档'
  }

  return texts[status] || status
}

const fetchWorkOrders = async () => {
  loading.value = true
  try {
    const params = activeTab.value === 'all' ? {} : { status: activeTab.value }
    const response = await workOrderAPI.list(params)
    const formatDate = (dateStr) => {
      if (!dateStr) return dateStr
      return dateStr.split('T')[0].split(' ')[0]
    }
    const list = response.data.map(wo => ({
      ...wo,
      pn_code: wo.pn_code || 'N/A',
      project_code: wo.project_code || 'N/A',
      start_date: formatDate(wo.start_date),
      end_date: formatDate(wo.end_date),
      actual_start_date: formatDate(wo.actual_start_date),
      actual_end_date: formatDate(wo.actual_end_date),
      estimated_date: formatDate(wo.estimated_date)
    }))
    
    // 排序：按计划开始时间升序（早的在上面）
    list.sort((a, b) => {
      if (!a.start_date) return 1
      if (!b.start_date) return -1
      return a.start_date.localeCompare(b.start_date)
    })
    
    workOrders.value = list
  } catch (error) {
    console.error('Failed to fetch work orders:', error)
  } finally {
    loading.value = false
  }
}

const handlePriorityChange = async (row, newPriority) => {
  if (row.priority === newPriority) return
  
  try {
    await ElMessageBox.confirm(
      '修改优先级并进行排期重算？这将触发现有的未开始工单时间顺延。',
      '修改并进行重排',
      { confirmButtonText: '执行重排', cancelButtonText: '取消', type: 'warning' }
    )
    loading.value = true
    await workOrderAPI.update(row.id, { priority: newPriority })
    const res = await workOrderAPI.reOptimize()
    ElMessage.success(res.data.message || '重排期成功')
    fetchWorkOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to change priority:', error)
      ElMessage.error('修改优先级失败')
    }
  } finally {
    loading.value = false
  }
}

const handleTabChange = () => {
  fetchWorkOrders()
}

const handleView = (row) => {
  ElMessageBox.alert(
    `
    <div>
      <p><strong>工单号:</strong> ${row.id}</p>
      <p><strong>PN:</strong> ${row.pn_code}</p>
      <p><strong>项目:</strong> ${row.project_code}</p>
      <p><strong>状态:</strong> ${getStatusText(row.status)}</p>
      <p><strong>温箱数:</strong> ${row.chamber_count}</p>

      <p><strong>预计日期:</strong> ${row.estimated_date || 'N/A'}</p>
      <p><strong>报告链接:</strong> ${row.report_url || 'N/A'}</p>
    </div>
    `,
    '工单详情',
    { dangerouslyUseHTMLString: true }
  )
}

const handleClaim = (row) => {
  claimForm.value = {
    wo_id: row.id,
    actual_start_date: todayStr()
  }
  claimDialogVisible.value = true
}

const confirmClaim = async () => {
  try {
    await workOrderAPI.update(claimForm.value.wo_id, {
      status: 'In_Progress',
      actual_start_date: claimForm.value.actual_start_date || todayStr()
    })
    ElMessage.success('任务认领成功')
    claimDialogVisible.value = false
    fetchWorkOrders()
  } catch (error) {
    console.error('Failed to claim work order:', error)
  }
}

const handleReturn = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要将工单 ${row.id} 退回待认领状态吗？这会清空认领人和实际开始时间。`,
      '确认退回',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    await workOrderAPI.update(row.id, { status: 'Planning' })
    ElMessage.success('工单已退回')
    fetchWorkOrders()
  } catch (error) {
    if (error !== 'cancel') console.error('Failed to return work order:', error)
  }
}

const handleSubmitReport = (row) => {
  reportForm.value = {
    wo_id: row.id,
    actual_end_date: todayStr(),
    report_url: ''
  }
  reportDialogVisible.value = true
}

const confirmSubmitReport = async () => {
  if (!reportFormRef.value) return

  await reportFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await workOrderAPI.update(reportForm.value.wo_id, {
          status: 'Reviewing',
          report_url: reportForm.value.report_url,
          actual_end_date: reportForm.value.actual_end_date || todayStr()
        })
        ElMessage.success('报告提交成功')
        reportDialogVisible.value = false
        fetchWorkOrders()
      } catch (error) {
        console.error('Failed to submit report:', error)
      }
    }
  })
}

const handleReview = (row) => {
  reviewForm.value = {
    wo_id: row.id,
    report_url: row.report_url,
    approved: true,
    rejection_reason: ''
  }
  reviewDialogVisible.value = true
}

const confirmReview = async () => {
  try {
    const updateData = {
      status: reviewForm.value.approved ? 'Closed' : 'In_Progress'
    }
    
    if (!reviewForm.value.approved) {
      updateData.rejection_reason = reviewForm.value.rejection_reason
    }
    
    await workOrderAPI.update(reviewForm.value.wo_id, updateData)
    ElMessage.success(reviewForm.value.approved ? '审批通过' : '已拒绝')
    reviewDialogVisible.value = false
    fetchWorkOrders()
  } catch (error) {
    console.error('Failed to review work order:', error)
  }
}

const handleArchive = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要归档工单 ${row.id} 吗？归档后该工单将不再占用实验室资源（机台、样品、温箱），系统将自动触发全局重排期。`,
      '确认归档',
      { confirmButtonText: '确定归档', cancelButtonText: '取消', type: 'warning' }
    )
    loading.value = true
    await workOrderAPI.archive(row.id)
    await workOrderAPI.reOptimize()
    ElMessage.success('工单已归档，已触发全局重排期')
    fetchWorkOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to archive work order:', error)
      ElMessage.error('归档失败')
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {

  fetchWorkOrders()
})

const exportWorkOrders = () => {
  if (workOrders.value.length === 0) {
    ElMessage.warning('没有可导出的数据')
    return
  }
  
  exportLoading.value = true
  try {
    const exportData = workOrders.value.map(wo => ({
      '工单号': wo.id,
      'PN': wo.pn_code,
      '项目': wo.project_code,
      '状态': getStatusText(wo.status),
      '温箱数': wo.chamber_count,

      '计划开始': wo.start_date || 'N/A',
      '计划结束': wo.end_date || 'N/A',
      '实际开始': wo.actual_start_date || 'N/A',
      '实际结束': wo.actual_end_date || 'N/A',
      '报告链接': wo.report_url || 'N/A',
      '创建时间': wo.created_at || 'N/A'
    }))
    
    const ws = XLSX.utils.json_to_sheet(exportData)
    
    // Auto-fit columns
    const wscols = Object.keys(exportData[0]).map(() => ({ wch: 15 }))
    ws['!cols'] = wscols
    
    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, 'WorkOrders')
    
    const dateStr = new Date().toISOString().split('T')[0]
    XLSX.writeFile(wb, `工单列表_${dateStr}.xlsx`)
    
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Failed to export:', error)
    ElMessage.error('导出失败')
  } finally {
    exportLoading.value = false
  }
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.header-buttons {
  display: flex;
  gap: 12px;
}
</style>

<style>
/* PN 列 hover 卡片 — 非 scoped，确保子选择器正确匹配 */
.pn-cell-wrapper {
  position: relative;
  display: inline-block;
}
.pn-code-link {
  color: #409eff;
  cursor: pointer;
  font-weight: 500;
  text-decoration: underline dotted;
  text-underline-offset: 3px;
  white-space: nowrap;
}
.pn-code-link:hover { color: #66b1ff; }

.pn-tooltip-card {
  display: none;
  position: absolute;
  left: calc(100% + 10px);
  top: 50%;
  transform: translateY(-50%);
  z-index: 9999;
  width: 300px;
  background: #1e2a3a;
  border: 1px solid rgba(96, 165, 250, 0.25);
  border-radius: 8px;
  padding: 12px 14px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.45);
  pointer-events: none;
}
.pn-cell-wrapper:hover .pn-tooltip-card { display: block; }

.pn-tooltip-title {
  font-weight: 600;
  font-size: 13px;
  color: #e0e6f0;
  margin-bottom: 8px;
  padding-bottom: 7px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.pn-tooltip-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}
.pn-tooltip-table tr td {
  padding: 3px 0;
  vertical-align: top;
  color: #c8d8ec;
}
.pn-tooltip-table .pt-label {
  color: #7eafd4;
  white-space: nowrap;
  padding-right: 10px;
  min-width: 60px;
}
.pn-tooltip-table .pt-die {
  color: #9ab8d4;
  font-size: 12px;
  word-break: break-all;
}
</style>
