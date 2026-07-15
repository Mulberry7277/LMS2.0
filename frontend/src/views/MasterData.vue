<template>
  <div class="master-data">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="内存PN" name="pn">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>内存PN管理</span>
              <div class="header-buttons">
                <el-input
                  v-model="searchQuery"
                  placeholder="搜索PN、FRU、内存类型等"
                  clearable
                  style="width: 300px; margin-right: 10px"
                  @keyup.enter="fetchProductPNs"
                >
                  <template #append>
                    <el-button @click="fetchProductPNs">
                      <el-icon><Search /></el-icon>
                    </el-button>
                  </template>
                </el-input>
                <el-upload
                  style="display: inline-block;"
                  action=""
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  accept=".xlsx,.xls"
                  :show-file-list="false"
                >
                  <el-button type="warning">
                    <el-icon><Upload /></el-icon>
                    从 Excel导入
                  </el-button>
                </el-upload>
                <el-button type="success" :loading="exportPNLoading" @click="exportPNs">
                  <el-icon><Download /></el-icon>
                  导出 Excel
                </el-button>
                <el-button type="danger" @click="handleBatchDelete" :disabled="selectedRows.length === 0">
                  <el-icon><Delete /></el-icon>
                  批量删除 ({{ selectedRows.length }})
                </el-button>
                <el-button type="primary" @click="showPNDialog = true">
                  <el-icon><Plus /></el-icon>
                  添加PN
                </el-button>
              </div>
            </div>
          </template>
          
          <el-table :data="productPNs" stripe size="small" :header-cell-style="{ background: '#f5f7fa', color: '#606266' }" border @selection-change="handleSelectionChange">
            <el-table-column type="selection" width="55" />
            <el-table-column prop="id" label="ID" width="80" resizable />
            <el-table-column prop="pn_code" label="Lenovo PN" width="120" resizable>
              <template #default="{ row }">
                <el-button link type="primary" @click="editPN(row)">
                  {{ row.pn_code }}
                </el-button>
              </template>
            </el-table-column>
            <el-table-column prop="fru" label="FRU" width="100" resizable />
            <el-table-column prop="memory_type" label="Memory Type" width="120" resizable />
            <el-table-column prop="capacity" label="Capacity" width="100" resizable />
            <el-table-column prop="generation" label="Generation" width="100" resizable />
            <el-table-column prop="frequency" label="Frequency" width="100" resizable />
            <el-table-column prop="supplier" label="Supplier" width="150" resizable />
            <el-table-column prop="supplier_part_number" label="Supplier Part Number" width="150" resizable />
            <el-table-column prop="die_wafer_tech_package" label="Die/Wafer Tech/Package" width="200" resizable />
          </el-table>
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="total"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
              :background="true"
              :small="true"
            />
          </div>
        </el-card>
      </el-tab-pane>
      
      <el-tab-pane label="项目" name="project">
        <!-- Project List View -->
        <el-card v-if="!isProjectFormVisible">
          <template #header>
            <div class="card-header">
                <span>项目管理</span>
                <div class="header-buttons">
                  <el-select v-model="projectTypeFilter" placeholder="项目类型" style="width: 150px; margin-right: 10px;" clearable @change="handleProjectTypeFilter">
                    <el-option label="全部" value="" />
                    <el-option label="ThinkPad" value="ThinkPad" />
                    <el-option label="TDT" value="TDT" />
                    <el-option label="AIO" value="AIO" />
                    <el-option label="Tiny" value="Tiny" />
                  </el-select>
                  <el-upload
                    style="display: inline-block;"
                    action=""
                    :auto-upload="false"
                    :on-change="handleProjectFileChange"
                    accept=".xlsx,.xls"
                    :show-file-list="false"
                  >
                    <el-button type="warning">
                      <el-icon><Upload /></el-icon>
                      从 Excel导入
                    </el-button>
                  </el-upload>
                  <el-button type="success" :loading="exportProjectLoading" @click="exportProjects">
                    <el-icon><Download /></el-icon>
                    导出 Excel
                  </el-button>
                  <el-button type="danger" @click="handleBatchDeleteProjects" :disabled="selectedProjects.length === 0" class="batch-delete-btn">
                    <el-icon><Delete /></el-icon>
                    批量删除 ({{ selectedProjects.length }})
                  </el-button>
                  <el-button type="primary" @click="addNewProject">
                    <el-icon><Plus /></el-icon>
                    添加项目
                  </el-button>
                </div>
              </div>
          </template>
          
          <el-table :data="paginatedProjects" stripe size="small" :header-cell-style="{ background: '#f5f7fa', color: '#606266' }" border @selection-change="handleProjectSelectionChange">
            <el-table-column type="selection" width="55" />
            <el-table-column prop="id" label="ID" width="80" resizable />
            <el-table-column prop="proj_id" label="Project ID" width="100" resizable />
            <el-table-column prop="project_year" label="Year" width="80" resizable />
            <el-table-column prop="project_type" label="Project Type" width="100" resizable>
              <template #default="{ row }">
                <el-tag v-if="row.project_type" :type="getProjectTypeTagType(row.project_type)">{{ row.project_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="project_code" label="Project Code" width="150" resizable>
              <template #default="{ row }">
                <el-link type="primary" @click="viewProject(row)">{{ row.project_code || 'Unnamed' }}</el-link>
              </template>
            </el-table-column>
            <el-table-column prop="platform_name" label="Platform" width="150" resizable />
            <el-table-column prop="supported_memory_types" label="Supported Memory Types" width="150" resizable />
            <el-table-column prop="memory_slots" label="Memory Slots" width="100" resizable />
            <el-table-column prop="machine_count" label="Machine Count" width="100" resizable />
            <el-table-column prop="owner_name" label="Owner" width="120" resizable />
            <el-table-column prop="created_at" label="创建时间" width="140" resizable />
            <el-table-column prop="project_status" label="Project Status" width="100" resizable>
              <template #default="{ row }">
                <el-tag :type="row.project_status === 'Active' ? 'success' : 'info'">{{ row.project_status || 'Active' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Actions" width="170" align="center" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewProject(row)">编辑</el-button>
                <el-divider direction="vertical" />
                <el-button type="success" link size="small" @click="cloneProjectFromList(row)">复制</el-button>
                <el-divider direction="vertical" />
                <el-button type="danger" link size="small" @click="quickDeleteProject(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="projectCurrentPage"
              v-model:page-size="projectPageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="filteredProjects.length"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleProjectSizeChange"
              @current-change="handleProjectCurrentChange"
              :background="true"
              :small="true"
            />
          </div>
        </el-card>

        <!-- Project Form View (On-Page) -->
        <el-card v-else class="project-form-card">
          <template #header>
            <div class="card-header">
              <div class="header-left" style="display: flex; align-items: center;">
                <el-button circle @click="cancelProjectEdit" style="margin-right: 12px">
                  <el-icon><ArrowLeft /></el-icon>
                </el-button>
                <span class="header-title" style="font-weight: bold; font-size: 16px;">{{ projectForm.id ? '编辑项目: ' + projectForm.project_code : '添加新项目' }}</span>
              </div>
              <div class="header-buttons">
                <el-button type="danger" plain v-if="projectForm.id" @click="deleteProjectOnPage">删除项目</el-button>
                <el-button type="success" plain v-if="projectForm.id" @click="cloneCurrentProject">
                  <el-icon><CopyDocument /></el-icon>&nbsp;复制项目
                </el-button>
                <el-button @click="cancelProjectEdit">取消</el-button>
                <el-button type="primary" @click="saveProjectOnPage">{{ projectForm.id ? '保存修改' : '立即创建' }}</el-button>
              </div>
            </div>
          </template>

          <el-form :model="projectForm" :rules="projectRules" ref="projectFormRef" label-width="140px" class="project-onpage-form">
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="Project Code" prop="project_code">
                  <el-input v-model="projectForm.project_code" placeholder="请输入项目代号" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="Project ID" prop="proj_id">
                  <div style="display: flex; gap: 8px; width: 100%;">
                    <el-input v-model="projectForm.proj_id" placeholder="1-5位" maxlength="5" style="flex: 1;" />
                    <el-button @click="autoGenProjId" :loading="genProjIdLoading">自动生成</el-button>
                  </div>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="Project Year" prop="project_year">
                  <el-select v-model="projectForm.project_year" placeholder="请选择年份" style="width: 100%" clearable>
                    <el-option v-for="y in projectYearOptions" :key="y" :label="String(y)" :value="y" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="Project Type" prop="project_type">
                  <el-select v-model="projectForm.project_type" placeholder="请选择项目类型" style="width: 100%">
                    <el-option label="ThinkPad" value="ThinkPad" />
                    <el-option label="TDT" value="TDT" />
                    <el-option label="AIO" value="AIO" />
                    <el-option label="Tiny" value="Tiny" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="Platform" prop="platform_name">
                  <el-input v-model="projectForm.platform_name" placeholder="请输入平台名称" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="Project Status" prop="project_status">
                  <el-select v-model="projectForm.project_status" placeholder="请选择项目状态" style="width: 100%">
                    <el-option label="Active" value="Active" />
                    <el-option label="Inactive" value="Inactive" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="Memory Slots" prop="memory_slots">
                  <el-input-number v-model="projectForm.memory_slots" :min="1" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="Machine Count" prop="machine_count">
                  <el-input-number v-model="projectForm.machine_count" :min="1" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item prop="test_cycle_days">
                  <template #label>
                    <div style="display: inline-flex; align-items: center;">
                      测试周期 (天)
                      <el-tooltip content="默认为空按类型自动取值" placement="top">
                        <el-icon style="cursor:pointer;color:#909399;margin-left:4px;"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                  </template>
                  <el-input-number v-model="projectForm.test_cycle_days" :min="1" :max="365" style="width: 100%" placeholder="留空=按类型" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item prop="machines_per_chamber">
                  <template #label>
                    <div style="display: inline-flex; align-items: center;">
                      每温箱台数
                      <el-tooltip content="该项目每台温箱可同时容纳的机器台数" placement="top">
                        <el-icon style="cursor:pointer;color:#909399;margin-left:4px;"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </div>
                  </template>
                  <el-input-number v-model="projectForm.machines_per_chamber" :min="1" style="width: 100%" placeholder="留空=不限" />
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="Owner" prop="owner_name">
                  <el-input v-model="projectForm.owner_name" placeholder="请输入负责人" />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="创建时间">
                  <el-input
                    :value="projectForm.id ? (projectForm.created_at || 'N/A') : '保存后自动填入'"
                    disabled
                    style="color: #909399;"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :span="24">
                <el-form-item label="Supported Memory Types" prop="supported_memory_types">
                  <el-input v-model="projectForm.supported_memory_types" placeholder="请输入支持内存类型，多个用逗号分隔" />
                </el-form-item>
              </el-col>
            </el-row>

            <el-divider content-position="left">
              <span style="font-weight: 600;">测试机台管理</span>
            </el-divider>

            <!-- Toolbar: 批量添加 + 添加单行 -->
            <div style="margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; gap: 8px;">
              <span style="font-size: 13px; color: #909399;">
                共 <b>{{ projectForm.product_models.length }}</b> 台  ·  每行代表一台测试机台；支持复制行、批量添加
              </span>
              <div style="display: flex; align-items: center; gap: 8px;">
                <el-input-number
                  v-model="batchAddCount"
                  :min="1" :max="50" :step="1"
                  controls-position="right"
                  size="small"
                  style="width: 100px;"
                />
                <el-button size="small" @click="batchAddMachines">
                  <el-icon><Plus /></el-icon>批量添加
                </el-button>
                <el-button type="primary" size="small" @click="addProductModelToFormOnPage">
                  <el-icon><Plus /></el-icon>添加一行
                </el-button>
              </div>
            </div>

            <!-- Keyboard shortcut hint -->
            <div style="margin-bottom: 8px; font-size: 12px; color: #c0c4cc;">
              💡 提示：在 BIOS Version 列按 <kbd style="padding:1px 4px;border:1px solid #ddd;border-radius:3px;">Tab</kbd> 或 <kbd style="padding:1px 4px;border:1px solid #ddd;border-radius:3px;">Enter</kbd> 自动跳到下一行；点击 <b>复制</b> 可克隆当前行并继续修改差异项
            </div>

            <el-table
              :data="projectForm.product_models"
              border size="small" stripe style="width: 100%"
              :row-class-name="machineRowClass"
            >
              <el-table-column label="#" type="index" width="46" align="center" />
              <el-table-column label="Machine SN" min-width="130">
                <template #default="{ row }">
                  <el-input
                    v-model="row.product_code" size="small" placeholder="如: SN001"
                    @keydown.tab.prevent="focusNextCell($event, 'product_name')"
                  />
                </template>
              </el-table-column>
              <el-table-column label="Product Name" min-width="160">
                <template #default="{ row }">
                  <el-input
                    v-model="row.product_name" size="small" placeholder="如: ThinkPad T14 Gen3"
                    @keydown.tab.prevent="focusNextCell($event, 'platform_name')"
                  />
                </template>
              </el-table-column>
              <el-table-column label="Platform" min-width="130">
                <template #default="{ row }">
                  <el-input
                    v-model="row.platform_name" size="small" placeholder="如: Intel ADL"
                    @keydown.tab.prevent="focusNextCell($event, 'cpu_model')"
                  />
                </template>
              </el-table-column>
              <el-table-column label="CPU Model" min-width="140">
                <template #default="{ row }">
                  <el-input
                    v-model="row.cpu_model" size="small" placeholder="如: i7-1260P"
                    @keydown.tab.prevent="focusNextCell($event, 'bios_version')"
                  />
                </template>
              </el-table-column>
              <el-table-column label="BIOS Version" min-width="130">
                <template #default="{ row, $index }">
                  <el-input
                    v-model="row.bios_version" size="small" placeholder="如: N40ET58W"
                    @keydown.enter="addProductModelToFormOnPage"
                    @keydown.tab.prevent="addProductModelToFormOnPage"
                  />
                </template>
              </el-table-column>
              <el-table-column label="Actions" width="110" align="center" fixed="right">
                <template #default="{ row, $index }">
                  <el-button type="success" link size="small" @click="copyMachineRow($index)">复制</el-button>
                  <el-divider direction="vertical" />
                  <el-button type="danger" link size="small" @click="removeProductModelFromFormOnPage($index)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <div v-if="projectForm.product_models.length === 0" style="text-align: center; padding: 20px; color: #c0c4cc; font-size: 13px;">
              暂无测试机台，点击右上角“添加一行”或“批量添加”开始录入
            </div>

            <div style="margin-top: 32px; text-align: right; padding-right: 20px;">
              <el-button size="large" @click="cancelProjectEdit" style="width: 120px;">取消</el-button>
              <el-button type="primary" size="large" @click="saveProjectOnPage" style="width: 120px; margin-left: 20px;">
                {{ projectForm.id ? '保存所有更改' : '创建项目' }}
              </el-button>
            </div>
          </el-form>
        </el-card>
      </el-tab-pane>
      
      <el-tab-pane label="温箱" name="chamber">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>温箱管理</span>
              <div class="header-buttons">
                <el-button type="success" :loading="exportChamberLoading" @click="exportChambers">
                  <el-icon><Download /></el-icon>
                  导出 Excel
                </el-button>
                <el-button type="primary" @click="showChamberDialog = true">
                  <el-icon><Plus /></el-icon>
                  添加温箱
                </el-button>
              </div>
            </div>
          </template>
          
          <el-table :data="chambers" stripe>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'active' ? 'success' : 'info'">
                  {{ row.status === 'active' ? '活跃' : '停用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="140" align="center" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="openEditChamber(row)">编辑</el-button>
                <el-divider direction="vertical" />
                <el-button type="danger" link size="small" @click="deleteChamber(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>
    
    <el-dialog v-model="showPNDialog" title="添加内存PN" width="600px" @closed="resetPNForm">
      <el-form :model="pnForm" :rules="pnRules" ref="pnFormRef" label-width="120px">
        <!-- 从已有PN复制 -->
        <el-form-item label="复制自">
          <el-select
            v-model="copyFromPNId"
            placeholder="选择一个PN一键填充字段..."
            filterable
            clearable
            style="width: 100%"
            @change="handleCopyFromPN"
          >
            <el-option
              v-for="pn in productPNs"
              :key="pn.id"
              :label="`${pn.pn_code}${pn.memory_type ? ' · ' + pn.memory_type : ''}${pn.capacity ? ' ' + pn.capacity : ''}`"
              :value="pn.id"
            />
          </el-select>
          <div style="font-size: 12px; color: #909399; margin-top: 4px;">选择后将自动填充除 Lenovo PN 以外的所有字段，您可以在此基础上继续修改</div>
        </el-form-item>
        <el-divider style="margin: 8px 0 16px" />
        <el-form-item label="Lenovo PN" prop="pn_code">
          <el-input v-model="pnForm.pn_code" placeholder="请输入PN代码" />
        </el-form-item>
        <el-form-item label="FRU" prop="fru">
          <el-input v-model="pnForm.fru" placeholder="请输入FRU" />
        </el-form-item>
        <el-form-item label="Memory Type" prop="memory_type">
          <el-input v-model="pnForm.memory_type" placeholder="请输入内存类型" />
        </el-form-item>
        <el-form-item label="Capacity" prop="capacity">
          <el-input v-model="pnForm.capacity" placeholder="请输入容量" />
        </el-form-item>
        <el-form-item label="Generation" prop="generation">
          <el-input v-model="pnForm.generation" placeholder="请输入代次" />
        </el-form-item>
        <el-form-item label="Frequency" prop="frequency">
          <el-input v-model="pnForm.frequency" placeholder="请输入频率" />
        </el-form-item>
        <el-form-item label="Supplier" prop="supplier">
          <el-select v-model="pnForm.supplier" placeholder="请选择供应商" style="width: 100%">
            <el-option
              v-for="option in supplierOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Supplier Part Number" prop="supplier_part_number">
          <el-input v-model="pnForm.supplier_part_number" placeholder="请输入供应商料号" />
        </el-form-item>
        <el-form-item label="Die/Wafer Tech/Package" prop="die_wafer_tech_package">
          <el-input v-model="pnForm.die_wafer_tech_package" placeholder="请输入Die/Wafer Tech/Package" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showPNDialog = false">取消</el-button>
        <el-button type="primary" @click="createPN">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showEditDialog" title="编辑内存PN" width="600px">
      <el-form :model="pnForm" :rules="pnRules" ref="pnFormRef" label-width="120px">
        <el-form-item label="Lenovo PN" prop="pn_code">
          <el-input v-model="pnForm.pn_code" placeholder="请输入PN代码" />
        </el-form-item>
        <el-form-item label="FRU" prop="fru">
          <el-input v-model="pnForm.fru" placeholder="请输入FRU" />
        </el-form-item>
        <el-form-item label="Memory Type" prop="memory_type">
          <el-input v-model="pnForm.memory_type" placeholder="请输入内存类型" />
        </el-form-item>
        <el-form-item label="Capacity" prop="capacity">
          <el-input v-model="pnForm.capacity" placeholder="请输入容量" />
        </el-form-item>
        <el-form-item label="Generation" prop="generation">
          <el-input v-model="pnForm.generation" placeholder="请输入代次" />
        </el-form-item>
        <el-form-item label="Frequency" prop="frequency">
          <el-input v-model="pnForm.frequency" placeholder="请输入频率" />
        </el-form-item>
        <el-form-item label="Supplier" prop="supplier">
          <el-select v-model="pnForm.supplier" placeholder="请选择供应商" style="width: 100%">
            <el-option
              v-for="option in supplierOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Supplier Part Number" prop="supplier_part_number">
          <el-input v-model="pnForm.supplier_part_number" placeholder="请输入供应商料号" />
        </el-form-item>
        <el-form-item label="Die/Wafer Tech/Package" prop="die_wafer_tech_package">
          <el-input v-model="pnForm.die_wafer_tech_package" placeholder="请输入Die/Wafer Tech/Package" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="danger" @click="deletePNFromDialog">删除</el-button>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="updatePN">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加温箱 Dialog -->
    <el-dialog v-model="showChamberDialog" title="添加温箱" width="420px" @closed="resetChamberForm">
      <el-form :model="chamberForm" :rules="chamberRules" ref="chamberFormRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="chamberForm.name" placeholder="例：Chamber-01" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="chamberForm.status" style="width:100%">
            <el-option label="活跃" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showChamberDialog = false">取消</el-button>
        <el-button type="primary" @click="createChamber">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑温箱 Dialog -->
    <el-dialog v-model="showEditChamberDialog" title="编辑温箱" width="420px">
      <el-form :model="editChamberForm" :rules="chamberRules" ref="editChamberFormRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="editChamberForm.name" placeholder="例：Chamber-01" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="editChamberForm.status" style="width:100%">
            <el-option label="活跃" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditChamberDialog = false">取消</el-button>
        <el-button type="primary" @click="updateChamber">保存</el-button>
      </template>
    </el-dialog>

  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, ElLoading } from 'element-plus'
import { productPNAPI, projectAPI, chamberAPI } from '@/api/modules'
import * as XLSX from 'xlsx'

const router = useRouter()
const activeTab = ref('pn')
const productPNs = ref([])
const projects = ref([])
const chambers = ref([])
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const selectedRows = ref([])
const exportPNLoading = ref(false)
const exportProjectLoading = ref(false)
const exportChamberLoading = ref(false)

const showPNDialog = ref(false)
const showEditDialog = ref(false)
const pnFormRef = ref(null)
const copyFromPNId = ref(null)

const resetPNForm = () => {
  pnForm.value = { id: null, pn_code: '', fru: '', memory_type: '', capacity: '', generation: '', frequency: '', name: '', supplier: '', supplier_part_number: '', die_wafer_tech_package: '' }
  copyFromPNId.value = null
}

const handleCopyFromPN = (pnId) => {
  if (!pnId) return
  const source = productPNs.value.find(p => p.id === pnId)
  if (!source) return
  const currentCode = pnForm.value.pn_code
  pnForm.value = {
    ...pnForm.value,
    pn_code: currentCode, // 保持用户已输入的PN代码
    fru: source.fru || '',
    memory_type: source.memory_type || '',
    capacity: source.capacity || '',
    generation: source.generation || '',
    frequency: source.frequency || '',
    supplier: source.supplier || '',
    supplier_part_number: source.supplier_part_number || '',
    die_wafer_tech_package: source.die_wafer_tech_package || '',
  }
  ElMessage.success(`已从「${source.pn_code}」复制字段，请继续填入 Lenovo PN 代码`)
}
const pnForm = ref({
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

const pnRules = {
  pn_code: [{ required: true, message: '请输入PN代码', trigger: 'blur' }]
}

const isProjectFormVisible = ref(false)
const projectFormRef = ref(null)
const projectForm = ref({
  id: null,
  project_code: '',
  project_type: '',
  project_status: 'Active',
  platform_name: '',
  supported_memory_types: '',
  memory_slots: null,
  machine_count: null,
  test_cycle_days: null,
  machines_per_chamber: null,
  owner_name: '',
  project_year: null,
  proj_id: '',
  created_at: null,
  product_models: []
})

const currentYear = new Date().getFullYear()
const projectYearOptions = Array.from({ length: 16 }, (_, i) => currentYear - 5 + i) // 5 years back to 10 years forward
const genProjIdLoading = ref(false)
const projectRules = {
  project_code: [{ required: true, message: '请输入项目代号', trigger: 'blur' }]
}

const projectCurrentPage = ref(1)
const projectPageSize = ref(20)
const selectedProjects = ref([])
const projectTypeFilter = ref('')



const filteredProjects = computed(() => {
  if (!projectTypeFilter.value) {
    return projects.value
  }
  return projects.value.filter(p => p.project_type === projectTypeFilter.value)
})

const paginatedProjects = computed(() => {
  const start = (projectCurrentPage.value - 1) * projectPageSize.value
  const end = start + projectPageSize.value
  return filteredProjects.value.slice(start, end)
})

const showChamberDialog = ref(false)
const chamberFormRef = ref(null)
const chamberForm = ref({ name: '', status: 'active' })

const showEditChamberDialog = ref(false)
const editChamberFormRef = ref(null)
const editChamberForm = ref({ id: null, name: '', status: 'active' })

const chamberRules = {
  name: [{ required: true, message: '请输入温箱名称', trigger: 'blur' }]
}

const resetChamberForm = () => {
  chamberForm.value = { name: '', status: 'active' }
}

const fetchProductPNs = async () => {
  try {
    const skip = (currentPage.value - 1) * pageSize.value
    const response = await productPNAPI.list({ 
      search: searchQuery.value,
      skip: skip,
      limit: pageSize.value
    })
    console.log('Full Response:', response)
    console.log('Response Data:', response.data)
    
    if (response.data) {
      if (response.data.data) {
        productPNs.value = response.data.data
        total.value = response.data.total
        console.log('ProductPNs:', productPNs.value.length)
        console.log('Total:', total.value)
      } else {
        productPNs.value = response.data
        total.value = response.data.length
        console.log('ProductPNs (direct):', productPNs.value.length)
        console.log('Total (direct):', total.value)
      }
    } else {
      console.error('No response data')
    }
  } catch (error) {
    console.error('Failed to fetch product PNs:', error)
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1
  fetchProductPNs()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchProductPNs()
}

const handleProjectSelectionChange = (selection) => {
  selectedProjects.value = selection
}

const handleProjectSizeChange = (val) => {
  projectPageSize.value = val
  projectCurrentPage.value = 1
}

const handleProjectCurrentChange = (val) => {
  projectCurrentPage.value = val
}

const handleProjectTypeFilter = (val) => {
  projectTypeFilter.value = val
  projectCurrentPage.value = 1
}

const getProjectTypeTagType = (type) => {
  const types = {
    ThinkPad: 'primary',
    TDT: 'success',
    AIO: 'warning',
    Tiny: 'danger'
  }
  return types[type] || 'info'
}

const addNewProject = () => {
  projectForm.value = {
    id: null,
    project_code: '',
    project_type: '',
    project_status: 'Active',
    platform_name: '',
    supported_memory_types: '',
    memory_slots: null,
    machine_count: null,
    test_cycle_days: null,
    machines_per_chamber: null,
    owner_name: '',
    project_year: null,
    proj_id: '',
    created_at: null,
    product_models: []
  }
  isProjectFormVisible.value = true
}

const viewProject = (row) => {
  projectForm.value = JSON.parse(JSON.stringify(row))
  if (!projectForm.value.product_models) {
    projectForm.value.product_models = []
  }
  isProjectFormVisible.value = true
}

const autoGenProjId = async () => {
  genProjIdLoading.value = true
  try {
    const res = await projectAPI.generateProjId()
    projectForm.value.proj_id = res.data.proj_id
  } catch (e) {
    ElMessage.error('生成 Project ID 失败：' + (e.response?.data?.detail || e.message))
  } finally {
    genProjIdLoading.value = false
  }
}

const cancelProjectEdit = () => {
  isProjectFormVisible.value = false
}

const addProductModelToFormOnPage = () => {
  projectForm.value.product_models.push({
    product_code: '',
    product_name: '',
    platform_name: '',
    cpu_model: '',
    bios_version: ''
  })
}

const removeProductModelFromFormOnPage = (index) => {
  projectForm.value.product_models.splice(index, 1)
}

const saveProjectOnPage = async () => {
  if (!projectFormRef.value) return
  
  await projectFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (projectForm.value.id) {
          await projectAPI.update(projectForm.value.id, projectForm.value)
          ElMessage.success('项目更新成功')
        } else {
          await projectAPI.create(projectForm.value)
          ElMessage.success('项目创建成功')
        }
        isProjectFormVisible.value = false
        fetchProjects()
      } catch (error) {
        console.error('Failed to save project:', error)
        ElMessage.error(`保存失败：${error.response?.data?.detail || '未知错误'}`)
      }
    }
  })
}

const deleteProjectOnPage = async () => {
  if (!projectForm.value.id) return
  
  try {
    const usageResponse = await projectAPI.getUsage(projectForm.value.id)
    const usageData = usageResponse.data
    
    if (usageData.is_used) {
      const workOrderList = usageData.work_orders.map(wo => 
        `<li style="margin: 5px 0;">WO ID: <strong>${wo.id}</strong> (Status: ${wo.status})</li>`
      ).join('')
      
      const message = `
        <div style="text-align: left;">
          <p style="margin-bottom: 10px;">This project is used by <strong>${usageData.work_order_count}</strong> work order(s) and cannot be deleted.</p>
          <ul style="margin: 10px 0; padding-left: 20px;">${workOrderList}</ul>
          <p style="margin-top: 10px;">Please modify or delete those work orders first.</p>
        </div>
      `
      
      ElMessageBox.alert(message, 'Cannot 删除项目', {
        confirmButtonText: '我知道了',
        dangerouslyUseHTMLString: true,
        type: 'warning'
      })
      return
    }
    
    await ElMessageBox.confirm(
      `Are you sure you want to delete project "${projectForm.value.project_code}"? This cannot be undone.`,
      '确认删除',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    await projectAPI.delete(projectForm.value.id)
    ElMessage.success('项目删除成功')
    isProjectFormVisible.value = false
    fetchProjects()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete project:', error)
    }
  }
}



// ===== 测试机台 Batch Add行数 =====
const batchAddCount = ref(5)

// ===== 项目列表: 快捷删除 =====
const quickDeleteProject = async (row) => {
  try {
    const usageResponse = await projectAPI.getUsage(row.id)
    if (usageResponse.data.is_used) {
      ElMessage.warning(`Project "${row.project_code}" is used by ${usageResponse.data.work_order_count} work order(s) and cannot be deleted`)
      return
    }
    await ElMessageBox.confirm(
      `Are you sure you want to delete project "${row.project_code}"? This cannot be undone.`,
      '确认删除',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    await projectAPI.delete(row.id)
    ElMessage.success('项目已删除')
    fetchProjects()
  } catch (err) {
    if (err !== 'cancel') ElMessage.error(`Delete failed: ${err.response?.data?.detail || err.message || '未知错误'}`)
  }
}

// ===== 项目列表: 复制项目（从列表） =====
const cloneProjectFromList = async (row) => {
  try {
    await ElMessageBox.confirm(
      `Clone project "${row.project_code}" and all its machine records?`,
      '复制项目',
      { confirmButtonText: '确认复制', cancelButtonText: '取消', type: 'info' }
    )
    const res = await projectAPI.clone(row.id)
    ElMessage.success(`Clone successful. New project code: ${res.data.project_code}`)
    fetchProjects()
  } catch (err) {
    if (err !== 'cancel') ElMessage.error(`Clone failed: ${err.response?.data?.detail || err.message || '未知错误'}`)
  }
}

// ===== 项目表单: 复制当前正在编辑的项目 =====
const cloneCurrentProject = async () => {
  if (!projectForm.value.id) return
  try {
    await ElMessageBox.confirm(
      `Clone project "${projectForm.value.project_code}" and all its machine records?`,
      '复制项目',
      { confirmButtonText: '确认复制', cancelButtonText: '取消', type: 'info' }
    )
    const res = await projectAPI.clone(projectForm.value.id)
    ElMessage.success(`Clone successful. New project code: ${res.data.project_code}. Opened new project.`)
    fetchProjects()
    // 打开新复制出的项目
    projectForm.value = JSON.parse(JSON.stringify(res.data))
    if (!projectForm.value.product_models) projectForm.value.product_models = []
    isProjectFormVisible.value = true
  } catch (err) {
    if (err !== 'cancel') ElMessage.error(`Clone failed: ${err.response?.data?.detail || err.message || '未知错误'}`)
  }
}

// ===== 测试机台: Batch Add N 行 =====
const batchAddMachines = () => {
  const count = batchAddCount.value || 1
  for (let i = 0; i < count; i++) {
    projectForm.value.product_models.push({
      product_code: '',
      product_name: '',
      platform_name: '',
      cpu_model: '',
      bios_version: ''
    })
  }
}

// ===== 测试机台: 复制某一行 =====
const copyMachineRow = (index) => {
  const src = projectForm.value.product_models[index]
  const copy = {
    product_code: src.product_code ? src.product_code + '_copy' : '',
    product_name: src.product_name || '',
    platform_name: src.platform_name || '',
    cpu_model: src.cpu_model || '',
    bios_version: src.bios_version || ''
  }
  projectForm.value.product_models.splice(index + 1, 0, copy)
}

// ===== 测试机台: 行样式（偶数行高亮便于区分） =====
const machineRowClass = ({ rowIndex }) => {
  return rowIndex % 2 === 0 ? 'machine-row-even' : ''
}

// ===== 测试机台: 键盘 Tab 跳下一列（预留，模板内已内联处理） =====
const focusNextCell = (event, nextField) => {
  // 当前实现：由各列的 @keydown.tab 直接控制焦点流，此函数作为备用扩展点
}

const handleBatchDeleteProjects = async () => {
  if (selectedProjects.value.length === 0) {
    ElMessage.warning('请至少选择一个项目')
    return
  }
  
  try {
    // 检查项目是否被工单使用
    const projectsToDelete = []
    const usedProjects = []
    const notFoundProjects = []
    
    for (const project of selectedProjects.value) {
      try {
        const usageResponse = await projectAPI.getUsage(project.id)
        const usageData = usageResponse.data
        
        if (usageData.is_used) {
          usedProjects.push(`${project.project_code} (used by ${usageData.work_order_count} WO(s))`)
        } else {
          projectsToDelete.push(project)
        }
      } catch (error) {
        console.error('Failed to check project usage:', error)
        if (error.response?.status === 404) {
          notFoundProjects.push(`${project.project_code} (not found)`)
        }
      }
    }
    
    let errorMessages = []
    if (usedProjects.length > 0) {
      errorMessages.push(`The following projects are in use and cannot be deleted:<br>${usedProjects.join('<br>')}`)
    }
    if (notFoundProjects.length > 0) {
      errorMessages.push(`The following projects were not found or already deleted:<br>${notFoundProjects.join('<br>')}`)
    }
    
    if (errorMessages.length > 0) {
      ElMessageBox.alert(errorMessages.join('<br><br>'), 'Cannot 删除项目', {
        confirmButtonText: '我知道了',
        dangerouslyUseHTMLString: true,
        type: 'warning'
      })
    }
    
    if (projectsToDelete.length === 0) {
      // 重新获取项目列表，移除不存在的项目
      fetchProjects()
      selectedProjects.value = []
      return
    }
    
    await ElMessageBox.confirm(
      `Are you sure you want to delete ${projectsToDelete.length} selected project(s)? This cannot be undone.`,
      '确认批量删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    let deletedCount = 0
    let failedProjects = []
    for (const project of projectsToDelete) {
      try {
        await projectAPI.delete(project.id)
        deletedCount++
      } catch (error) {
        console.error(`Failed to delete project ${project.id}:`, error)
        if (error.response?.status === 404) {
          failedProjects.push(`${project.project_code}: not found or already deleted`)
        } else {
          const errorMsg = error.response?.data?.detail || '未知错误'
          failedProjects.push(`${project.project_code}: ${errorMsg}`)
        }
      }
    }
    
    if (failedProjects.length > 0) {
      const message = `
        <div style="text-align: left;">
          <p>Deleted ${deletedCount} project(s); ${failedProjects.length} failed:</p>
          <ul style="margin: 10px 0; padding-left: 20px;">
            ${failedProjects.map(p => `<li style="margin: 5px 0;">${p}</li>`).join('')}
          </ul>
        </div>
      `
      ElMessageBox.alert(message, '批量删除结果', {
        confirmButtonText: '我知道了',
        dangerouslyUseHTMLString: true,
        type: 'warning'
      })
    } else {
      ElMessage.success(`Successfully deleted ${deletedCount} project(s)`)
    }
    
    selectedProjects.value = []
    fetchProjects()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete projects:', error)
    }
  }
}

const fetchProjects = async () => {
  try {
    const response = await projectAPI.list()
    projects.value = response.data
  } catch (error) {
    console.error('Failed to fetch projects:', error)
  }
}


const fetchChambers = async () => {
  try {
    const response = await chamberAPI.list()
    chambers.value = response.data
  } catch (error) {
    console.error('Failed to fetch chambers:', error)
  }
}

const exportPNs = async () => {
  exportPNLoading.value = true
  try {
    // 基础数据可能会很多，所以尝试分页拿取全部或者限制一个较大的数量
    const response = await productPNAPI.list({ limit: 10000 })
    const allPNs = response.data.data || response.data
    
    if (!allPNs || allPNs.length === 0) {
      ElMessage.warning('没有可导出的数据')
      return
    }
    
    const exportData = allPNs.map(pn => ({
      'Lenovo PN': pn.pn_code,
      'FRU': pn.fru || '',
      'Memory Type': pn.memory_type || '',
      'Capacity': pn.capacity || '',
      'Generation': pn.generation || '',
      'Frequency': pn.frequency || '',
      'Name': pn.name || '',
      'Supplier': pn.supplier || '',
      'Supplier Part Number': pn.supplier_part_number || '',
      'Die /wafer tech/Package': pn.die_wafer_tech_package || ''
    }))
    
    const ws = XLSX.utils.json_to_sheet(exportData)
    const wscols = Object.keys(exportData[0]).map(() => ({ wch: 15 }))
    ws['!cols'] = wscols
    
    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, '内存PN')
    
    const dateStr = new Date().toISOString().split('T')[0]
    XLSX.writeFile(wb, `内存PN列表_${dateStr}.xlsx`)
    
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Failed to export PNs:', error)
    ElMessage.error('导出失败')
  } finally {
    exportPNLoading.value = false
  }
}

const exportProjects = async () => {
  exportProjectLoading.value = true
  try {
    // 全量拉取，不受当前页过滤影响
    const response = await projectAPI.list({ limit: 10000 })
    const allProjects = response.data.data || response.data

    if (!allProjects || allProjects.length === 0) {
      ElMessage.warning('没有可导出的数据')
      return
    }

    const exportData = []

    allProjects.forEach(p => {
      const baseProjectInfo = {
        'Project Code': p.project_code || '',
        'Project ID': p.proj_id || '',
        'Project Type': p.project_type || '',
        'Project Status': p.project_status || 'Active',
        'Project Year': p.project_year ?? '',
        'Platform': p.platform_name || '',
        'Supported Memory Types': p.supported_memory_types || '',
        'Memory Slots': p.memory_slots ?? '',
        'Machine Count': p.machine_count ?? '',
        'Test Cycle Days': p.test_cycle_days ?? '',
        'Machines Per Chamber': p.machines_per_chamber ?? '',
        'Owner': p.owner_name || '',
        'Created At': p.created_at || ''
      }

      if (p.product_models && p.product_models.length > 0) {
        p.product_models.forEach(model => {
          exportData.push({
            ...baseProjectInfo,
            'Machine SN': model.product_code || '',
            'Product Name': model.product_name || '',
            'CPU Model': model.cpu_model || '',
            'BIOS Version': model.bios_version || ''
          })
        })
      } else {
        exportData.push({
          ...baseProjectInfo,
          'Machine SN': '',
          'Product Name': '',
          'CPU Model': '',
          'BIOS Version': ''
        })
      }
    })

    const ws = XLSX.utils.json_to_sheet(exportData)
    ws['!cols'] = Object.keys(exportData[0]).map(k =>
      ({ wch: ['Project Code', 'Platform', 'Supported Memory Types', 'Owner', 'Created At'].includes(k) ? 22 : 15 })
    )

    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, 'Projects')

    const dateStr = new Date().toISOString().split('T')[0]
    XLSX.writeFile(wb, `项目列表_${dateStr}.xlsx`)

    ElMessage.success(`导出成功，共 ${allProjects.length} 个项目`)
  } catch (error) {
    console.error('Failed to export Projects:', error)
    ElMessage.error('导出失败')
  } finally {
    exportProjectLoading.value = false
  }
}

const exportChambers = () => {
  if (chambers.value.length === 0) {
    ElMessage.warning('没有可导出的数据')
    return
  }
  
  exportChamberLoading.value = true
  try {
    const exportData = chambers.value.map(c => ({
      'ID': c.id,
      'Name': c.name,
      'Status': c.status === 'active' ? '活跃' : '停用'
    }))
    
    const ws = XLSX.utils.json_to_sheet(exportData)
    const wscols = Object.keys(exportData[0]).map(() => ({ wch: 15 }))
    ws['!cols'] = wscols
    
    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, '温箱列表')
    
    const dateStr = new Date().toISOString().split('T')[0]
    XLSX.writeFile(wb, `温箱列表_${dateStr}.xlsx`)
    
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('Failed to export Chambers:', error)
    ElMessage.error('导出失败')
  } finally {
    exportChamberLoading.value = false
  }
}

const createPN = async () => {
  if (!pnFormRef.value) return
  
  await pnFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await productPNAPI.create(pnForm.value)
        ElMessage.success('内存PN添加成功')
        showPNDialog.value = false
        pnForm.value = {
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
        }
        fetchProductPNs()
      } catch (error) {
        console.error('Failed to create product PN:', error)
      }
    }
  })
}

