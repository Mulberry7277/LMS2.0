<template>
  <div class="dashboard-tech">
    <el-row :gutter="16" justify="center">
      <el-col :span="5">
        <div class="stat-card glass-panel clickable" @click="filterByStatus('all')" :class="{ 'active': activeFilter === 'all' }">
          <div class="stat-card-inner">
            <div class="stat-icon all glow-box">
              <el-icon :size="28"><List /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.all }}</div>
              <div class="stat-label">全部工单</div>
            </div>
          </div>
        </div>
      </el-col>
      
      <el-col :span="5">
        <div class="stat-card glass-panel clickable" @click="filterByStatus('Planning')" :class="{ 'active': activeFilter === 'Planning' }">
          <div class="stat-card-inner">
            <div class="stat-icon pending glow-box">
              <el-icon :size="28"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.pending }}</div>
              <div class="stat-label">待认领</div>
            </div>
          </div>
        </div>
      </el-col>
      
      <el-col :span="5">
        <div class="stat-card glass-panel clickable" @click="filterByStatus('In_Progress')" :class="{ 'active': activeFilter === 'In_Progress' }">
          <div class="stat-card-inner">
            <div class="stat-icon in-progress glow-box">
              <el-icon :size="28"><Loading /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.inProgress }}</div>
              <div class="stat-label">进行中</div>
            </div>
          </div>
        </div>
      </el-col>
      
      <el-col :span="5">
        <div class="stat-card glass-panel clickable" @click="filterByStatus('Closed')" :class="{ 'active': activeFilter === 'Closed' }">
          <div class="stat-card-inner">
            <div class="stat-icon completed glow-box">
              <el-icon :size="28"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.completed }}</div>
              <div class="stat-label">已完成</div>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :span="4">
        <div class="stat-card glass-panel clickable" @click="filterByStatus('Archived')" :class="{ 'active': activeFilter === 'Archived' }">
          <div class="stat-card-inner">
            <div class="stat-icon archived glow-box">
              <el-icon :size="28"><Box /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.archived }}</div>
              <div class="stat-label">已归档</div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <el-row :gutter="16" style="margin-top: 24px">
      <el-col :span="24">
        <div class="tech-card glass-panel">
          <div class="card-header">
            <div class="header-title">
              <el-icon class="header-icon"><Document /></el-icon>
              <span>{{ getTableTitle() }}</span>
            </div>
            <div class="header-buttons">
              <el-button type="danger" @click="handleBatchDelete" v-if="authStore.hasRole(['SA', 'LA']) && selectedWorkOrders.length > 0" class="batch-delete-btn">
                <el-icon><Delete /></el-icon>
                批量删除 ({{ selectedWorkOrders.length }})
              </el-button>
              <el-button type="success" @click="exportWorkOrders" :loading="exportLoading" class="export-btn">
                <el-icon><Download /></el-icon>
                导出 Excel
              </el-button>
              <el-button type="primary" @click="$router.push('/work-orders/create')" v-if="authStore.hasRole(['SA', 'LA'])" class="create-btn">
                <el-icon><Plus /></el-icon>
                创建工单
              </el-button>
            </div>
          </div>
          <div class="table-container">
            <el-table :data="paginatedWorkOrders" v-loading="loading" stripe border class="modern-table" @selection-change="handleSelectionChange">
              <el-table-column type="selection" width="42" align="center" />

              <!-- 工单号 -->
              <el-table-column prop="id" min-width="130" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>工单号</span>
                    <el-input v-model="colFilters.id" placeholder="搜索…" size="small" clearable @click.stop style="margin-top:4px" />
                  </div>
                </template>
                <template #default="{ row }">
                  <el-button type="primary" link @click="viewWorkOrder(row.id)" class="wo-link">{{ row.id }}</el-button>
                </template>
              </el-table-column>

              <!-- PN -->
              <el-table-column prop="pn_code" min-width="160" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>PN</span>
                    <el-input v-model="colFilters.pn_code" placeholder="搜索…" size="small" clearable @click.stop style="margin-top:4px" />
                  </div>
                </template>
                <template #default="{ row }">
                  <span
                    class="pn-code-hover"
                    @mouseenter="(e) => showPnCard(e, row)"
                    @mouseleave="hidePnCard"
                  >{{ row.pn_code }}</span>
                </template>
              </el-table-column>

              <!-- 项目 -->
              <el-table-column prop="project_code" min-width="140" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>项目</span>
                    <el-input v-model="colFilters.project_code" placeholder="搜索…" size="small" clearable @click.stop style="margin-top:4px" />
                  </div>
                </template>
              </el-table-column>

              <!-- 优先级 -->
              <el-table-column prop="priority" width="90" align="center" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>优先级</span>
                  </div>
                </template>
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

              <!-- 状态 -->
              <el-table-column prop="status" width="120" align="center" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>状态</span>
                    <el-select v-model="colFilters.status" placeholder="全部" size="small" clearable @click.stop style="margin-top:4px;width:100%">
                      <el-option label="待认领"    value="Planning" />
                      <el-option label="进行中"    value="In_Progress" />
                      <el-option label="审批中"    value="Reviewing" />
                      <el-option label="已完成"    value="Closed" />
                    </el-select>
                  </div>
                </template>
                <template #default="{ row }">
                  <el-tag :type="getStatusType(row.status)" class="status-tag">{{ getStatusText(row.status) }}</el-tag>
                </template>
              </el-table-column>

              <!-- 计划开始 -->
              <el-table-column prop="start_date" min-width="240" align="center" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>计划开始</span>
                    <el-date-picker
                      v-model="colFilters.start_date_range"
                      type="daterange" size="small"
                      range-separator="~"
                      start-placeholder="开始" end-placeholder="结束"
                      value-format="YYYY-MM-DD"
                      @click.stop
                      style="margin-top:4px;width:100%"
                    />
                  </div>
                </template>
              </el-table-column>

              <!-- 计划结束 -->
              <el-table-column prop="end_date" min-width="240" align="center" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>计划结束</span>
                    <el-date-picker
                      v-model="colFilters.end_date_range"
                      type="daterange" size="small"
                      range-separator="~"
                      start-placeholder="开始" end-placeholder="结束"
                      value-format="YYYY-MM-DD"
                      @click.stop
                      style="margin-top:4px;width:100%"
                    />
                  </div>
                </template>
              </el-table-column>

              <el-table-column prop="actual_start_date" width="110" align="center" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>实际开始</span>
                  </div>
                </template>
                <template #default="{ row }">
                  <span :style="row.actual_start_date ? '' : 'color:#909399;font-style:italic'">
                    {{ row.actual_start_date || '—' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="actual_end_date" width="110" align="center" resizable>
                <template #header>
                  <div class="col-filter-header">
                    <span>实际结束</span>
                  </div>
                </template>
                <template #default="{ row }">
                  <span :style="row.actual_end_date ? '' : 'color:#909399;font-style:italic'">
                    {{ row.actual_end_date || '—' }}
                  </span>
                </template>
              </el-table-column>



            </el-table>
            <div class="pagination-container">
              <el-pagination
                v-model:current-page="currentPage"
                v-model:page-size="pageSize"
                :page-sizes="[10, 20, 50, 100]"
                :total="filteredWorkOrders.length"
                layout="total, sizes, prev, pager, next, jumper"
                :background="true"
                :small="true"
              />
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
    

    
    <el-row :gutter="16" style="margin-top: 24px">
      <el-col :span="24">
        <div class="tech-card glass-panel">
          <div class="card-header Gantt-header" style="cursor:pointer" @click="ganttCollapsed = !ganttCollapsed">
            <div class="header-title">
              <el-icon class="header-icon"><Calendar /></el-icon>
              <span>项目进展</span>
            </div>
            <div class="header-buttons" @click.stop>
              <el-radio-group v-model="ganttViewType" size="small" @change="() => { if (!ganttCollapsed) renderGanttChart() }">
                <el-radio-button label="WO">按工单</el-radio-button>
                <el-radio-button label="PN">按内存PN</el-radio-button>
                <el-radio-button label="Project">按项目</el-radio-button>
                <el-radio-button label="Chamber">按温箱</el-radio-button>
              </el-radio-group>
              <el-button
                circle size="small"
                style="margin-left:12px; background:transparent; border:none;"
                @click.stop="ganttCollapsed = !ganttCollapsed"
              >
                <el-icon :style="{ transition: 'transform .3s', transform: ganttCollapsed ? 'rotate(-90deg)' : 'rotate(0deg)' }">
                  <ArrowDown />
                </el-icon>
              </el-button>
            </div>
          </div>
          <div class="gantt-collapse-body" :class="{ collapsed: ganttCollapsed }">
            <div v-if="allWorkOrders && allWorkOrders.length > 0" class="gantt-container" style="padding: 24px; overflow-x: auto;">
              <div ref="ganttChartRef" style="width: 100%; min-width: 1200px; height: 960px;"></div>
            </div>
            <div v-else style="padding: 40px 0; display: flex; justify-content: center; align-items: center; background: rgba(255, 255, 255, 0.02); border-radius: 8px; margin: 24px;">
              <el-empty description="暂无项目进展数据" :image-size="120" />
            </div>
          </div>
        </div>
      </el-col>

    </el-row>
    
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

  <!-- PN 详情浮层：Teleport 到 body，绕过 overflow:hidden -->
  <Teleport to="body">
    <div v-if="pnHover.visible" class="pn-float-card"
         :style="{ top: pnHover.y + 'px', left: pnHover.x + 'px' }">
      <div class="pn-fc-code">{{ pnHover.row.pn_code }}</div>
      <div class="pn-fc-specs">
        <span v-if="pnHover.row.pn_memory_type" class="pn-tag">{{ pnHover.row.pn_memory_type }}</span>
        <span v-if="pnHover.row.pn_capacity" class="pn-tag">{{ pnHover.row.pn_capacity }}</span>
        <span v-if="pnHover.row.pn_generation" class="pn-tag">{{ pnHover.row.pn_generation }}</span>
        <span v-if="pnHover.row.pn_frequency" class="pn-tag">{{ pnHover.row.pn_frequency }} MT/s</span>
      </div>
      <div v-if="pnHover.row.pn_supplier" class="pn-fc-line">{{ pnHover.row.pn_supplier }}</div>
      <div v-if="pnHover.row.pn_die_wafer" class="pn-fc-die">{{ pnHover.row.pn_die_wafer }}</div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { workOrderAPI, chamberAPI, productPNAPI, projectAPI, chamberAllocationAPI } from '@/api/modules'
import * as XLSX from 'xlsx'
import * as echarts from 'echarts'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const exportLoading = ref(false)
const activeFilter = ref('all')
const allWorkOrders = ref([])
const allChamberAllocations = ref([])
const allChambers = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const selectedWorkOrders = ref([])

// 列头筛选条件
const colFilters = ref({
  id: '',
  pn_code: '',
  project_code: '',
  status: '',
  start_date_range: [],   // [from, to] YYYY-MM-DD
  end_date_range: [],
})

// 合并顶部卡片筛选 + 列头筛选
const filteredWorkOrders = computed(() => {
  let list = allWorkOrders.value

  // 顶部卡片快速筛选
  if (activeFilter.value !== 'all') {
    list = list.filter(wo => wo.status === activeFilter.value)
  }

  const f = colFilters.value
  if (f.id) {
    const q = f.id.toLowerCase()
    list = list.filter(wo => wo.id.toLowerCase().includes(q))
  }
  if (f.pn_code) {
    const q = f.pn_code.toLowerCase()
    list = list.filter(wo => (wo.pn_code || '').toLowerCase().includes(q))
  }
  if (f.project_code) {
    const q = f.project_code.toLowerCase()
    list = list.filter(wo => (wo.project_code || '').toLowerCase().includes(q))
  }
  if (f.status) {
    list = list.filter(wo => wo.status === f.status)
  }
  if (f.start_date_range && f.start_date_range.length === 2) {
    const [from, to] = f.start_date_range
    list = list.filter(wo => wo.start_date && wo.start_date >= from && wo.start_date <= to)
  }
  if (f.end_date_range && f.end_date_range.length === 2) {
    const [from, to] = f.end_date_range
    list = list.filter(wo => wo.end_date && wo.end_date >= from && wo.end_date <= to)
  }

  return list
})

const hasColFilters = computed(() =>
  colFilters.value.id || colFilters.value.pn_code || colFilters.value.project_code ||
  colFilters.value.status || (colFilters.value.start_date_range || []).length ||
  (colFilters.value.end_date_range || []).length
)

const resetColFilters = () => {
  colFilters.value = { id: '', pn_code: '', project_code: '', status: '', start_date_range: [], end_date_range: [] }
  currentPage.value = 1
}

// 任意筛选条件变化时回到第一页
watch(colFilters, () => { currentPage.value = 1 }, { deep: true })

const ganttViewType = ref('WO')
const ganttCollapsed = ref(true)

// PN 详情浮层
const pnHover = ref({ visible: false, x: 0, y: 0, row: {} })
const showPnCard = (e, row) => {
  const rect = e.target.getBoundingClientRect()
  pnHover.value = { visible: true, x: rect.right + 12, y: rect.top - 10, row }
}
const hidePnCard = () => { pnHover.value.visible = false }

const ganttChartRef = ref(null)
let echartsInstance = null

const paginatedWorkOrders = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredWorkOrders.value.slice(start, end)
})

