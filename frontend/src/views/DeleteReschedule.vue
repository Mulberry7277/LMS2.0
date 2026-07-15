<template>
  <div class="delete-reschedule">
    <!-- 触发删除信息 -->
    <el-card style="margin-bottom:16px">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span style="font-weight:bold">删除工单后重排 — 预览</span>
          <el-button @click="$router.push('/dashboard')">返回</el-button>
        </div>
      </template>
      <el-descriptions :column="3" border size="small">
        <el-descriptions-item label="待删除工单">
          <el-tag v-for="id in deletedWoIds" :key="id" size="small" style="margin-right: 4px;">{{ id }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="最早开始日">{{ deletedWoStartDate }}</el-descriptions-item>
        <el-descriptions-item label="受影响工单">{{ affectedWOs.length }} 个</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <!-- 排期预览 -->
    <el-card v-loading="loading">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span style="font-weight:bold">
            重排预览 — 共 {{ previewRows.length }} 个工单
          </span>
          <div style="display:flex;gap:8px">
            <el-button @click="runSchedule" :loading="loading">
              重新自动排期
            </el-button>
            <el-button
              type="primary"
              @click="handleSubmit"
              :loading="submitting"
              :disabled="loading || submitting || deletedWoIds.length === 0"
            >
              确认提交 ({{ changedCount }})
            </el-button>
          </div>
        </div>
      </template>

      <el-empty v-if="!loading && previewRows.length === 0" description="无需重新排期的工单" />

      <template v-else>
        <el-alert type="info" :closable="false" style="margin-bottom:16px">
          <template #title>
            绿色 = 日期不变；黄色 = 已顺延。排期逻辑与新建WO一致（跳过周末/节假日）。
            &nbsp;·&nbsp;
            <b>🏭 活跃温箱：{{ numActiveChambers > 0 ? numActiveChambers + ' 台' : '未配置（不限）' }}</b>
          </template>
        </el-alert>

        <el-table :data="previewRows" border :row-class-name="rowClass" style="width:100%">
          <el-table-column label="工单 ID" prop="id" width="140" />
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

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const submitting = ref(false)

const deletedWoIds = ref([])
const deletedWoStartDate = ref('')
const affectedWOs = ref([])
const previewRows = ref([])
const projects = ref([])
const chamberList = ref([])

const numActiveChambers = computed(() => chamberList.value.length)

const rescheduleStart = computed(() => {
  if (!deletedWoStartDate.value) return toDateStr(nextWorkday(new Date()))
  return toDateStr(nextWorkday(new Date(deletedWoStartDate.value), true))
})

const hasChanges = computed(() => 
  previewRows.value.some(r => r.start_date !== r.orig_start_date || r.end_date !== r.orig_end_date)
)
const changedCount = computed(() => 
  previewRows.value.filter(r => r.start_date !== r.orig_start_date || r.end_date !== r.orig_end_date).length
)

const runSchedule = async () => {
  if (!affectedWOs.value.length) return
  loading.value = true
  try {
    const woResp = await workOrderAPI.list()
    const allActiveWOs = (woResp.data || [])
      .filter(w => ['Planning', 'In_Progress'].includes(w.status) && w.start_date && w.end_date)

    const affectedIds = new Set(affectedWOs.value.map(w => w.id))
    const deletedIds = new Set(deletedWoIds.value)
    
    const existingWOs = allActiveWOs
      .filter(w => !affectedIds.has(w.id) && !deletedIds.has(w.id))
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
      })
    }

    previewRows.value = updated
  } catch (err) {
    ElMessage.error('排期失败：' + (err.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  const changed = previewRows.value.filter(
    r => r.start_date !== r.orig_start_date || r.end_date !== r.orig_end_date
  )
  // 即使日期无变化，也可能需要提交删除操作
  const confirmMsg = changed.length > 0 
    ? `将删除 ${deletedWoIds.value.length} 个工单，并更新 ${changed.length} 个工单的排期日期，确认提交？`
    : `将删除 ${deletedWoIds.value.length} 个工单，确认提交？`

  try {
    await ElMessageBox.confirm(
      confirmMsg,
      '确认删除并重新排期',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
  } catch { return }

  submitting.value = true
  try {
    await workOrderAPI.deleteAndApply({
      wo_ids: deletedWoIds.value,
      reschedule_data: changed.map(r => ({ wo_id: r.id, start_date: r.start_date, end_date: r.end_date }))
    })
    ElMessage.success(`成功删除工单并重排 ${changed.length} 个工单`)
    router.push('/dashboard')
  } catch (err) {
    ElMessage.error('提交失败：' + (err.response?.data?.detail || err.message || '未知错误'))
  } finally {
    submitting.value = false
  }
}

const rowClass = ({ row }) =>
  (row.start_date !== row.orig_start_date || row.end_date !== row.orig_end_date)
    ? 'row-delayed'
    : 'row-ok'

onMounted(async () => {
  const woId = route.query.wo_id
  const woIds = route.query.wo_ids
  
  const ids = woIds || woId
  if (!ids) {
    ElMessage.warning('未提供工单 ID')
    return
  }
  
  loading.value = true
  try {
    // 仅获取预览信息，不实际删除WO
    const previewResp = await workOrderAPI.deletePreview(ids)
    deletedWoIds.value = previewResp.data.deleted_wo_ids || []
    deletedWoStartDate.value = previewResp.data.earliest_start_date
    affectedWOs.value = previewResp.data.affected || []
    
    // 加载项目和温箱数据
    const [projResp, chamberResp] = await Promise.all([
      projectAPI.list(),
      chamberAPI.list(),
    ])
    
    projects.value = projResp.data ?? []
    chamberList.value = (chamberResp.data ?? []).filter(c => c.status === 'active')

    // 自动执行排期预览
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