const editPN = (row) => {
  pnForm.value = { ...row }
  showEditDialog.value = true
}

const updatePN = async () => {
  if (!pnFormRef.value) return
  
  await pnFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await productPNAPI.update(pnForm.value.id, pnForm.value)
        ElMessage.success('内存PN更新成功')
        showEditDialog.value = false
        pnForm.value = {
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
        }
        fetchProductPNs()
      } catch (error) {
        console.error('Failed to update product PN:', error)
      }
    }
  })
}

const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请至少选择一个PN')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `Are you sure you want to delete ${selectedRows.value.length} selected PN(s)? This cannot be undone.`,
      '确认批量删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 检查是否有PN被工单使用
    const pnsToDelete = []
    const usedPNs = []
    
    for (const pn of selectedRows.value) {
      try {
        const usageResponse = await productPNAPI.getUsage(pn.id)
        const usageData = usageResponse.data
        
        if (usageData.is_used) {
          usedPNs.push(`${pn.pn_code} (used by ${usageData.work_order_count} WO(s))`)
        } else {
          pnsToDelete.push(pn)
        }
      } catch (error) {
        console.error('Failed to check PN usage:', error)
      }
    }
    
    if (usedPNs.length > 0) {
      const message = `The following PNs are in use and cannot be deleted:<br>${usedPNs.join('<br>')}`
      ElMessageBox.alert(message, '无法删除PN', {
        confirmButtonText: '我知道了',
        dangerouslyUseHTMLString: true,
        type: 'warning'
      })
    }
    
    if (pnsToDelete.length === 0) {
      return
    }
    
    // 批量删除
    let deletedCount = 0
    for (const pn of pnsToDelete) {
      try {
        await productPNAPI.delete(pn.id)
        deletedCount++
      } catch (error) {
        console.error(`Failed to delete PN ${pn.id}:`, error)
      }
    }
    
    ElMessage.success(`Successfully deleted ${deletedCount} PN(s)`)
    selectedRows.value = []
    fetchProductPNs()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete PNs:', error)
    }
  }
}

