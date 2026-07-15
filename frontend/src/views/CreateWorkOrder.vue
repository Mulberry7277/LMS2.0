<template>
  <div class="create-work-order">
    <!-- ===== STEP 1: 填写基本信息 ===== -->
    <el-card v-if="!showPreview">
      <template #header>
        <div class="card-header">
          <span>批量创建工单</span>
          <el-button @click="$router.back()">返回</el-button>
        </div>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" label-position="top" class="modern-form">

        <!-- PN 多选 -->
        <el-form-item label="内存 PN" prop="pn_ids">
          <el-select
            v-model="form.pn_ids"
            placeholder="请选择内存PN（可多选，支持按 PN码/容量/频率/供应商/Die 搜索）"
            style="width: 100%"
            filterable clearable multiple
            :filter-method="filterPN"
            popper-class="pn-select-dropdown"
            @change="handlePNChange"
            size="large"
          >
            <el-option
              v-for="pn in filteredPNs"
              :key="pn.id"
              :label="pn.pn_code"
              :value="pn.id"
            >
              <div style="padding:6px 0;line-height:1.5;width:100%">
                <!-- 第一行：PN码 -->
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:3px">
                  <span style="font-weight:600;font-size:13px;color:var(--el-text-color-primary)">{{ pn.pn_code }}</span>
                </div>
                <!-- 第二行：容量 / 代际 / 频率 / 内存类型 -->
                <div style="display:flex;gap:8px;color:#606266;font-size:12px;margin-bottom:2px">
                  <span v-if="pn.capacity">{{ pn.capacity }}</span>
                  <span v-if="pn.generation">{{ pn.generation }}</span>
                  <span v-if="pn.frequency">{{ pn.frequency }}</span>
                  <span v-if="pn.memory_type">{{ pn.memory_type }}</span>
                </div>
                <!-- 第三行：供应商 + Die 信息 -->
                <div style="display:flex;gap:12px;color:#909399;font-size:11px">
                  <span v-if="pn.supplier">{{ pn.supplier }}</span>
                  <span v-if="pn.die_wafer_tech_package" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:260px">{{ pn.die_wafer_tech_package }}</span>
                </div>
              </div>
            </el-option>
          </el-select>
        </el-form-item>

        <!-- 每个PN的送样数量单独模块 -->
        <div v-if="form.pn_ids.length > 0" class="pn-sample-module glass-panel" style="margin-bottom: 24px; padding: 24px; border-radius: 8px; background: rgba(58, 123, 213, 0.03); border: 1px dashed rgba(58, 123, 213, 0.3);">
          <div style="font-weight: 600; color: var(--tech-text-primary); margin-bottom: 20px; display: flex; align-items: center; gap: 8px; font-size: 15px;">
            <el-icon color="var(--tech-accent-blue)"><List /></el-icon>
            各内存 PN 样件分配 (颗)
          </div>
          <el-row :gutter="20">
            <el-col :span="6" :xs="12" :sm="8" :md="6" v-for="pnId in form.pn_ids" :key="'sample_' + pnId" style="margin-bottom: 16px;">
              <div style="display: flex; flex-direction: column; background: var(--tech-bg-secondary); padding: 16px; border-radius: 8px; border: 1px solid var(--tech-border); box-shadow: 0 2px 12px rgba(0,0,0,0.02);">
                <div style="font-size: 14px; color: var(--tech-text-secondary); margin-bottom: 12px; font-weight: 600; text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                  {{ getPNCode(pnId) }}
                </div>
                <el-input-number
                  v-model="pnSampleCounts[pnId]"
                  :min="1" :max="9999"
                  style="width: 100%"
                  controls-position="right"
                />
              </div>
            </el-col>
          </el-row>
        </div>

        <el-row :gutter="32">
          <el-col :span="12">
            <!-- 选项目类型 -->
            <el-form-item label="项目类型" prop="project_type">
              <el-select
                v-model="form.project_type"
                placeholder="请先选择项目类型"
                style="width: 100%"
                clearable
                @change="onProjectTypeChange"
                size="large"
              >
                <el-option
                  v-for="t in projectTypes"
                  :key="t"
                  :label="t"
                  :value="t"
                />
              </el-select>
              <div v-if="form.project_type" style="margin-top:4px;color:#909399;font-size:12px">
                该类型下共 {{ filteredProjects.length }} 个项目
              </div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <!-- 同类型项目中多选 -->
            <el-form-item label="选择项目" prop="project_ids">
              <el-select
                v-model="form.project_ids"
                placeholder="请先选择项目类型再选择项目"
                style="width: 100%"
                multiple filterable
                :disabled="!form.project_type"
                size="large"
                @change="handleProjectChange"
              >
                <el-option
                  v-for="p in filteredProjects"
                  :key="p.id"
                  :label="p.project_code"
                  :value="p.id"
                >
                  <div style="display:flex;justify-content:space-between;width:100%">
                    <span>{{ p.project_code }}</span>
                    <span style="color:#909399;font-size:12px;margin-left:10px;">
                      {{ p.machine_count }}台 · 测试{{ getTestCycle(p) }}天 · 温箱{{ getChamberDuration(p) }}天
                    </span>
                  </div>
                </el-option>
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 每个项目的配置单独模块 -->
        <div v-if="form.project_ids.length > 0" class="pn-sample-module glass-panel" style="margin-bottom: 24px; padding: 24px; border-radius: 8px; background: rgba(58, 123, 213, 0.03); border: 1px dashed rgba(58, 123, 213, 0.3);">
          <div style="font-weight: 600; color: var(--tech-text-primary); margin-bottom: 20px; display: flex; align-items: center; gap: 8px; font-size: 15px;">
            <el-icon color="var(--tech-accent-blue)"><List /></el-icon>
            各项目温箱验证时长与可用机台分配
          </div>
          <el-row :gutter="20">
            <el-col :span="12" :xs="24" :sm="12" :md="12" v-for="projId in form.project_ids" :key="'proj_' + projId" style="margin-bottom: 16px;">
              <div style="display: flex; flex-direction: column; background: var(--tech-bg-secondary); padding: 16px; border-radius: 8px; border: 1px solid var(--tech-border); box-shadow: 0 2px 12px rgba(0,0,0,0.02);">
                <div style="font-size: 14px; color: var(--tech-text-secondary); margin-bottom: 12px; font-weight: 600; text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                  {{ projects.find(p => p.id === projId)?.project_code || '' }}
                </div>
                <div style="display: flex; gap: 16px;">
                  <div style="flex: 1;">
                    <div style="font-size: 12px; color: #909399; margin-bottom: 4px;">每工单占有机台数</div>
                    <el-input-number v-model="projectMachineCounts[projId]" :min="1" :max="50" style="width: 100%" controls-position="right" size="small"/>
                  </div>
                  <div style="flex: 1;">
                    <div style="font-size: 12px; color: #909399; margin-bottom: 4px;">期望温箱验证时长(天)</div>
                    <el-input-number v-model="projectChamberDurations[projId]" :min="1" :max="365" style="width: 100%" controls-position="right" size="small"/>
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </div>

        <el-row :gutter="32">
          <el-col :span="12">
            <!-- 期望开始日期 -->
            <el-form-item label="期望最早开始日期" prop="start_date">
              <el-date-picker
                v-model="form.start_date"
                type="date"
                placeholder="不填则默认为今天"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                style="width:100%"
                size="large"
              />
              <div style="margin-top:4px;color:#909399;font-size:12px">
                排队冲突时将自动重计算{{ form.skip_non_workdays ? '到最近可用工作日' : '到最近自然日' }}
              </div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <!-- 排期优先顺序 -->
            <el-form-item label="合并计算优先级">
              <div style="display:flex; height:40px; align-items:center;">
                <el-radio-group v-model="form.batch_order">
                  <el-radio value="pn_first">
                    PN 贯穿优先
                    <span style="color:#909399;font-size:12px;margin-left:4px;">(同一PN完成各阶段后排下一个)</span>
                  </el-radio>
                  <el-radio value="project_first">
                    项目节点优先
                    <span style="color:#909399;font-size:12px;margin-left:4px;">(按项目完成所有PN并发)</span>
                  </el-radio>
                </el-radio-group>
              </div>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="32">
          <el-col :span="12">
            <!-- 优先级 -->
            <el-form-item label="工单优先级" prop="priority">
              <el-radio-group v-model="form.priority" size="large">
                <el-radio-button :value="1">普通</el-radio-button>
                <el-radio-button :value="2">高优先</el-radio-button>
                <el-radio-button :value="3">加急</el-radio-button>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <!-- 跳过周末/节假日 -->
            <el-form-item>
              <el-checkbox v-model="form.skip_non_workdays" size="large">
                <span style="color: var(--tech-text-primary);">是否跳过节假日 (周末及法定节假日不安排测试)</span>
              </el-checkbox>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item>
          <el-button type="primary" @click="handlePreview" :loading="loading">预览排期</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- ===== STEP 2: 预览 & 手动调整 ===== -->
    <el-card v-if="showPreview">
      <template #header>
        <div class="card-header">
          <div style="display:flex;align-items:center;gap:12px">
            <el-button circle @click="showPreview = false"><el-icon><ArrowLeft /></el-icon></el-button>
            <span style="font-weight:bold">排期预览 — 共 {{ previewWorkOrders.length }} 个工单</span>
          </div>
          <div style="display:flex;gap:8px">
            <el-button @click="reAutoSchedule" :loading="loading">重新自动排期</el-button>
            <el-button type="primary" @click="handleSubmit" :loading="loading">
              确认提交 ({{ previewWorkOrders.length }})
            </el-button>
          </div>
        </div>
      </template>

      <el-alert type="info" :closable="false" style="margin-bottom:16px">
        <template #title>
          绿色行=资源充足按期开始；黄色行=已自动顺延。可调整顺序或修改机台数，点「重新自动排期」刷新。
          &nbsp;·&nbsp;
          <b>{{ form.skip_non_workdays ? '⏭ 已跳过周末/节假日' : '📅 按自然日排期' }}</b>
          &nbsp;·&nbsp;
          <b>🏭 可用温箱：{{ activeChamberCount > 0 ? activeChamberCount + ' 台' : '暂无可用温箱' }}</b>
        </template>
      </el-alert>

      <el-table
        :data="previewWorkOrders"
        border stripe
        :row-class-name="previewRowClass"
        style="width:100%"
      >
        <el-table-column label="顺序" width="75" align="center">
          <template #default="{ $index }">
            <div style="display:flex;flex-direction:column;align-items:center;gap:2px">
              <el-button link size="small" :disabled="$index === 0" @click="moveRow($index, -1)">▲</el-button>
              <span style="font-size:12px;color:#909399">{{ $index + 1 }}</span>
              <el-button link size="small" :disabled="$index === previewWorkOrders.length - 1" @click="moveRow($index, 1)">▼</el-button>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="pn_code" label="内存 PN" width="140" />
        <el-table-column prop="project_code" label="项目" width="150" />

        <el-table-column label="机台数" width="110" align="center">
          <template #default="{ row }">
            <el-input-number
              v-model="row.machine_count"
              :min="1" :max="row.project_machine_count || 99"
              size="small" controls-position="right" style="width:90px"
            />
          </template>
        </el-table-column>

        <el-table-column label="样品数" width="110" align="center">
          <template #default="{ row }">
            <el-input-number
              v-model="row.sample_count"
              :min="1" :max="9999"
              size="small" controls-position="right" style="width:90px"
            />
          </template>
        </el-table-column>

        <el-table-column label="测试周期" width="110" align="center">
          <template #default="{ row }">
            <el-input-number
              v-model="row.test_cycle"
              :min="1" :max="365"
              size="small" controls-position="right" style="width:90px"
              @change="(val) => { if (row.chamber_duration_days > val) row.chamber_duration_days = val }"
            />
          </template>
        </el-table-column>

        <el-table-column label="温箱时长" width="110" align="center">
          <template #default="{ row }">
            <el-input-number
              v-model="row.chamber_duration_days"
              :min="1" :max="row.test_cycle || 365"
              size="small" controls-position="right" style="width:90px"
            />
          </template>
        </el-table-column>

        <el-table-column label="开始日期" width="110" align="center">
          <template #default="{ row }">
            <span style="font-size:13px">{{ row.start_date }}</span>
          </template>
        </el-table-column>

        <el-table-column label="结束日期" width="110" align="center">
          <template #default="{ row }">
            <span style="font-size:13px">{{ row.end_date }}</span>
          </template>
        </el-table-column>



        <el-table-column label="排程说明" min-width="180">
          <template #default="{ row }">
            <span :style="{ color: row.delayed ? '#e6a23c' : '#67c23a', fontSize: '12px' }">
              {{ row.schedule_note }}
            </span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="65" align="center">
          <template #default="{ $index }">
            <el-button type="danger" link size="small" @click="removePreviewRow($index)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div style="margin-top:20px;text-align:right">
        <el-button @click="showPreview = false">返回修改</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="loading" style="margin-left:12px">
          确认提交 ({{ previewWorkOrders.length }} 个WO)
        </el-button>
      </div>
    </el-card>

    <!-- 提交结果 -->
    <el-dialog v-model="resultDialogVisible" title="批量创建结果" width="540px">
      <div class="result-summary">
        <p>成功创建 <strong>{{ successCount }}</strong> 个工单</p>
        <p v-if="failedCount > 0">失败 <strong>{{ failedCount }}</strong> 个</p>
        <div v-if="failedWorkOrders.length > 0" class="failed-list">
          <p>失败明细：</p>
          <ul>
            <li v-for="item in failedWorkOrders" :key="item.pn_code + item.project_code">
              {{ item.pn_code }} × {{ item.project_code }}: {{ item.error }}
            </li>
          </ul>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="handleResultConfirm">完成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { workOrderAPI, productPNAPI, projectAPI, chamberAPI } from '@/api/modules'
