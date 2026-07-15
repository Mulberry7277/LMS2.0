/**
 * 排期算法工具库
 * 供 CreateWorkOrder.vue 和 RescheduleWorkOrders.vue 共用
 */

// 国内法定节假日 2025-2026
export const CN_HOLIDAYS = new Set([
  '2025-01-01',
  '2025-01-28','2025-01-29','2025-01-30','2025-01-31',
  '2025-02-01','2025-02-02','2025-02-03','2025-02-04',
  '2025-04-04','2025-04-05','2025-04-06',
  '2025-05-01','2025-05-02','2025-05-03','2025-05-04','2025-05-05',
  '2025-05-31','2025-06-01','2025-06-02',
  '2025-10-01','2025-10-02','2025-10-03','2025-10-04',
  '2025-10-05','2025-10-06','2025-10-07','2025-10-08',
  '2026-01-01',
  '2026-02-17','2026-02-18','2026-02-19','2026-02-20',
  '2026-02-21','2026-02-22','2026-02-23','2026-02-24',
  '2026-04-05','2026-04-06',
  '2026-05-01','2026-05-02','2026-05-03','2026-05-04','2026-05-05',
  '2026-06-19','2026-06-20','2026-06-21',
  '2026-10-01','2026-10-02','2026-10-03','2026-10-04',
  '2026-10-05','2026-10-06','2026-10-07',
])

export const toDateStr = (d) =>
  (d instanceof Date ? d : new Date(d)).toISOString().split('T')[0]

export const isNonWorkday = (date, skip = true) => {
  if (!skip) return false
  const d = date instanceof Date ? date : new Date(date)
  const day = d.getDay()
  const str = d.toISOString().split('T')[0]
  return day === 0 || day === 6 || CN_HOLIDAYS.has(str)
}

export const nextWorkday = (date, skip = true) => {
  const d = new Date(date)
  while (isNonWorkday(d, skip)) d.setDate(d.getDate() + 1)
  return d
}

/** 默认温箱时长（天）：按项目类型 */
export const getChamberDuration = (project) => {
  const pt = project.project_type || ''
  if (pt.includes('ThinkPad')) return 6
  if (pt.includes('TDT') || pt.includes('AIO') || pt.includes('Tiny')) return 3
  return 3
}

/**
 * 装箱可行性检查（精确算法）
 * 检查是否能将 items 分配到 numBins 个容量为 binCapacity 的箱中。
 * 每个 item 不可拆分，必须完整放入同一个箱中（同一 WO 的所有机器必须在同一温箱）。
 *
 * @param {number[]} items        各 WO 需要的机台数
 * @param {number}   numBins      可用温箱台数
 * @param {number}   binCapacity  每台温箱对该项目的容量上限 (machines_per_chamber)
 * @returns {boolean} 是否可行
 */
export const canPackBins = (items, numBins, binCapacity) => {
  if (items.length === 0) return true
  // 快速检查：任何单个 WO 机台数超过单台温箱容量 → 不可行
  if (items.some(x => x > binCapacity)) return false
  // 快速下界检查：总量超过总容量 → 不可行
  if (items.reduce((a, b) => a + b, 0) > numBins * binCapacity) return false

  // 排序（降序）+ 回溯法，带对称性剪枝
  const sorted = [...items].sort((a, b) => b - a)
  const bins = new Array(numBins).fill(0)

  const backtrack = (idx) => {
    if (idx === sorted.length) return true
    const item = sorted[idx]
    const tried = new Set()            // 相同剩余容量的箱子等价，跳过重复
    for (let i = 0; i < bins.length; i++) {
      if (bins[i] + item > binCapacity) continue
      if (tried.has(bins[i])) continue
      tried.add(bins[i])
      bins[i] += item
      if (backtrack(idx + 1)) return true
      bins[i] -= item
    }
    return false
  }

  return backtrack(0)
}

/** 冲突原因文字 */
export const conflictLabel = (machineFailed, sampleFailed, chamberFailed, projectCode, pnCode) => {
  const parts = []
  if (machineFailed) parts.push(`项目「${projectCode || '?'}」机台资源不足`)
  if (sampleFailed)  parts.push(`PN「${pnCode || '?'}」样品资源不足`)
  if (chamberFailed) parts.push('温箱容量不足')
  if (parts.length === 0) parts.push('资源冲突')
  return parts.join('，')
}