const deletePN = async (row) => {
  try {
    // 先检查PN是否被工单引用
    const usageResponse = await productPNAPI.getUsage(row.id)
    const usageData = usageResponse.data
    
    if (usageData.is_used) {
      // 构建工单列表HTML
      const workOrderList = usageData.work_orders.map(wo => 
        `<li style="margin: 5px 0;">WO ID: <strong>${wo.id}</strong> (Status: ${wo.status})</li>`
      ).join('')
      
      const message = `
        <div style="text-align: left;">
          <p style="margin-bottom: 10px;">This PN is used by <strong>${usageData.work_order_count}</strong> work order(s) and cannot be deleted.</p>
          <p style="margin-bottom: 10px;">Work orders referencing this PN:</p>
          <ul style="margin: 10px 0; padding-left: 20px;">
            ${workOrderList}
          </ul>
          <p style="margin-top: 10px;">Please modify or delete those work orders first.</p>
        </div>
      `
      
      ElMessageBox.alert(message, '无法删除PN', {
        confirmButtonText: '我知道了',
        dangerouslyUseHTMLString: true,
        type: 'warning'
      })
      return
    }
    
    // 如果没有被引用，则确认删除
    await ElMessageBox.confirm(
      `Are you sure you want to delete Memory PN "${row.pn_code}"?`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await productPNAPI.delete(row.id)
    ElMessage.success('内存PN删除成功')
    fetchProductPNs()
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    
    console.error('Failed to delete product PN:', error)
    
    if (error.response && error.response.data) {
      ElMessage.error(error.response.data.detail || '删除失败')
    } else {
      ElMessage.error('删除失败，请稍吆重试')
    }
  }
}

const deletePNFromDialog = async () => {
  try {
    // 先检查PN是否被工单引用
    const usageResponse = await productPNAPI.getUsage(pnForm.value.id)
    const usageData = usageResponse.data
    
    if (usageData.is_used) {
      const workOrderList = usageData.work_orders.map(wo => 
        `<li style="margin: 5px 0;">WO ID: <strong>${wo.id}</strong> (Status: ${wo.status})</li>`
      ).join('')
      
      const message = `
        <div style="text-align: left;">
          <p style="margin-bottom: 10px;">This PN is used by <strong>${usageData.work_order_count}</strong> work order(s) and cannot be deleted.</p>
          <p style="margin-bottom: 10px;">Work orders referencing this PN:</p>
          <ul style="margin: 10px 0; padding-left: 20px;">
            ${workOrderList}
          </ul>
          <p style="margin-top: 10px;">Please modify or delete those work orders first.</p>
        </div>
      `
      
      ElMessageBox.alert(message, '无法删除PN', {
        confirmButtonText: '我知道了',
        dangerouslyUseHTMLString: true,
        type: 'warning'
      })
      return
    }
    
    // 如果没有被引用，则确认删除
    await ElMessageBox.confirm(
      `Are you sure you want to delete Memory PN "${pnForm.value.pn_code}"?`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await productPNAPI.delete(pnForm.value.id)
    ElMessage.success('内存PN删除成功')
    showEditDialog.value = false
    fetchProductPNs()
  } catch (error) {
    if (error === 'cancel') {
      return
    }
    
    console.error('Failed to delete product PN:', error)
    
    if (error.response && error.response.data) {
      ElMessage.error(error.response.data.detail || '删除失败')
    } else {
      ElMessage.error('删除失败，请稍吆重试')
    }
  }
}



const createChamber = async () => {
  if (!chamberFormRef.value) return
  await chamberFormRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await chamberAPI.create(chamberForm.value)
      ElMessage.success('温箱添加成功')
      showChamberDialog.value = false
      fetchChambers()
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '添加失败')
    }
  })
}