import {
  toDateStr as _toDateStr,
  nextWorkday as _nextWorkday,
  getChamberDuration,
  scheduleOnePair as _scheduleOnePair,
} from '@/utils/scheduler'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const productPNs = ref([])
const projects = ref([])
const chamberList = ref([])   // 所有活跃温箱
// 活跃温箱台数
const activeChamberCount = computed(() => chamberList.value.length)

const showPreview = ref(false)
const previewWorkOrders = ref([])
const resultDialogVisible = ref(false)
const successCount = ref(0)
const failedCount = ref(0)
const failedWorkOrders = ref([])

const form = ref({
  pn_ids: [],
  project_type: '',       // 先选类型，再选项目
  project_ids: [],
  start_date: '',
  priority: 1,
  batch_order: 'pn_first',
  skip_non_workdays: true
})
const pnSampleCounts = ref({})
const projectMachineCounts = ref({})
const projectChamberDurations = ref({})

// PN 搜索过滤
const pnSearchQuery = ref('')
const filteredPNs = computed(() => {
  if (!pnSearchQuery.value) return productPNs.value
  const q = pnSearchQuery.value.toLowerCase()
  return productPNs.value.filter(pn =>
    (pn.pn_code || '').toLowerCase().includes(q) ||
    (pn.fru || '').toLowerCase().includes(q) ||
    (pn.memory_type || '').toLowerCase().includes(q) ||
    (pn.capacity || '').toLowerCase().includes(q) ||
    (pn.generation || '').toLowerCase().includes(q) ||
    (pn.frequency || '').toLowerCase().includes(q) ||
    (pn.supplier || '').toLowerCase().includes(q) ||
    (pn.die_wafer_tech_package || '').toLowerCase().includes(q)
  )
})
const filterPN = (q) => { pnSearchQuery.value = q }