/**
 * 为单个 (PN, Project) 组合找最早可用的开始日期（>= desiredStart）
 *
 * 约束：
 *  1. 机台：同项目并发 WO 机台数之和 ≤ project.machine_count（0=无限）
 *  2. 样品：同 PN 并发 WO 样品数之和 ≤ pnTotalSamples[pnId]（0=无限）
 *  3. 温箱（精确装箱检查）：
 *     - 每台温箱可放该项目 project.machines_per_chamber 台机器（0/null=不限）
 *     - 同一 WO 的所有机器必须在同一台温箱中（exact bin-packing 检查）
 *     - 多个项目可以共享同一台温箱，但各项目独立受 machines_per_chamber 限制
 *     - 温箱测试与常温测试的间隔不超过 2 天：尝试温箱偏移量 0、1、2 天
 *       若任一偏移量可用，则 WO 仍从 startStr 开始，温箱在 startStr+offset 启动
 *
 * scheduledList / existingWOs 中的条目可包含 chamber_start_date 和 chamber_end_date
 * （若缺失则退化为 start_date / end_date）
 *
 * @param {Object} opts
 * @param {number}   opts.pnId
 * @param {Object}   opts.project            含 id, machine_count, project_code, machines_per_chamber
 * @param {number}   opts.machineCount
 * @param {number}   opts.sampleCount
 * @param {number}   opts.testCycle          WO 测试周期（天）
 * @param {number}   opts.chamberDuration    温箱占用时长（天，≤ testCycle）
 * @param {string}   opts.desiredStart       期望开始日 YYYY-MM-DD
 * @param {Array}    opts.scheduledList      当前批次已排程的 WO（临时占用）
 * @param {Array}    opts.existingWOs        已有在库 WO（Pending/In_Progress）
 * @param {number}   opts.numActiveChambers  活跃温箱台数（0=不限）
 * @param {Object}   opts.pnTotalSamples     { [pnId]: number }（0/undefined=不限）
 * @param {string}   opts.pnCode             用于冲突提示
 * @param {boolean}  [opts.skipNonWorkdays]  是否跳过周末/节假日，默认 true
 */