const stats = ref({
  all: 0,
  pending: 0,
  inProgress: 0,
  completed: 0,
  archived: 0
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

const getProgressColor = (percentage) => {
  if (percentage < 50) return '#67c23a'
  if (percentage < 80) return '#e6a23c'
  return '#f56c6c'
}

const getTableTitle = () => {
  const titles = {
    all: '全部工单',
    Planning: '待认领工单',
    In_Progress: '进行中工单',
    Closed: '已完成工单',
    Archived: '已归档工单'
  }
  return titles[activeFilter.value] || '工单列表'
}

const filterByStatus = (status) => {
  activeFilter.value = status
  currentPage.value = 1
  selectedWorkOrders.value = []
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
    // 1. 保存新的优先级
    await workOrderAPI.update(row.id, { priority: newPriority })
    // 2. 调用重排期
    const res = await workOrderAPI.reOptimize()
    ElMessage.success(res.data.message || '重排期成功')
    fetchStats()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to change priority:', error)
      ElMessage.error('修改优先级失败')
    }
  } finally {
    loading.value = false
  }
}

const handleSelectionChange = (selection) => {
  selectedWorkOrders.value = selection
}

const handleBatchDelete = async () => {
  if (selectedWorkOrders.value.length === 0) {
    ElMessage.warning('请至少选择一个工单')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${selectedWorkOrders.value.length} 个工单吗？此操作不可恢复。系统将带你进入排期预览页面，确认受影响工单后再执行删除。`,
      '确认批量删除',
      {
        confirmButtonText: '确定并进入预览',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const ids = selectedWorkOrders.value.map(wo => wo.id).join(',')
    router.push(`/delete-reschedule?wo_ids=${ids}`)
    
    selectedWorkOrders.value = []
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete work orders:', error)
    }
  }
}

const viewWorkOrder = (woId) => {
  router.push(`/work-orders/${woId}`)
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
    fetchStats()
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
    fetchStats()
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
        fetchStats()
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
    fetchStats()
  } catch (error) {
    console.error('Failed to review work order:', error)
  }
}

const fetchStats = async () => {
  loading.value = true
  try {
    const [woResponse, chamberResponse, allocResponse] = await Promise.all([
      workOrderAPI.list({ limit: 100 }),
      chamberAPI.list(),
      chamberAllocationAPI.list()
    ])
    
    const workOrders = woResponse.data
    // 排序：按计划开始时间重新排序（升序：早的在上面）
    workOrders.sort((a, b) => {
      if (!a.start_date) return 1
      if (!b.start_date) return -1
      return a.start_date.localeCompare(b.start_date)
    })
    
    const chambers = chamberResponse.data
    allChambers.value = chambers || []
    allChamberAllocations.value = allocResponse.data || []
    
    allWorkOrders.value = workOrders.map(wo => ({
      ...wo,
      pn_code: wo.pn_code || 'N/A',
      project_code: wo.project_code || 'N/A'
    }))
    
    stats.value.all = workOrders.length
    stats.value.pending = workOrders.filter(wo => wo.status === 'Planning').length
    stats.value.inProgress = workOrders.filter(wo => wo.status === 'In_Progress').length
    stats.value.completed = workOrders.filter(wo => wo.status === 'Closed').length
    stats.value.archived = workOrders.filter(wo => wo.status === 'Archived').length
    
    nextTick(() => {
      renderGanttChart()
    })
  } catch (error) {
    console.error('Failed to fetch dashboard data:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (echartsInstance) {
    echartsInstance.dispose()
    echartsInstance = null
  }
})

const handleResize = () => {
  if (echartsInstance) {
    echartsInstance.resize()
  }
}

const renderGanttChart = () => {
  if (!ganttChartRef.value) return
  if (!echartsInstance) {
    echartsInstance = echarts.init(ganttChartRef.value)
  }
  
  let rawCategories = []
  const data = []
  
  const statusColorMap = {
    'Planning': '#e6a23c',
    'In_Progress': '#409eff',
    'Reviewing': '#e6a23c',
    'Closed': '#67c23a'
  }
  
  // ── Helper: greedy lane assignment (interval scheduling minimisation) ──────
  // Given a list of {startTime, endTime, ...item} sorted by startTime,
  // assigns each item a laneIndex so that no two items in the same lane overlap.
  // Returns the totalLanes needed for the group.
  const assignLanes = (items) => {
    items.sort((a, b) => a.startTime - b.startTime)
    const laneEnds = []   // laneEnds[i] = endTime of the last item in lane i
    items.forEach(item => {
      let assigned = -1
      for (let i = 0; i < laneEnds.length; i++) {
        if (item.startTime >= laneEnds[i]) { assigned = i; laneEnds[i] = item.endTime; break }
      }
      if (assigned === -1) { assigned = laneEnds.length; laneEnds.push(item.endTime) }
      item.laneIndex = assigned
    })
    const totalLanes = laneEnds.length || 1
    items.forEach(item => { item.totalLanes = totalLanes })
    return totalLanes
  }

  if (ganttViewType.value === 'Chamber') {
    const groupMinTimes = {}
    const groupItems = {}   // chamberName -> [{startTime, endTime, ...item}]

    // ① 初始化所有温箱组（含空温箱）
    const chamberLookup = {}
    allChambers.value.forEach(c => {
      const name = c.name || `Chamber ${c.id}`
      chamberLookup[c.id] = name
      if (!groupItems[name]) groupItems[name] = []
      if (!(name in groupMinTimes)) groupMinTimes[name] = Infinity
    })

    // ② 收集 ChamberAllocation 数据
    const woLookup = {}
    allWorkOrders.value.forEach(wo => { woLookup[wo.id] = wo })

    const allocatedWoIds = new Set()
    allChamberAllocations.value.forEach(alloc => {
      if (alloc.status === 'cancelled') return
      const cName = chamberLookup[alloc.chamber_id] || alloc.chamber_name || `Chamber ${alloc.chamber_id}`
      const wo = woLookup[alloc.wo_id]

      // 温箱视图：bar 长度 = 在温箱内的时间（进出箱日期），不是完整测试周期
      let startStr = alloc.start_date
      let endStr   = alloc.end_date || startStr
      if (!startStr) return


      if (startStr.length === 10) startStr += 'T00:00:00'
      if (endStr.length === 10)   endStr   += 'T23:59:59'
      const startTime = new Date(startStr).getTime()
      let endTime = new Date(endStr).getTime()
      if (startTime >= endTime) endTime = startTime + 60 * 1000

      if (!groupMinTimes[cName] || startTime < groupMinTimes[cName]) groupMinTimes[cName] = startTime
      if (!groupItems[cName]) groupItems[cName] = []

      const woStatus = wo ? wo.status : null
      allocatedWoIds.add(alloc.wo_id)
      groupItems[cName].push({
        name: alloc.wo_id, groupName: cName, startTime, endTime,
        itemStyle: { color: statusColorMap[woStatus] || '#409eff' },
        statusText: getStatusText(woStatus || 'Planning'),
        extraInfo: {
          pn_code: alloc.pn_code || (wo && wo.pn_code) || '—',
          project_code: alloc.project_code || (wo && wo.project_code) || '—',
          machine_count: alloc.machine_count || (wo && wo.machine_count) || 1,
          planned_start: wo && wo.start_date, planned_end: wo && wo.end_date,
          actual_start: wo && wo.actual_start_date, actual_end: wo && wo.actual_end_date,
        }
      })
    })

    // ③ 待分配温箱
    const unallocatedGroup = '待分配温箱'
    allWorkOrders.value.forEach(wo => {
      if (!wo.start_date || !wo.chamber_duration_days) return
      if (allocatedWoIds.has(wo.id)) return
      if (!['Planning', 'In_Progress'].includes(wo.status)) return
      let startStr = wo.start_date
      if (startStr.length === 10) startStr += 'T00:00:00'
      const startTime = new Date(startStr).getTime()
      const endTime = startTime + wo.chamber_duration_days * 24 * 3600 * 1000
      if (!groupMinTimes[unallocatedGroup] || startTime < groupMinTimes[unallocatedGroup]) groupMinTimes[unallocatedGroup] = startTime
      if (!groupItems[unallocatedGroup]) groupItems[unallocatedGroup] = []
      groupItems[unallocatedGroup].push({
        name: wo.id, groupName: unallocatedGroup, startTime, endTime,
        itemStyle: { color: '#909399' },
        statusText: `待分配 · ${wo.project_code} · ${wo.pn_code} · ${wo.machine_count}台`
      })
    })

    // ④ 泳道分配 + 生成 data
    Object.entries(groupItems).forEach(([cName, items]) => {
      if (items.length === 0) return
      assignLanes(items)
      const totalLanes = items[0].totalLanes
      items.forEach(item => {
        data.push({
          name: item.name, groupName: cName,
          value: [-1, item.startTime, item.endTime, item.endTime - item.startTime, item.laneIndex, totalLanes],
          itemStyle: item.itemStyle, statusText: item.statusText, extraInfo: item.extraInfo
        })
      })
    })

    // ⑤ rawCategories：每个温箱一行
    rawCategories = Object.keys(groupMinTimes)
      .map(name => ({ name, earliestTime: groupMinTimes[name] === Infinity ? 9e15 : groupMinTimes[name] }))
    rawCategories.sort((a, b) => a.earliestTime - b.earliestTime)

  } else {
    const wos = allWorkOrders.value.filter(wo => wo.start_date || wo.actual_start_date)
    const groupMinTimes = {}
    const groupItems = {}   // groupName -> [{startTime, endTime, ...item}]

    wos.forEach(wo => {
      let groupName = ''
      if (ganttViewType.value === 'WO') groupName = wo.id
      else if (ganttViewType.value === 'PN') groupName = wo.pn_code || 'N/A'
      else groupName = wo.project_code || 'N/A'

      let startStr = wo.actual_start_date || wo.start_date
      let endStr = wo.actual_end_date || wo.end_date || startStr
      if (!startStr) return
      if (startStr.length === 10) startStr += 'T00:00:00'
      if (endStr.length === 10) endStr += 'T23:59:59'
      const startTime = new Date(startStr).getTime()
      let endTime = new Date(endStr).getTime()
      if (startTime >= endTime) endTime = startTime + 60 * 1000

      if (!groupMinTimes[groupName] || startTime < groupMinTimes[groupName]) groupMinTimes[groupName] = startTime
      if (!groupItems[groupName]) groupItems[groupName] = []
      groupItems[groupName].push({
        name: wo.id, groupName, startTime, endTime,
        itemStyle: { color: statusColorMap[wo.status] || '#409eff' },
        statusText: getStatusText(wo.status),
        extraInfo: {
          pn_code: wo.pn_code || '—', project_code: wo.project_code || '—',
          machine_count: wo.machine_count || 1,
          planned_start: wo.start_date, planned_end: wo.end_date,
          actual_start: wo.actual_start_date, actual_end: wo.actual_end_date,
        }
      })
    })

    // 泳道分配 + 生成 data
    Object.entries(groupItems).forEach(([groupName, items]) => {
      if (ganttViewType.value === 'WO') {
        // WO 视图：每组只有一条，不需要泳道
        items.forEach(item => {
          data.push({
            name: item.name, groupName,
            value: [-1, item.startTime, item.endTime, item.endTime - item.startTime, 0, 1],
            itemStyle: item.itemStyle, statusText: item.statusText, extraInfo: item.extraInfo
          })
        })
      } else {
        // PN / Project 视图：同组内做泳道分配
        assignLanes(items)
        const totalLanes = items[0].totalLanes
        items.forEach(item => {
          data.push({
            name: item.name, groupName,
            value: [-1, item.startTime, item.endTime, item.endTime - item.startTime, item.laneIndex, totalLanes],
            itemStyle: item.itemStyle, statusText: item.statusText, extraInfo: item.extraInfo
          })
        })
      }
    })

    rawCategories = Object.keys(groupMinTimes)
      .map(name => ({ name, earliestTime: groupMinTimes[name] }))
    rawCategories.sort((a, b) => a.earliestTime - b.earliestTime)
  }

  // categories: one entry per group (project / chamber / WO)
  const categories = rawCategories.map(c => c.name)

  // Assign value[0] = category index (by groupName)
  data.forEach(item => {
    item.value[0] = categories.indexOf(item.groupName)
  })


  const option = {
    tooltip: {
      formatter: function (params) {
        const fmtD = (ts) => {
          if (!ts) return '—'
          const d = typeof ts === 'number' ? new Date(ts) : new Date(ts)
          return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')
        }
        const base = `<div style="font-weight:bold;margin-bottom:4px">${params.name}</div>
                <div>状态: ${params.data.statusText}</div>`
        const extra = params.data.extraInfo
        if (extra) {
          return base +
            `<div>PN: ${extra.pn_code}</div>` +
            `<div>项目: ${extra.project_code}</div>` +
            `<div>机台数: ${extra.machine_count} 台</div>` +
            `<div>计划: ${fmtD(extra.planned_start)} ~ ${fmtD(extra.planned_end)}</div>` +
            (extra.actual_start
              ? `<div>实际: ${fmtD(extra.actual_start)} ~ ${fmtD(extra.actual_end || params.value[2])}</div>`
              : '')
        }
        return base +
          `<div>开始: ${fmtD(params.value[1])}</div>` +
          `<div>结束: ${fmtD(params.value[2])}</div>`
      }
    },
    grid: {
      left: 160,
      right: '4%',
      bottom: '15%',
      top: '5%'
    },
    xAxis: {
      type: 'time',
      minInterval: 3600 * 24 * 1000,  // snap to day
      axisLabel: {
         formatter: '{yyyy}-{MM}-{dd}'
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(58, 123, 213, 0.1)'
        }
      }
    },
    yAxis: {
      type: 'category',
      data: categories,
      inverse: true,
      axisLabel: {
        width: 150,
        overflow: 'truncate',
        color: '#B0BEC5'
      },

      splitLine: {
        show: true,
        lineStyle: {
          color: 'rgba(58, 123, 213, 0.1)'
        }
      }
    },
    series: [
      {
        type: 'custom',
        renderItem: function (params, api) {
          const categoryIndex = api.value(0)   // group row index
          const laneIndex  = api.value(4) ?? 0
          const totalLanes = api.value(5) ?? 1

          const start = api.coord([api.value(1), categoryIndex])
          const end   = api.coord([api.value(2), categoryIndex])
          const rowH  = api.size([0, 1])[1]

          let barH, barY
          if (totalLanes <= 1) {
            barH = rowH * 0.6
            barY = start[1] - barH / 2
          } else {
            // Divide the row evenly; leave a small gap between lanes
            const laneH = rowH / totalLanes
            barH = laneH * 0.75
            barY = start[1] - rowH / 2 + laneIndex * laneH + (laneH - barH) / 2
          }

          const rectShape = echarts.graphic.clipRectByRect({
            x: start[0],
            y: barY,
            width: Math.max(end[0] - start[0], 4),
            height: barH
          }, {
            x: params.coordSys.x,
            y: params.coordSys.y,
            width: params.coordSys.width,
            height: params.coordSys.height
          })

          return rectShape && {
            type: 'rect',
            transition: ['shape'],
            shape: { ...rectShape, r: 3 },
            style: api.style()
          }
        },
        itemStyle: { opacity: 0.9 },
        encode: { x: [1, 2], y: 0 },
        data: data
      }
    ]
  }
  
  // Y轴可见行数：放大后的甘特图可以同时显示更多行
  const visibleRows = 12
  if (categories.length > visibleRows) {
    option.dataZoom = [
      {
        type: 'slider',
        yAxisIndex: 0,
        start: 0,
        end: Math.min(100, (visibleRows / categories.length) * 100),
        right: 10,
        borderColor: 'transparent',
        fillerColor: 'rgba(58, 123, 213, 0.1)'
      },
      {
        type: 'inside',
        yAxisIndex: 0,
        zoomOnMouseWheel: false,
        moveOnMouseMove: true,
        moveOnMouseWheel: true
      }
    ]
    option.grid.right = '8%'
  }
  
  echartsInstance.setOption(option)
}




const deleteWorkOrderById = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除工单"${row.id}"吗？此操作不可恢复，系统将自动重排受影响的工单。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    router.push(`/delete-reschedule?wo_id=${row.id}`)
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete work order:', error)
    }
  }
}

const exportWorkOrders = () => {
  const data = filteredWorkOrders.value
  if (data.length === 0) {
    ElMessage.warning('没有可导出的数据')
    return
  }
  exportLoading.value = true
  try {
    const exportData = data.map(wo => ({
      '工单号': wo.id,
      'PN': wo.pn_code,
      '项目': wo.project_code,
      '状态': getStatusText(wo.status),

      '计划开始': wo.start_date || 'N/A',
      '计划结束': wo.end_date || 'N/A',
      '实际开始': wo.actual_start_date || 'N/A',
      '实际结束': wo.actual_end_date || 'N/A',
      '报告链接': wo.report_url || 'N/A',
      '创建时间': wo.created_at || 'N/A'
    }))

    const ws = XLSX.utils.json_to_sheet(exportData)
    ws['!cols'] = Object.keys(exportData[0]).map(() => ({ wch: 18 }))
    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, '工单列表')
    const dateStr = new Date().toISOString().split('T')[0]
    XLSX.writeFile(wb, `工单列表_${dateStr}.xlsx`)
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Export failed:', error)
    ElMessage.error('导出失败')
  } finally {
    exportLoading.value = false
  }
}
</script>

<style scoped>
.dashboard-tech {
  min-height: 100%;
}

.stat-card {
  margin-bottom: 20px;
  cursor: default;
  transition: all 0.3s ease;
  border: 1px solid var(--tech-border);
}

.stat-card.clickable {
  cursor: pointer;
}

.stat-card.clickable:hover {
  transform: translateY(-2px);
  box-shadow: var(--tech-glow-hover);
  border-color: var(--tech-accent-cyan);
}

.stat-card.active {
  border: 1px solid var(--tech-accent-cyan);
  box-shadow: inset 0 0 20px rgba(0, 240, 255, 0.2), var(--tech-glow);
}

.stat-card-inner {
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.glow-box {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(58, 123, 213, 0.05);
  border: 1px solid rgba(58, 123, 213, 0.1);
}

.stat-icon.all { color: var(--tech-accent-blue); border-color: var(--tech-accent-blue); box-shadow: 0 0 10px rgba(58, 123, 213, 0.2); }
.stat-icon.queued { color: var(--tech-text-secondary); }
.stat-icon.pending { color: #e6a23c; border-color: #e6a23c; box-shadow: 0 0 10px rgba(230, 162, 60, 0.2); }
.stat-icon.in-progress { color: #67c23a; border-color: #67c23a; box-shadow: 0 0 10px rgba(103, 194, 58, 0.2); }
.stat-icon.completed { color: #f56c6c; border-color: #f56c6c; box-shadow: 0 0 10px rgba(245, 108, 108, 0.2); }
.stat-icon.archived { color: #909399; border-color: #909399; box-shadow: 0 0 10px rgba(144, 147, 153, 0.2); }


.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--tech-text-primary);
  line-height: 1.2;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: var(--tech-text-secondary);
  font-weight: 500;
  letter-spacing: 0.5px;
}

.tech-card {
  margin-bottom: 24px;
  border: var(--glass-border);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid rgba(58, 123, 213, 0.1);
}

.header-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 18px;
  font-weight: 600;
  color: var(--tech-text-primary);
  letter-spacing: 0.5px;
}

.header-icon {
  font-size: 20px;
  color: var(--tech-accent-blue);
  filter: drop-shadow(0 0 5px rgba(58, 123, 213, 0.2));
}

.header-buttons {
  display: flex;
  gap: 12px;
}

.create-btn {
  background: rgba(58, 123, 213, 0.1);
  border: 1px solid var(--tech-accent-blue);
  color: var(--tech-accent-blue);
  padding: 8px 20px;
  font-weight: 600;
  border-radius: 8px;
  transition: all 0.3s;
  box-shadow: 0 0 10px rgba(58, 123, 213, 0.1);
}

.create-btn:hover {
  background: rgba(58, 123, 213, 0.2);
  box-shadow: var(--tech-glow);
  transform: translateY(-1px);
}

.batch-delete-btn {
  background: rgba(245, 108, 108, 0.1);
  border: 1px solid #f56c6c;
  color: #f56c6c;
  padding: 8px 20px;
  font-weight: 600;
  border-radius: 8px;
  transition: all 0.3s;
}

.batch-delete-btn:hover {
  background: rgba(245, 108, 108, 0.2);
  box-shadow: 0 0 15px rgba(245, 108, 108, 0.4);
}

.dialog-delete-btn {
  background: rgba(245, 108, 108, 0.1);
  border: 1px solid #f56c6c;
  color: #f56c6c;
  padding: 8px 16px;
  font-weight: 600;
  border-radius: 8px;
  transition: all 0.3s;
}

.dialog-delete-btn:hover {
  background: rgba(245, 108, 108, 0.2);
  box-shadow: 0 0 15px rgba(245, 108, 108, 0.4);
}

.resource-info {
  padding: 24px;
}

.progress-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.progress-label {
  font-size: 15px;
  font-weight: 500;
  color: var(--tech-text-primary);
  margin-bottom: 4px;
}

.progress-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.usage-text {
  font-size: 15px;
  font-weight: 500;
  color: var(--tech-text-primary);
}

.percentage-badge {
  padding: 4px 12px;
  border-radius: 12px;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.table-container {
  padding: 24px;
}

.modern-table {
  border-radius: 8px;
  overflow: hidden;
  background: transparent !important;
  border: 1px solid var(--tech-border);
  box-shadow: 0 4px 20px rgba(31,38,135,0.05);
}

.col-filter-header {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 2px;
  padding: 2px 0;
  line-height: 1.4;
}
.col-filter-header span {
  font-size: 13px;
  font-weight: 600;
  color: #B0BEC5;
  white-space: nowrap;
}
:deep(.col-filter-header .el-input__wrapper),
:deep(.col-filter-header .el-select .el-input__wrapper) {
  background: rgba(255,255,255,0.05);
  box-shadow: none;
  border: 1px solid rgba(255,255,255,0.12);
}
:deep(.col-filter-header .el-date-editor.el-input__wrapper) {
  background: rgba(255,255,255,0.05);
  box-shadow: none;
  border: 1px solid rgba(255,255,255,0.12);
}

:deep(.el-table) {
  background-color: transparent !important;
  --el-table-border-color: rgba(58, 123, 213, 0.1);
  --el-table-header-bg-color: rgba(58, 123, 213, 0.05);
  --el-table-row-hover-bg-color: rgba(58, 123, 213, 0.02);
}

:deep(.el-table th.el-table__cell) {
  background: rgba(58, 123, 213, 0.05) !important;
  color: var(--tech-text-primary);
  font-weight: 600;
  border-bottom: 1px solid rgba(58, 123, 213, 0.1);
}

:deep(.el-table tr) {
  background-color: transparent !important;
}

:deep(.el-table td.el-table__cell) {
  border-bottom: 1px solid rgba(58, 123, 213, 0.1);
}

.wo-link {
  font-weight: 600;
  font-size: 14px;
  color: var(--tech-accent-blue) !important;
}

.wo-link:hover {
  text-decoration: underline;
}

.status-tag {
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 12px;
  border: none;
  box-shadow: 0 2px 8px rgba(0,0,0,0.2);
  letter-spacing: 0.5px;
}

.modern-dialog :deep(.el-dialog) {
  background: var(--tech-bg-secondary);
  border: 1px solid var(--tech-border);
  box-shadow: 0 15px 50px rgba(31,38,135,0.15), inset 0 0 0 1px rgba(255,255,255,0.5);
  border-radius: 12px;
}

.modern-dialog :deep(.el-dialog__header) {
  background: rgba(58, 123, 213, 0.05);
  padding: 20px 24px;
  margin: 0;
  border-bottom: 1px solid rgba(58, 123, 213, 0.1);
}

.modern-dialog :deep(.el-dialog__title) {
  color: var(--tech-text-primary);
  font-weight: 600;
  font-size: 18px;
  letter-spacing: 0.5px;
}

.modern-dialog :deep(.el-dialog__body) {
  padding: 30px 24px;
}

.modern-dialog :deep(.el-dialog__footer) {
  padding: 20px 24px;
  border-top: 1px solid rgba(58, 123, 213, 0.1);
  background: rgba(58, 123, 213, 0.02);
}

.cancel-btn {
  padding: 8px 20px;
  font-weight: 500;
  background: #fff;
  border: 1px solid #dcdfe6;
  color: var(--tech-text-secondary);
  transition: all 0.3s;
}

.cancel-btn:hover {
  background: #f8fafc;
  color: var(--tech-text-primary);
  border-color: #c0c4cc;
}

.confirm-btn {
  background: rgba(58, 123, 213, 0.1);
  border: 1px solid var(--tech-accent-blue);
  color: var(--tech-accent-blue);
  padding: 8px 24px;
  font-weight: 600;
  box-shadow: 0 0 10px rgba(58, 123, 213, 0.1);
  transition: all 0.3s;
}

.confirm-btn:hover {
  background: rgba(58, 123, 213, 0.2);
  box-shadow: var(--tech-glow);
  transform: translateY(-1px);
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
  padding: 12px 0 0;
  background: transparent;
  align-items: center;
}

:deep(.el-pagination) {
  --el-pagination-bg-color: #fff;
  --el-pagination-hover-color: var(--tech-accent-blue);
  font-size: 13px;
}

:deep(.el-pagination button) {
  background: #fff !important;
  color: var(--tech-text-secondary);
  border: 1px solid #e2e8f0;
}

:deep(.el-pagination .el-pager li) {
  background: #fff !important;
  color: var(--tech-text-secondary);
  border: 1px solid #e2e8f0;
  margin: 0 4px;
  border-radius: 4px;
}

:deep(.el-pagination .el-pager li.is-active) {
  background: rgba(58, 123, 213, 0.1) !important;
  color: var(--tech-accent-blue);
  border-color: var(--tech-accent-blue);
  box-shadow: 0 0 5px rgba(58, 123, 213, 0.2);
}

.action-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  flex-wrap: wrap;
}

.action-buttons .el-button {
  padding: 2px 6px;
  font-size: 13px;
}
.gantt-collapse-body {
  overflow: hidden;
  max-height: 1100px;
  transition: max-height 0.35s ease, opacity 0.3s ease;
  opacity: 1;
}
.gantt-collapse-body.collapsed {
  max-height: 0;
  opacity: 0;
}
</style>

<style>
/* PN 列 hover 详情浮层 */
.pn-code-hover {
  cursor: default;
  font-weight: 500;
  text-decoration: underline dotted;
  text-underline-offset: 3px;
  white-space: nowrap;
}
.pn-code-hover:hover { color: #66b1ff; }

.pn-float-card {
  position: fixed;
  z-index: 99999;
  width: 250px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 10px 12px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.12);
  pointer-events: none;
}
.pn-fc-code {
  font-weight: 600;
  font-size: 12.5px;
  color: #1e40af;
  margin-bottom: 7px;
  letter-spacing: 0.3px;
}
.pn-fc-specs {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 6px;
}
.pn-tag {
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 4px;
  padding: 1px 6px;
  font-size: 11.5px;
  color: #1d4ed8;
  white-space: nowrap;
}
.pn-fc-line {
  font-size: 12px;
  color: #475569;
  margin-top: 3px;
}
.pn-fc-die {
  font-size: 11px;
  color: #94a3b8;
  margin-top: 4px;
  line-height: 1.4;
  word-break: break-all;
}
</style>