// 所有不重复的项目类型（过滤掉空值，排序）
const projectTypes = computed(() => {
  const types = new Set(projects.value.map(p => p.project_type).filter(Boolean))
  return [...types].sort()
})

// 按当前选中类型过滤项目列表
const filteredProjects = computed(() => {
  if (!form.value.project_type) return []
  return projects.value.filter(p => p.project_type === form.value.project_type)
})

// 切换项目类型时清空已选项目
const onProjectTypeChange = () => {
  form.value.project_ids = []
  projectMachineCounts.value = {}
  projectChamberDurations.value = {}
}

const rules = {
  pn_ids:       [{ required: true, message: '请选择至少一个内存PN', trigger: 'change' }],
  project_type: [{ required: true, message: '请选择项目类型', trigger: 'change' }],
  project_ids:  [{ required: true, message: '请选择至少一个项目', trigger: 'change' }]
}

// =========================================================
// 🗓️  工作日 & 节假日工具（代理到共享 utils，传入当前 skip 配置）
// =========================================================
const toDateStr = _toDateStr
const nextWorkday = (date) => _nextWorkday(date, form.value.skip_non_workdays)


// =========================================================
// 📋  辅助函数
// =========================================================
const getPNCode = (pnId) => {
  const pn = productPNs.value.find(p => p.id === pnId)
  return pn ? pn.pn_code : `PN-${pnId}`
}