export const scheduleOnePair = ({
  pnId, project, machineCount, sampleCount, testCycle, chamberDuration,
  desiredStart, scheduledList, existingWOs, numActiveChambers = 0,
  pnTotalSamples, pnCode, skipNonWorkdays = true,
}) => {
  const skip = skipNonWorkdays

  // 每台温箱可放本项目的机台数上限；null/0 表示无限
  const machinesPerChamber = project.machines_per_chamber || Infinity

  const desiredWorkday = nextWorkday(new Date(desiredStart), skip)
  let candidate = new Date(desiredWorkday)
  let firstConflictLabel = ''

  // 最大温箱偏移：温箱测试可以在 WO 开始后 0-2 天启动，且不能超出测试周期
  const maxChamberOffset = Math.max(0, Math.min(2, testCycle - chamberDuration))

  for (let attempt = 0; attempt <= 365; attempt++) {
    const startStr = toDateStr(candidate)
    const endDate = new Date(candidate)
    endDate.setDate(endDate.getDate() + testCycle)
    const endStr = toDateStr(endDate)

    const allWOs = [...existingWOs, ...scheduledList]

    // --- 机台约束 ---
    const usedMachines = allWOs
      .filter(w => w.project_id === project.id && w.start_date <= endStr && w.end_date >= startStr)
      .reduce((s, w) => s + (w.machine_count || 0), 0)
    const machineOk = !project.machine_count || (usedMachines + machineCount) <= project.machine_count

    // --- 样品约束 ---
    const totalSamples = (pnTotalSamples && pnTotalSamples[pnId]) || 0
    const usedSamples = allWOs
      .filter(w => w.pn_id === pnId && w.start_date <= endStr && w.end_date >= startStr)
      .reduce((s, w) => s + (w.sample_count || 0), 0)
    const sampleOk = !totalSamples || (usedSamples + sampleCount) <= totalSamples

    // --- 温箱约束：尝试偏移 0 → maxChamberOffset ---
    // 同一 WO 的所有机器必须放在同一台温箱中 → 精确装箱检查
    let chamberOk = false
    let chamberOffset = 0

    if (!numActiveChambers) {
      // 未配置温箱数量 → 不限
      chamberOk = true
      chamberOffset = 0
    } else {
      for (let off = 0; off <= maxChamberOffset; off++) {
        const chStart = new Date(candidate)
        chStart.setDate(chStart.getDate() + off)
        const chEnd = new Date(chStart)
        chEnd.setDate(chEnd.getDate() + chamberDuration)
        const chStartStr = toDateStr(chStart)
        const chEndStr = toDateStr(chEnd)

        // 收集该温箱时段内所有项目 WO 的标准化容量（万分比）
        const overlappingItems = allWOs
          .filter(w => {
            const wcs = w.chamber_start_date || w.start_date
            const wce = w.chamber_end_date || w.end_date
            return wcs < chEndStr && wce > chStartStr
          })
          .map(w => {
            const mpc = w.machines_per_chamber || Infinity;
            if (mpc === Infinity || mpc === 0) return 0;
            return Math.ceil(((w.machine_count || 0) / mpc) * 10000);
          })
          .filter(c => c > 0)

        // 加入当前 WO，检查是否能装入 numActiveChambers 台温箱
        // 温箱标准化容量 = 10000
        const currentItemSize = (machinesPerChamber === Infinity || machinesPerChamber === 0) 
          ? 0 : Math.ceil((machineCount / machinesPerChamber) * 10000);
        
        const allItems = currentItemSize > 0 ? [...overlappingItems, currentItemSize] : overlappingItems;
        if (canPackBins(allItems, numActiveChambers, 10000)) {
          chamberOk = true
          chamberOffset = off
          break
        }
      }
    }

    if (machineOk && sampleOk && chamberOk) {
      // 计算温箱窗口
      const chStartDate = new Date(candidate)
      if (chamberOffset > 0) chStartDate.setDate(chStartDate.getDate() + chamberOffset)
      const chEndDate = new Date(chStartDate)
      chEndDate.setDate(chEndDate.getDate() + chamberDuration)

      const delayed = startStr > toDateStr(desiredWorkday)
      return {
        start_date: startStr,
        end_date: endStr,
        chamber_start_date: toDateStr(chStartDate),
        chamber_end_date: toDateStr(chEndDate),
        delayed,
        schedule_note: delayed
          ? `⚠ ${firstConflictLabel}，已顺延至 ${startStr}`
          : '✓ 资源充足，按期开始',
      }
    }

    if (attempt === 0) {
      firstConflictLabel = conflictLabel(!machineOk, !sampleOk, !chamberOk, project.project_code, pnCode)
    }

    // 跳到最早的冲突释放日次日
    // 温箱冲突：考虑整个偏移窗口 [start, start + maxOffset + chamberDuration]
    const chWindowEnd = new Date(candidate)
    chWindowEnd.setDate(chWindowEnd.getDate() + maxChamberOffset + chamberDuration)
    const chWindowEndStr = toDateStr(chWindowEnd)

    const conflicting = allWOs.filter(w => {
      const wcs = w.chamber_start_date || w.start_date
      const wce = w.chamber_end_date || w.end_date
      const mc = !machineOk && w.project_id === project.id && w.start_date <= endStr && w.end_date >= startStr
      const sc = !sampleOk && w.pn_id === pnId && w.start_date <= endStr && w.end_date >= startStr
      const cc = !chamberOk && wcs < chWindowEndStr && wce > startStr
      return mc || sc || cc
    })

    if (conflicting.length > 0) {
      const earliestEnd = conflicting.reduce((min, w) => {
        const wce = w.chamber_end_date || w.end_date
        const causesMachineOrSample =
          (!machineOk && w.project_id === project.id && w.start_date <= endStr && w.end_date >= startStr) ||
          (!sampleOk && w.pn_id === pnId && w.start_date <= endStr && w.end_date >= startStr)
        // 机台/样品冲突：等整个 WO 结束；温箱冲突：等温箱释放
        const releaseDate = causesMachineOrSample ? w.end_date : wce
        return releaseDate < min ? releaseDate : min
      }, '9999-12-31')
      candidate = nextWorkday(new Date(new Date(earliestEnd).getTime() + 86400000), skip)
    } else {
      candidate = nextWorkday(new Date(candidate.getTime() + 86400000), skip)
    }
  }

  // 365 天兜底
  const fb = nextWorkday(new Date(desiredStart), skip)
  const fbEnd = new Date(fb)
  fbEnd.setDate(fbEnd.getDate() + testCycle)
  const fbChEnd = new Date(fb)
  fbChEnd.setDate(fbChEnd.getDate() + chamberDuration)
  return {
    start_date: toDateStr(fb),
    end_date: toDateStr(fbEnd),
    chamber_start_date: toDateStr(fb),
    chamber_end_date: toDateStr(fbChEnd),
    delayed: true,
    schedule_note: `⚠ ${firstConflictLabel || '资源长期紧张'}，365天内未找到空闲，请手动调整`,
  }
}
