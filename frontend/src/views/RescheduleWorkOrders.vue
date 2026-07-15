<template>
  <div class="reschedule">
    <!-- 触发 WO 摘要 -->
    <el-card v-if="triggerWo" style="margin-bottom:16px">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span style="font-weight:bold">重新排期 — 触发工单延期</span>
          <el-button @click="$router.back()">返回</el-button>
        </div>
      </template>
      <el-descriptions :column="4" border size="small">
        <el-descriptions-item label="工单 ID">{{ triggerWo.id }}</el-descriptions-item>
        <el-descriptions-item label="PN">{{ triggerWo.pn_code }}</el-descriptions-item>
        <el-descriptions-item label="项目">{{ triggerWo.project_code }}</el-descriptions-item>
        <el-descriptions-item label="计划结束">{{ triggerWo.end_date }}</el-descriptions-item>
        <el-descriptions-item label="实际结束">
          <el-tag type="danger">{{ triggerWo.actual_end_date }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="延期天数">
          <el-tag type="warning">{{ triggerWo.delay_days }} 天</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="重排起点" :span="2">
          <el-tag type="info">{{ rescheduleStart }}</el-tag>
          <span style="margin-left:8px;color:#909399;font-size:12px">（实际结束次日工作日）</span>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 主卡：受影响 WO 重排预览 -->
    <el-card v-loading="loading">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <div style="display:flex;align-items:center;gap:12px">
            <span style="font-weight:bold">
              受影响工单 — 共 {{ previewRows.length }} 个
            </span>
            <el-tag v-if="previewRows.length === 0 && !loading" type="success">无需调整</el-tag>
          </div>
          <div style="display:flex;gap:8px">
            <el-button @click="runSchedule" :loading="loading" :disabled="previewRows.length === 0">
              重新自动排期
            </el-button>
            <el-button
              type="primary"
              @click="handleSubmit"
              :loading="submitting"
              :disabled="previewRows.length === 0 || !hasChanges"
            >
              确认提交 ({{ changedCount }})
            </el-button>
          </div>
        </div>
      </template>

      <el-empty v-if="!loading && previewRows.length === 0" description="当前没有需要重新排期的 Planning 工单" />

      <template v-else>
        <el-alert type="info" :closable="false" style="margin-bottom:16px">
          <template #title>
            绿色 = 日期不变；黄色 = 已顺延。点击「重新自动排期」刷新，确认无误后点「确认提交」写入数据库。
            &nbsp;·&nbsp;
            <b>🏭 活跃温箱：{{ numActiveChambers > 0 ? numActiveChambers + ' 台' : '未配置（不限）' }}</b>
          </template>
        </el-alert>

        <el-table
          :data="previewRows"
          border
          :row-class-name="rowClass"
          style="width:100%"
        >
          <el-table-column label="工单 ID" prop="id" width="220" />
          <el-table-column label="PN" prop="pn_code" width="130" />
          <el-table-column label="项目" prop="project_code" width="140" />
          <el-table-column label="机台" prop="machine_count" width="70" align="center" />

          <el-table-column label="原开始日" width="115" align="center">
            <template #default="{ row }">
              <span :class="row.start_date !== row.orig_start_date ? 'date-changed' : ''">
                {{ row.orig_start_date }}
              </span>
            </template>
          </el-table-column>

          <el-table-column label="新开始日" width="115" align="center">
            <template #default="{ row }">
              <span :class="row.start_date !== row.orig_start_date ? 'date-new' : ''">
                {{ row.start_date }}
              </span>
            </template>
          </el-table-column>

          <el-table-column label="原结束日" width="115" align="center">
            <template #default="{ row }">
              <span :class="row.end_date !== row.orig_end_date ? 'date-changed' : ''">
                {{ row.orig_end_date }}
              </span>
            </template>
          </el-table-column>

          <el-table-column label="新结束日" width="115" align="center">
            <template #default="{ row }">
              <span :class="row.end_date !== row.orig_end_date ? 'date-new' : ''">
                {{ row.end_date }}
              </span>
            </template>
          </el-table-column>

          <el-table-column label="温箱时长" width="80" align="center">
            <template #default="{ row }">{{ row.chamber_duration_days }}天</template>
          </el-table-column>

          <el-table-column label="排期说明" min-width="200">
            <template #default="{ row }">
              <span style="font-size:12px">{{ row.schedule_note }}</span>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { workOrderAPI, projectAPI, chamberAPI } from '@/api/modules'
import {
  toDateStr,
  nextWorkday,
  getChamberDuration,
  scheduleOnePair,
} from '@/utils/scheduler'

const route  = useRoute()
const router = useRouter()

const loading    = ref(false)
const submitting = ref(false)

const triggerWoId  = route.query.wo_id
const triggerWo    = ref(null)       // 触发 WO 的摘要信息
const affectedWOs  = ref([])         // 原始受影响 WO 列表（来自后端）
const previewRows  = ref([])         // 经排期算法处理后的预览行
const projects     = ref([])
const chamberList  = ref([])

// 活跃温箱台数（排期约束）
const numActiveChambers = computed(() => chamberList.value.length)

// 重排起点：触发 WO 实际结束日的次日工作日
const rescheduleStart = computed(() => {
  if (!triggerWo.value?.actual_end_date) return toDateStr(new Date())
  const base = new Date(new Date(triggerWo.value.actual_end_date).getTime() + 86400000)
  return toDateStr(nextWorkday(base, true))
})

// 是否有任何日期发生了变化
const hasChanges = computed(() => previewRows.value.some(r => r.start_date !== r.orig_start_date || r.end_date !== r.orig_end_date))
const changedCount = computed(() => previewRows.value.filter(r => r.start_date !== r.orig_start_date || r.end_date !== r.orig_end_date).length)

// ──────────────────────────────────────────
//  排期算法
// ──────────────────────────────────────────
const runSchedule = async () => {
  if (!affectedWOs.value.length) return
  loading.value = true
  try {
    // 拉取所有在途 WO（Pending + In_Progress），作为现有占用基线
    const woResp = await workOrderAPI.list()
    const allActiveWOs = (woResp.data || [])
      .filter(w => ['Planning', 'In_Progress'].includes(w.status) && w.start_date && w.end_date)

    // In_Progress WO 作为不可移动的现有占用（affected Planning WOs 会被重新排期，不算在内）
    const affectedIds = new Set(affectedWOs.value.map(w => w.id))
    const existingWOs = allActiveWOs
      .filter(w => w.status === 'In_Progress' || !affectedIds.has(w.id))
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

    // 每个 PN 的样品总量：用各 PN 在 affected WOs 中最大的 sample_count
    // （保守估计：同一 PN 的 WO 不能并行，因为合计会超出可用样品）
    const pnTotalSamples = {}
    for (const wo of affectedWOs.value) {
      const cur = pnTotalSamples[wo.pn_id] || 0
      if (wo.sample_count > cur) pnTotalSamples[wo.pn_id] = wo.sample_count
    }

    const scheduledList = []
    const updated = []

    for (const wo of affectedWOs.value) {
      const project = projects.value.find(p => p.id === wo.project_id)
      if (!project) { updated.push({ ...wo, schedule_note: '⚠ 项目数据未加载' }); continue }

      const testCycle = wo.test_cycle || (project.test_cycle_days || 7)
      let chamberDuration = wo.chamber_duration_days || getChamberDuration(project)
      if (chamberDuration > testCycle) chamberDuration = testCycle

      const scheduled = scheduleOnePair({
        pnId: wo.pn_id,
        project,
        machineCount: wo.machine_count,
        sampleCount: wo.sample_count,
        testCycle,
        chamberDuration,
        desiredStart: rescheduleStart.value,
        scheduledList,
        existingWOs,
        numActiveChambers: numActiveChambers.value,
        pnTotalSamples,
        pnCode: wo.pn_code,
        skipNonWorkdays: true,
      })

      scheduledList.push({
        project_id: wo.project_id, pn_id: wo.pn_id,
        start_date: scheduled.start_date, end_date: scheduled.end_date,
        machine_count: wo.machine_count, sample_count: wo.sample_count,
        chamber_start_date: scheduled.chamber_start_date,
        chamber_end_date: scheduled.chamber_end_date,
        machines_per_chamber: project.machines_per_chamber || Infinity,
      })

      updated.push({
        ...wo,
        ...scheduled,
        orig_start_date: wo.start_date,
        orig_end_date: wo.end_date,
        chamber_duration_days: chamberDuration,
      })
    }

    previewRows.value = updated
  } catch (err) {
    ElMessage.error('排期失败：' + (err.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

// ──────────────────────────────────────────
//  提交
// ──────────────────────────────────────────
const handleSubmit = async () => {
  const changed = previewRows.value.filter(
    r => r.start_date !== r.orig_start_date || r.end_date !== r.orig_end_date
  )
  if (!changed.length) { ElMessage.info('日期无变化，无需提交'); return }

  try {
    await ElMessageBox.confirm(
      `将更新 ${changed.length} 个工单的排期日期，确认提交？`,
      '确认重新排期',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
  } catch { return }

  submitting.value = true
  try {
    await workOrderAPI.bulkReschedule(
      changed.map(r => ({ wo_id: r.id, start_date: r.start_date, end_date: r.end_date }))
    )
    ElMessage.success(`成功更新 ${changed.length} 个工单的排期`)
    // 刷新 orig 日期，使按钮回到「无变化」状态
    previewRows.value = previewRows.value.map(r => ({
      ...r, orig_start_date: r.start_date, orig_end_date: r.end_date
    }))
  } catch (err) {
    ElMessage.error('提交失败：' + (err.response?.data?.detail || err.message || '未知错误'))
  } finally {
    submitting.value = false
  }
}

// ──────────────────────────────────────────
//  行样式
// ──────────────────────────────────────────
const rowClass = ({ row }) =>
  (row.start_date !== row.orig_start_date || row.end_date !== row.orig_end_date)
    ? 'row-delayed'
    : 'row-ok'

// ──────────────────────────────────────────
//  初始化
// ──────────────────────────────────────────
onMounted(async () => {
  if (!triggerWoId) {
    ElMessage.warning('未提供触发工单 ID，请从通知中心进入')
    return
  }
  loading.value = true
  try {
    const [affectedResp, projResp, chamberResp] = await Promise.all([
      workOrderAPI.affected(triggerWoId),
      projectAPI.list(),
      chamberAPI.list(),
    ])

    const data = affectedResp.data
    triggerWo.value    = data.trigger
    affectedWOs.value  = data.affected || []
    projects.value     = projResp.data ?? []
    chamberList.value  = (chamberResp.data ?? []).filter(c => c.status === 'active')

    if (affectedWOs.value.length > 0) {
      await runSchedule()
    }
  } catch (err) {
    ElMessage.error('加载数据失败：' + (err.response?.data?.detail || err.message))
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.date-changed {
  color: #909399;
  text-decoration: line-through;
  font-size: 12px;
}
.date-new {
  color: #e6a23c;
  font-weight: 600;
}
</style>

<style>
.el-table .row-delayed td { background-color: #fdf6ec !important; }
.el-table .row-ok td { background-color: #f0f9eb !important; }
</style>