const getTestCycle = (project) => {
  if (project.test_cycle_days) return project.test_cycle_days
  if (project.project_type?.includes('ThinkPad')) return 9
  if (project.project_type?.includes('DT')) return 7
  return 7
}


const handlePNChange = (pnIds) => {
  pnIds.forEach(id => {
    if (pnSampleCounts.value[id] === undefined) pnSampleCounts.value[id] = 50
  })
  Object.keys(pnSampleCounts.value).forEach(id => {
    if (!pnIds.includes(parseInt(id))) delete pnSampleCounts.value[id]
  })
}

const handleProjectChange = (projIds) => {
  projIds.forEach(id => {
    if (projectMachineCounts.value[id] === undefined) {
      const p = projects.value.find(x => x.id === id)
      const pt = p ? (p.project_type || '') : ''
      projectMachineCounts.value[id] = (pt.includes('TDT') || pt.includes('Tiny') || pt.includes('AIO')) ? 4 : 5
    }
    if (projectChamberDurations.value[id] === undefined) {
      const p = projects.value.find(x => x.id === id)
      projectChamberDurations.value[id] = p ? getChamberDuration(p) : 3
    }
  })
  Object.keys(projectMachineCounts.value).forEach(id => {
    if (!projIds.includes(parseInt(id))) {
      delete projectMachineCounts.value[id]
      delete projectChamberDurations.value[id]
    }
  })
}

