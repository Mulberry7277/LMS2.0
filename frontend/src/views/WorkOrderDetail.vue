<template>
  <div class="work-order-detail">
    <div class="page-header">
      <el-button @click="goBack" class="back-btn" text>
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <div class="header-title">
        <el-icon class="header-icon"><Document /></el-icon>
        <span>工单详情</span>
      </div>
    </div>

    <div class="detail-container" v-loading="loading">
      <div class="action-bar" style="margin-bottom: 20px;">
        <el-button v-if="authStore.hasRole(['SA', 'LA'])" type="danger" @click="handleDelete" class="action-btn delete-btn">
          <el-icon><Delete /></el-icon>
          删除工单
        </el-button>
        <el-button v-if="workOrder.status === 'Planning' && authStore.hasRole('LT')" type="success" @click="handleClaim" class="action-btn claim-btn">
          <el-icon><Select /></el-icon>
          认领任务
        </el-button>
        <el-button v-if="workOrder.status === 'In_Progress' && authStore.hasRole('LT')" type="primary" @click="handleSubmitReport" class="action-btn submit-btn">
          <el-icon><Upload /></el-icon>
          提交报告
        </el-button>
        <el-button v-if="workOrder.status === 'Reviewing' && authStore.hasRole('PO')" type="warning" @click="handleReview" class="action-btn review-btn">
          <el-icon><DocumentChecked /></el-icon>
          审批报告
        </el-button>
        <el-button v-if="workOrder.status !== 'Closed' && workOrder.status !== 'Archived' && authStore.hasRole(['SA', 'LA'])" type="info" @click="handleArchive" class="action-btn archive-btn">
          <el-icon><Box /></el-icon>
          归档工单
        </el-button>
      </div>

      <div class="detail-card">
        <div class="card-header">
          <div class="header-title">
            <el-icon class="header-icon"><Document /></el-icon>
            <span>基本信息</span>
          </div>
          <el-tag :type="getStatusType(workOrder.status)" class="status-tag large">{{ getStatusText(workOrder.status) }}</el-tag>
        </div>
        
        <el-descriptions :column="2" border class="modern-descriptions">
          <el-descriptions-item label="工单号" :span="1">
            <span class="info-value">{{ workOrder.id }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间" :span="1">
            <span class="info-value">{{ workOrder.created_at || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="状态" :span="1">
            <el-tag :type="getStatusType(workOrder.status)" class="status-tag">{{ getStatusText(workOrder.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="PN" :span="1">
            <span class="info-value">{{ workOrder.pn?.pn_code || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="优先级" :span="1" v-if="workOrder.priority">
            <div style="display: inline-flex; align-items: center;">
              <el-tag v-if="workOrder.priority === 3" type="danger" effect="dark" size="small">加急</el-tag>
              <el-tag v-else-if="workOrder.priority === 2" type="warning" size="small">高优先</el-tag>
              <span v-else style="color: #909399; font-size: 13px;">普通</span>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="项目" :span="1">
            <span class="info-value">{{ workOrder.project?.project_code || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="计划开始" :span="1">
            <span class="info-value">{{ workOrder.start_date || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="计划结束" :span="1">
            <span class="info-value">{{ workOrder.end_date || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="实际开始" :span="1">
            <span :class="workOrder.actual_start_date ? 'info-value' : 'info-value-empty'">
              {{ workOrder.actual_start_date || '未开始' }}
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="实际结束" :span="1">
            <span :class="workOrder.actual_end_date ? 'info-value' : 'info-value-empty'">
              {{ workOrder.actual_end_date || '未完成' }}
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="报告链接" :span="1">
            <el-link v-if="workOrder.report_url" :href="workOrder.report_url" target="_blank" type="primary" class="report-link">
              <el-icon><Link /></el-icon>
              查看报告
            </el-link>
            <span v-else class="info-value">N/A</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <div class="detail-card">
        <div class="card-header">
          <div class="header-title">
            <el-icon class="header-icon"><Cpu /></el-icon>
            <span>内存 PN 详情</span>
          </div>
        </div>
        
        <el-descriptions :column="3" border class="modern-descriptions">
          <el-descriptions-item label="PN 代码" :span="1">
            <span class="info-value">{{ workOrder.pn?.pn_code || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="类型 (Memory Type)" :span="1">
            <span class="info-value">{{ workOrder.pn_memory_type || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="类别 (Category)" :span="1">
            <span class="info-value">{{ workOrder.pn_category || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="代数 (Generation)" :span="1">
            <span class="info-value">{{ workOrder.pn_generation || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="容量 (Capacity)" :span="1">
            <span class="info-value">{{ workOrder.pn_capacity || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="频率 (Frequency)" :span="1">
            <span class="info-value">{{ workOrder.pn_frequency || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="供应商 (Supplier)" :span="1">
            <span class="info-value">{{ workOrder.pn_supplier || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="Die / Wafer Tech / Package" :span="1">
            <span class="info-value">{{ workOrder.pn_die_wafer || 'N/A' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="FRU" :span="1">
            <span class="info-value">{{ workOrder.pn_fru || 'N/A' }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <div class="detail-card">
        <div class="card-header">
          <div class="header-title">
            <el-icon class="header-icon"><User /></el-icon>
            <span>人员信息</span>
          </div>
        </div>
        
        <el-descriptions :column="2" border class="modern-descriptions">
          <el-descriptions-item label="创建人" :span="1">
            <div class="user-info">
              <el-avatar :size="32" class="user-avatar">{{ workOrder.creator?.username?.charAt(0).toUpperCase() || 'U' }}</el-avatar>
              <div class="user-details">
                <div class="user-name">{{ workOrder.creator?.username || 'N/A' }}</div>
                <div class="user-role">{{ getRoleText(workOrder.creator?.role) }}</div>
              </div>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="认领人" :span="1">
            <div v-if="workOrder.assignee" class="user-info">
              <el-avatar :size="32" class="user-avatar">{{ workOrder.assignee?.username?.charAt(0).toUpperCase() || 'U' }}</el-avatar>
              <div class="user-details">
                <div class="user-name">{{ workOrder.assignee?.username || 'N/A' }}</div>
                <div class="user-role">{{ getRoleText(workOrder.assignee?.role) }}</div>
              </div>
            </div>
            <span v-else class="info-value">未认领</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <div v-if="workOrder.rejection_reason" class="detail-card warning-card">
        <div class="card-header">
          <div class="header-title">
            <el-icon class="header-icon warning"><Warning /></el-icon>
            <span>拒绝原因</span>
          </div>
        </div>
        <div class="rejection-reason">
          {{ workOrder.rejection_reason }}
        </div>
      </div>

      <div v-if="workOrder.status === 'In_Progress' && authStore.hasRole(['LT', 'SA', 'LA'])" class="detail-card automation-card">
        <div class="card-header">
          <div class="header-title">
            <el-icon class="header-icon"><Monitor /></el-icon>
            <span>自动化测试控制台</span>
          </div>
        </div>
        <div class="automation-console">
          <el-form label-width="120px" class="automation-form">
            <el-form-item label="选择SUT">
              <el-select v-model="selectedSUT" placeholder="请选择被测机" style="width: 300px">
                <el-option v-for="sut in availableSUTs" :key="sut.id" :label="`${sut.name} (${sut.ip_address})`" :value="sut.id" :disabled="sut.status !== 'Idle'" />
              </el-select>
            </el-form-item>
            <el-form-item label="选择测试项">
              <el-select v-model="selectedTestItem" placeholder="请选择测试项目" style="width: 300px">
                <el-option v-for="item in availableTestItems" :key="item.id" :label="item.name" :value="item.id" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="startAutomatedTest" :disabled="!selectedSUT || !selectedTestItem || isTesting" :loading="isTesting">
                <el-icon><VideoPlay /></el-icon> 开始执行测试
              </el-button>
            </el-form-item>
          </el-form>

          <div class="console-output" v-if="currentExecutionId || executionLogs.length > 0">
            <div class="console-header-bar">
              <span>执行日志 (Execution ID: {{ currentExecutionId }})</span>
              <el-tag :type="executionStatus === 'running' ? 'warning' : (executionStatus === 'completed' ? 'success' : 'danger')">{{ executionStatus }}</el-tag>
            </div>
            <div class="console-body" ref="consoleBody">
              <div v-for="(log, index) in executionLogs" :key="index" class="log-line">
                <span class="log-time">[{{ log.timestamp }}]</span>
                <span :class="'log-level log-level-' + log.level.toLowerCase()">[{{ log.level }}]</span>
                <span class="log-msg">{{ log.message }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="detail-card">
        <div class="card-header">
          <div class="header-title">
            <el-icon class="header-icon"><ChatLineRound /></el-icon>
            <span>留言板</span>
          </div>
        </div>
        <div class="remark-board">
          <div v-if="workOrder.remarks && workOrder.remarks.length > 0" class="remark-list">
            <div v-for="remark in workOrder.remarks" :key="remark.id" class="remark-item">
              <div class="remark-header">
                <div class="remark-user">
                  <el-avatar :size="24" class="remark-avatar">{{ remark.creator?.username?.charAt(0).toUpperCase() || 'U' }}</el-avatar>
                  <span class="remark-username">{{ remark.creator?.username || 'Unknown' }}</span>
                  <span class="remark-time">{{ remark.created_at }}</span>
                </div>
                <el-button 
                  v-if="authStore.hasRole(['SA', 'LA'])" 
                  type="danger" 
                  link 
                  size="small" 
                  @click="handleDeleteRemark(remark.id)"
                >
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
              <div class="remark-content-text">{{ remark.content }}</div>
            </div>
          </div>
          <div v-else class="remark-empty"></div>
          
          <div class="remark-input-area">
            <el-input
              v-model="newRemarkContent"
              type="textarea"
              :rows="3"
              placeholder="写下你的留言..."
              resize="none"
              class="remark-textarea"
            />
            <div class="remark-action">
              <el-button type="primary" @click="submitRemark" :loading="submittingRemark" :disabled="!newRemarkContent.trim()">
                发表留言
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <el-dialog v-model="claimDialogVisible" title="认领任务" width="500px" class="modern-dialog">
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
        <el-button @click="claimDialogVisible = false" class="cancel-btn">取消</el-button>
        <el-button type="primary" @click="confirmClaim" class="confirm-btn">确认认领</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="reportDialogVisible" title="提交报告" width="500px" class="modern-dialog">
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
        <el-button @click="reportDialogVisible = false" class="cancel-btn">取消</el-button>
        <el-button type="primary" @click="confirmSubmitReport" class="confirm-btn">提交报告</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="reviewDialogVisible" title="审批报告" width="500px" class="modern-dialog">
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
        <el-button @click="reviewDialogVisible = false" class="cancel-btn">取消</el-button>
        <el-button type="primary" @click="confirmReview" class="confirm-btn">确认审批</el-button>
      </template>
    </el-dialog>



    
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { workOrderAPI, sutAPI, testItemAPI, automatedTestAPI } from '@/api/modules'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const workOrder = ref({
  id: '',
  pn_id: 0,
  project_id: 0,
  chamber_count: 0,
  status: '',
  target_date: '',
  estimated_date: '',
  report_url: '',
  created_by: 0,
  assignee_id: null,
  rejection_reason: '',
  pn: null,
  project: null,
  creator: null,
  assignee: null
})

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

const newRemarkContent = ref('')
const submittingRemark = ref(false)

const availableSUTs = ref([])
const availableTestItems = ref([])
const selectedSUT = ref(null)
const selectedTestItem = ref(null)
const currentExecutionId = ref(null)
const executionLogs = ref([])
const executionStatus = ref('')
const isTesting = ref(false)
const consoleBody = ref(null)
let logPollingTimer = null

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

const getRoleText = (role) => {
  const texts = {
    SA: '系统管理员',
    LA: '实验室管理员',
    LT: '实验室测试员',
    PO: '项目经理'
  }
  return texts[role] || role
}

const goBack = () => {
  router.back()
}

const fetchWorkOrder = async () => {
  loading.value = true
  try {
    const response = await workOrderAPI.get(route.params.id)
    workOrder.value = response.data
    await fetchAutomationData()
  } catch (error) {
    console.error('Failed to fetch work order:', error)
    ElMessage.error('获取工单详情失败')
  } finally {
    loading.value = false
  }
}

const fetchAutomationData = async () => {
  if (authStore.hasRole(['LT', 'SA', 'LA']) && workOrder.value.status === 'In_Progress') {
    try {
      const [sutsRes, itemsRes, execRes] = await Promise.all([
        sutAPI.list(),
        testItemAPI.list(),
        automatedTestAPI.getExecutions(workOrder.value.id)
      ])
      availableSUTs.value = sutsRes.data
      availableTestItems.value = itemsRes.data
      
      const runningExec = execRes.data.find(e => e.status === 'running')
      if (runningExec) {
        currentExecutionId.value = runningExec.id
        executionStatus.value = runningExec.status
        isTesting.value = true
        startLogPolling()
      } else if (execRes.data.length > 0) {
        // Show last execution logs if no running
        const lastExec = execRes.data[execRes.data.length - 1]
        currentExecutionId.value = lastExec.id
        executionStatus.value = lastExec.status
        const logRes = await automatedTestAPI.getLogs(lastExec.id)
        executionLogs.value = logRes.data.logs
      }
    } catch (error) {
      console.error('Failed to fetch automation data:', error)
    }
  }
}

const startAutomatedTest = async () => {
  try {
    const res = await automatedTestAPI.execute({
      sut_id: selectedSUT.value,
      test_item_id: selectedTestItem.value,
      work_order_id: workOrder.value.id
    })
    ElMessage.success('测试已下发执行')
    currentExecutionId.value = res.data.execution_id
    executionStatus.value = 'running'
    executionLogs.value = []
    isTesting.value = true
    
    // update sut status in list
    const sut = availableSUTs.value.find(s => s.id === selectedSUT.value)
    if (sut) sut.status = 'Testing'

    startLogPolling()
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '执行失败')
  }
}

const startLogPolling = () => {
  if (logPollingTimer) clearInterval(logPollingTimer)
  logPollingTimer = setInterval(async () => {
    if (!currentExecutionId.value) return
    try {
      const res = await automatedTestAPI.getLogs(currentExecutionId.value)
      executionLogs.value = res.data.logs
      executionStatus.value = res.data.status
      if (consoleBody.value) {
        setTimeout(() => {
          if (consoleBody.value) {
            consoleBody.value.scrollTop = consoleBody.value.scrollHeight
          }
        }, 100)
      }
      if (res.data.status !== 'running') {
        clearInterval(logPollingTimer)
        isTesting.value = false
        const sutsRes = await sutAPI.list()
        availableSUTs.value = sutsRes.data
      }
    } catch (e) {
      console.error(e)
    }
  }, 2000)
}

const handleClaim = () => {
  claimForm.value = {
    wo_id: workOrder.value.id,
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
    fetchWorkOrder()
  } catch (error) {
    console.error('Failed to claim work order:', error)
  }
}

const handleSubmitReport = () => {
  reportForm.value = {
    wo_id: workOrder.value.id,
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
        fetchWorkOrder()
      } catch (error) {
        console.error('Failed to submit report:', error)
      }
    }
  })
}

const handleReview = () => {
  reviewForm.value = {
    wo_id: workOrder.value.id,
    report_url: workOrder.value.report_url,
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
    fetchWorkOrder()
  } catch (error) {
    console.error('Failed to review work order:', error)
  }
}

const submitRemark = async () => {
  if (!newRemarkContent.value.trim()) return
  
  submittingRemark.value = true
  try {
    await workOrderAPI.addRemark(workOrder.value.id, {
      content: newRemarkContent.value.trim()
    })
    ElMessage.success('留言发表成功')
    newRemarkContent.value = ''
    fetchWorkOrder()
  } catch (error) {
    console.error('Failed to submit remark:', error)
  } finally {
    submittingRemark.value = false
  }
}

const handleDeleteRemark = async (remarkId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条留言吗？此操作不可恢复。', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await workOrderAPI.deleteRemark(workOrder.value.id, remarkId)
    ElMessage.success('留言已删除')
    fetchWorkOrder()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete remark:', error)
    }
  }
}

const handleArchive = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要归档工单 ${workOrder.value.id} 吗？归档后该工单将不再占用实验室资源（机台、样品、温箱），系统将自动触发全局重排期。`,
      '确认归档',
      { confirmButtonText: '确定归档', cancelButtonText: '取消', type: 'warning' }
    )
    loading.value = true
    await workOrderAPI.archive(workOrder.value.id)
    await workOrderAPI.reOptimize()
    ElMessage.success('工单已归档，已触发全局重排期')
    fetchWorkOrder()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to archive work order:', error)
      ElMessage.error('归档失败')
    }
  } finally {
    loading.value = false
  }
}

const handleDelete = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要删除工单"${workOrder.value.id}"吗？此操作不可恢复。系统将带你进入排期预览页面，确认受影响工单后再执行删除。`,
      '确认删除',
      {
        confirmButtonText: '确定并进入预览',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    router.push(`/delete-reschedule?wo_id=${workOrder.value.id}`)

  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to initiate delete:', error)
    }
  }
}

onMounted(() => {
  const mainContainer = document.querySelector('.modern-main')
  if (mainContainer) {
    mainContainer.scrollTo(0, 0)
  } else {
    window.scrollTo(0, 0)
  }
  fetchWorkOrder()
})
</script>

<style scoped>
.work-order-detail {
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
  gap: 24px;
}

.detail-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.warning-card {
  border-left: 4px solid #f56c6c;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #ebeef5;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.header-icon {
  font-size: 18px;
  color: #409eff;
}

.header-icon.warning {
  color: #f56c6c;
}

.status-tag {
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 10px;
}

.status-tag.large {
  font-size: 14px;
  padding: 6px 16px;
}

.modern-descriptions {
  padding: 20px 24px;
}

.modern-descriptions :deep(.el-descriptions__label) {
  font-weight: 500;
  color: #606266;
  font-size: 14px;
  background: #f5f7fa;
}

.modern-descriptions :deep(.el-descriptions__content) {
  color: #303133;
  font-size: 14px;
}

.info-value {
  font-weight: 500;
  color: #303133;
}

.info-value-empty {
  font-weight: 400;
  color: #c0c4cc;
  font-style: italic;
}

.report-link {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  background: #409eff;
  color: #fff;
  font-weight: 500;
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.user-name {
  font-weight: 500;
  color: #303133;
  font-size: 14px;
}

.user-role {
  font-size: 12px;
  color: #606266;
}

.rejection-reason {
  padding: 20px;
  color: #f56c6c;
  font-size: 14px;
  line-height: 1.6;
  background: #fef0f0;
  border-radius: 8px;
  margin: 20px 24px;
}

.remark-board {
  display: flex;
  flex-direction: column;
}

.remark-list {
  display: flex;
  flex-direction: column;
  padding: 0;
}

.remark-item {
  padding: 16px 24px;
  border-bottom: 1px solid #ebeef5;
}

.remark-item:last-child {
  border-bottom: none;
}

.remark-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.remark-user {
  display: flex;
  align-items: center;
  gap: 8px;
}

.remark-avatar {
  background: #409eff;
  color: #fff;
  font-weight: 500;
  font-size: 12px;
}

.remark-username {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.remark-time {
  font-size: 12px;
  color: #909399;
}

.remark-content-text {
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  padding-left: 32px;
}

.remark-empty {
  color: #909399;
  font-style: italic;
  font-size: 14px;
  text-align: center;
  padding: 30px 20px;
}

.remark-input-area {
  padding: 20px 24px;
  background: #fcfcfd;
  border-top: 1px solid #ebeef5;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.remark-textarea :deep(.el-textarea__inner) {
  border-radius: 8px;
  padding: 12px;
  font-family: inherit;
}

.remark-action {
  display: flex;
  justify-content: flex-end;
}


.action-bar {
  display: flex;
  gap: 16px;
  padding: 20px 24px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.action-btn {
  padding: 8px 24px;
  font-weight: 500;
  font-size: 14px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.action-btn:hover {
  opacity: 0.9;
}

.delete-btn {
  background: #f56c6c;
  border: none;
  color: #fff;
}

.claim-btn {
  background: #67c23a;
  border: none;
  color: #fff;
}

.submit-btn {
  background: #409eff;
  border: none;
  color: #fff;
}

.review-btn {
  background: #e6a23c;
  border: none;
  color: #fff;
}

.archive-btn {
  background: #909399;
  border: none;
  color: #fff;
}


.modern-dialog {
  border-radius: 12px;
  overflow: hidden;
}

.modern-dialog :deep(.el-dialog__header) {
  background: #f5f7fa;
  color: #303133;
  padding: 16px 20px;
  margin: 0;
  border-bottom: 1px solid #ebeef5;
}

.modern-dialog :deep(.el-dialog__title) {
  color: #303133;
  font-weight: 600;
  font-size: 16px;
}

.modern-dialog :deep(.el-dialog__body) {
  padding: 24px 20px;
}

.modern-dialog :deep(.el-dialog__footer) {
  padding: 16px 20px;
  border-top: 1px solid #ebeef5;
}

.cancel-btn {
  padding: 8px 16px;
  font-weight: 500;
}

.confirm-btn {
  background: #409eff;
  border: none;
  padding: 8px 16px;
  font-weight: 500;
}

.confirm-btn:hover {
  background: #66b1ff;
}

/* Automation Console Styles */
.automation-console {
  padding: 24px;
}

.automation-form {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.console-output {
  background: #1e1e1e;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.console-header-bar {
  background: #2d2d2d;
  color: #fff;
  padding: 10px 16px;
  font-size: 13px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #3d3d3d;
}

.console-body {
  height: 300px;
  overflow-y: auto;
  padding: 16px;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 13px;
  line-height: 1.5;
  color: #d4d4d4;
}

.log-line {
  margin-bottom: 4px;
  word-break: break-all;
}

.log-time {
  color: #858585;
  margin-right: 8px;
}

.log-level {
  font-weight: bold;
  margin-right: 8px;
  width: 50px;
  display: inline-block;
}

.log-level-info {
  color: #3794ff;
}

.log-level-error {
  color: #f14c4c;
}

.log-level-warning {
  color: #cca700;
}

.log-msg {
  color: #d4d4d4;
}
</style>