const openEditChamber = (row) => {
  editChamberForm.value = { id: row.id, name: row.name, status: row.status }
  showEditChamberDialog.value = true
}

const updateChamber = async () => {
  if (!editChamberFormRef.value) return
  await editChamberFormRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await chamberAPI.update(editChamberForm.value.id, {
        name: editChamberForm.value.name,
        status: editChamberForm.value.status
      })
      ElMessage.success('温箱更新成功')
      showEditChamberDialog.value = false
      fetchChambers()
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
    }
  })
}

const deleteChamber = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确认删除温箱「${row.name}」？此操作不可撤销。`,
      '删除确认',
      { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' }
    )
    await chamberAPI.delete(row.id)
    ElMessage.success('温箱已删除')
    fetchChambers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

const handleFileChange = async (file) => {
  if (!file.name.endsWith('.xlsx')) {
    ElMessage.error('请选择Excel文件(.xlsx)')
    return
  }
  
  const loading = ElLoading.service({
    lock: true,
    text: '导入中，请稍候...',
    background: 'rgba(0, 0, 0, 0.7)'
  })
  
  try {
    const response = await productPNAPI.import(file.raw)
    ElMessage.success(`导入成功！导入：${response.data.imported} 条，跳过：${response.data.skipped} 条`)
    fetchProductPNs()
  } catch (error) {
    console.error('导入失败:', error)
    ElMessage.error(`导入失败：${error.response?.data?.detail || '未知错误'}`)
  } finally {
    loading.close()
  }
}

const handleProjectFileChange = async (file) => {
  if (!file.name.endsWith('.xlsx')) {
    ElMessage.error('请选择Excel文件(.xlsx)')
    return
  }
  
  const loading = ElLoading.service({
    lock: true,
    text: '导入中，请稍候...',
    background: 'rgba(0, 0, 0, 0.7)'
  })
  
  try {
    const response = await projectAPI.import(file.raw)
    ElMessage.success(`${response.data.message}`)
    if (response.data.errors && response.data.errors.length > 0) {
      console.log('导入错误:', response.data.errors)
    }
    fetchProjects()
  } catch (error) {
    console.error('导入失败:', error)
    ElMessage.error(`导入失败：${error.response?.data?.detail || '未知错误'}`)
  } finally {
    loading.close()
  }
}

onMounted(() => {
  fetchProductPNs()
  fetchProjects()
  fetchChambers()
})
</script>

<style scoped>
.master-data {
  padding: 24px;
  background: #f8f9fa;
  min-height: 100vh;
}

:deep(.el-tabs__nav) {
  display: flex;
  justify-content: center;
}

:deep(.el-tabs__item) {
  padding: 0 30px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-buttons {
  display: flex;
  gap: 10px;
}

.upload-btn {
  margin-right: 10px;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
  padding: 10px 0;
  background: #fff;
  border-top: 1px solid #ebeef5;
  min-height: 50px;
  align-items: center;
}

:deep(.el-pagination) {
  font-size: 13px;
  display: flex !important;
}

:deep(.el-pagination .el-pager li) {
  min-width: 30px;
  height: 28px;
  line-height: 28px;
}

:deep(.el-table) {
  font-size: 13px;
}

:deep(.el-table .cell) {
  padding: 8px 0;
}

:deep(.el-table th) {
  padding: 8px 0;
}

:deep(.el-table td) {
  padding: 8px 0;
}

:deep(.el-table__row) {
  height: 40px;
}

:deep(.el-table--small .el-table__cell) {
  padding: 4px 0;
}
</style>