// =========================================================
// 🔧  核心排程算法（包装 utils/scheduler，注入响应式依赖）
// =========================================================
const scheduleOnePair = (pnId, project, machineCount, sampleCount, testCycle, chamberDuration, desiredStart, scheduledList, existingWOs, pnCode) =>
  _scheduleOnePair({
    pnId, project, machineCount, sampleCount, testCycle, chamberDuration,
    desiredStart, scheduledList, existingWOs,
    numActiveChambers: chamberList.value.length,
    pnCode,
    pnTotalSamples: pnSampleCounts.value,
    skipNonWorkdays: form.value.skip_non_workdays,
  })

// =========================================================
// 🖼️  生成预览
// =========================================================
const buildPairs = () => {
  const pairs = []
  if (form.value.batch_order === 'pn_first') {
    for (const pnId of form.value.pn_ids)
      for (const projId of form.value.project_ids)
        pairs.push({ pnId, projId })
  } else {
    for (const projId of form.value.project_ids)
      for (const pnId of form.value.pn_ids)
        pairs.push({ pnId, projId })
  }
  return pairs
}

const handlePreview = async () => {
  if (!formRef.value) return

  for (const pnId of form.value.pn_ids) {
    if (!pnSampleCounts.value[pnId] || pnSampleCounts.value[pnId] < 1) {
      ElMessage.warning(`请为 ${getPNCode(pnId)} 填写送样数量`)
      return
    }
  }

  await formRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      // ── 拉取现有 WO ──────────────────────────────────────
      const woResp = await workOrderAPI.list()

      const existingWOs = (woResp.data || [])
        .filter(w => ['Planning', 'In_Progress'].includes(w.status) && w.start_date && w.end_date)
        .map(w => {
          // 温箱窗口：优先用已存储的 chamber_start/end，否则退化为 start_date / end_date
          const chamberStart = w.chamber_start_date || w.start_date
          const chamberEnd = w.chamber_start_date && w.chamber_duration_days
            ? toDateStr(new Date(new Date(w.chamber_start_date).getTime() + w.chamber_duration_days * 86400000))
            : (w.chamber_duration_days
                ? toDateStr(new Date(new Date(w.start_date).getTime() + w.chamber_duration_days * 86400000))
                : w.end_date)
          const proj = projects.value.find(p => p.id === w.project_id)
          return {
            project_id: w.project_id, pn_id: w.pn_id,
            start_date: w.start_date, end_date: w.end_date,
            machine_count: w.machine_count || 0, sample_count: w.sample_count || 0,
            chamber_start_date: chamberStart,
            chamber_end_date: chamberEnd,
            machines_per_chamber: proj ? (proj.machines_per_chamber || Infinity) : Infinity,
          }
        })

      const desiredStart = form.value.start_date || toDateStr(nextWorkday(new Date()))
      const pairs = buildPairs()
      const scheduledList = []
      const result = []

      for (const { pnId, projId } of pairs) {
        const pn = productPNs.value.find(p => p.id === pnId)
        const project = projects.value.find(p => p.id === projId)
        if (!pn || !project) continue

        const machineCount = projectMachineCounts.value[projId] || 5
        const memorySlots = project.memory_slots || 1
        const sampleCount = machineCount * memorySlots
        const testCycle = getTestCycle(project)
        const totalSamples = pnSampleCounts.value[pnId] || 0

        if (sampleCount > totalSamples) {
          ElMessage.warning(
            `PN ${pn.pn_code} × ${project.project_code}：每WO需 ${sampleCount} 颗（${machineCount}台×${memorySlots}槽），` +
            `但送样总数仅 ${totalSamples} 颗，请减少机台数或增加送样量。`
          )
          loading.value = false
          return
        }

        // ── 温箱时长：先算好，才能传入排期算法 ──
        let chamberDuration = projectChamberDurations.value[projId] || getChamberDuration(project)
        if (chamberDuration > testCycle) chamberDuration = testCycle

        const scheduled = scheduleOnePair(
          pnId, project, machineCount, sampleCount, testCycle, chamberDuration,
          desiredStart, scheduledList, existingWOs, pn.pn_code
        )

        const wo = {
          pn_id: pnId, pn_code: pn.pn_code,
          project_id: projId, project_code: project.project_code,
          project_machine_count: project.machine_count,
          chamber_duration_days: chamberDuration,
          machine_count: machineCount, sample_count: sampleCount,
          test_cycle: testCycle,
          ...scheduled
        }

        scheduledList.push({
          project_id: projId, pn_id: pnId,
          start_date: wo.start_date, end_date: wo.end_date,
          machine_count: machineCount, sample_count: sampleCount,
          chamber_start_date: scheduled.chamber_start_date,
          chamber_end_date: scheduled.chamber_end_date,
          machines_per_chamber: project.machines_per_chamber || Infinity,
        })
        result.push(wo)
      }

      previewWorkOrders.value = result
      showPreview.value = true
    } catch (err) {
      console.error(err)
      ElMessage.error('生成预览失败：' + (err.message || '未知错误'))
    } finally {
      loading.value = false
    }
  })
}

// 重新自动排期（保持当前顺序和机台数）
const reAutoSchedule = async () => {
  loading.value = true
  try {
    const woResp = await workOrderAPI.list()

    const existingWOs = (woResp.data || [])
      .filter(w => ['Planning', 'In_Progress'].includes(w.status) && w.start_date && w.end_date)
      .map(w => {
        const chamberStart = w.chamber_start_date || w.start_date
        const chamberEnd = w.chamber_start_date && w.chamber_duration_days
          ? toDateStr(new Date(new Date(w.chamber_start_date).getTime() + w.chamber_duration_days * 86400000))
          : (w.chamber_duration_days
              ? toDateStr(new Date(new Date(w.start_date).getTime() + w.chamber_duration_days * 86400000))
              : w.end_date)
        const proj = projects.value.find(p => p.id === w.project_id)
        return {
          project_id: w.project_id, pn_id: w.pn_id,
          start_date: w.start_date, end_date: w.end_date,
          machine_count: w.machine_count || 0, sample_count: w.sample_count || 0,
          chamber_start_date: chamberStart,
          chamber_end_date: chamberEnd,
          machines_per_chamber: proj ? (proj.machines_per_chamber || Infinity) : Infinity,
        }
      })

    const desiredStart = form.value.start_date || toDateStr(nextWorkday(new Date()))
    const scheduledList = []
    const updated = []

    for (const row of previewWorkOrders.value) {
      const project = projects.value.find(p => p.id === row.project_id)
      if (!project) { updated.push(row); continue }

      // 使用用户在预览表中修改过的 test_cycle 和 chamber_duration_days
      const rowTestCycle = row.test_cycle || getTestCycle(project)
      let rowChamberDuration = row.chamber_duration_days || getChamberDuration(project)
      // 温箱时长不能超过测试周期
      if (rowChamberDuration > rowTestCycle) rowChamberDuration = rowTestCycle

      const scheduled = scheduleOnePair(
        row.pn_id, project, row.machine_count, row.sample_count,
        rowTestCycle, rowChamberDuration, desiredStart, scheduledList, existingWOs,
        row.pn_code
      )

      scheduledList.push({
        project_id: row.project_id, pn_id: row.pn_id,
        start_date: scheduled.start_date, end_date: scheduled.end_date,
        machine_count: row.machine_count, sample_count: row.sample_count,
        chamber_start_date: scheduled.chamber_start_date,
        chamber_end_date: scheduled.chamber_end_date,
        machines_per_chamber: project.machines_per_chamber || Infinity,
      })

      updated.push({
        ...row, ...scheduled,
        test_cycle: rowTestCycle,
        chamber_duration_days: rowChamberDuration
      })
    }

    previewWorkOrders.value = updated
    ElMessage.success('重新排期完成')
  } catch (err) {
    ElMessage.error('排期失败：' + (err.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

// =========================================================
// 📊  预览表格操作
// =========================================================
const previewRowClass = ({ row }) => row.delayed ? 'row-delayed' : 'row-ok'

const moveRow = (index, direction) => {
  const arr = previewWorkOrders.value
  const target = index + direction
  if (target < 0 || target >= arr.length) return
  ;[arr[index], arr[target]] = [arr[target], arr[index]]
}

const removePreviewRow = (index) => {
  previewWorkOrders.value.splice(index, 1)
  if (previewWorkOrders.value.length === 0) showPreview.value = false
}

// =========================================================
// 🚀  提交
// =========================================================
const handleSubmit = async () => {
  if (previewWorkOrders.value.length === 0) { ElMessage.warning('预览列表为空'); return }

  // 温箱时长校验：不能超过测试周期
  const invalid = previewWorkOrders.value.filter(w => w.chamber_duration_days > w.test_cycle)
  if (invalid.length > 0) {
    ElMessage.error(`${invalid.length} 条WO的温箱时长超过测试周期，请修正后再提交`)
    return
  }

  loading.value = true
  successCount.value = 0
  failedCount.value = 0
  failedWorkOrders.value = []

  for (const wo of previewWorkOrders.value) {
    try {
      // 创建 WO
      await workOrderAPI.create({
        pn_id: wo.pn_id,
        project_id: wo.project_id,
        chamber_duration_days: wo.chamber_duration_days,
        sample_count: wo.sample_count,
        machine_count: wo.machine_count,
        priority: form.priority,
        start_date: wo.start_date,
        end_date: wo.end_date
      })

      successCount.value++
    } catch (err) {
      failedCount.value++
      failedWorkOrders.value.push({
        pn_code: wo.pn_code,
        project_code: wo.project_code,
        error: err.response?.data?.detail || err.message || '未知错误'
      })
    }
  }

  loading.value = false
  resultDialogVisible.value = true
}

const handleResultConfirm = async () => {
  resultDialogVisible.value = false
  if (form.value.priority > 1 && successCount.value > 0) {
    try {
      await ElMessageBox.confirm(
        '您刚才创建了高级别优先级的工单。是否立即触发全盘重排期引擎，这可能会顺延其他未开始的普通工单？',
        '触发重排期',
        { confirmButtonText: '确定重排', cancelButtonText: '暂不', type: 'warning' }
      )
      loading.value = true
      const res = await workOrderAPI.reOptimize()
      ElMessage.success(res.data.message || '重排期成功')
    } catch (e) {
      // 用户取消
    } finally {
      loading.value = false
    }
  }
  showPreview.value = false
  previewWorkOrders.value = []
  router.push('/dashboard')
}

// =========================================================
// 📦  数据加载
// =========================================================
onMounted(async () => {
  try {
    const [pnRes, projRes, chamberRes] = await Promise.all([
      productPNAPI.list({ limit: 10000 }), projectAPI.list(), chamberAPI.list()
    ])
    productPNs.value = pnRes.data?.data ?? pnRes.data ?? []
    projects.value = projRes.data ?? []
    chamberList.value = (chamberRes.data ?? []).filter(c => c.status === 'active')
  } catch (e) { console.error(e) }
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.result-summary p { margin: 10px 0; font-size: 14px; }
.result-summary strong { color: #409eff; font-size: 16px; }
.failed-list { margin-top: 16px; padding: 10px; background: #fef0f0; border-radius: 4px; }
.failed-list ul { margin: 8px 0; padding-left: 20px; }
.failed-list li { margin: 4px 0; color: #f56c6c; font-size: 13px; }
</style>

<style>
/* 全局：预览表格行颜色（scoped 无法覆盖 el-table 内部） */
.el-table .row-delayed td { background-color: #fdf6ec !important; }
.el-table .row-ok td { background-color: #f0f9eb !important; }

/* PN 下拉选项多行展开：覆盖 el-select-dropdown__item 固定高度 */
.pn-select-dropdown .el-select-dropdown__item {
  height: auto !important;
  line-height: 1.4 !important;
  overflow: visible !important;
  padding: 6px 12px !important;
}
</style>
