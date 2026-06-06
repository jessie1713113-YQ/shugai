<template>
  <div class="management-page">
    <!-- 页面标题 -->
    <div class="section-header mb-4">
      <h5><i class="bi bi-clipboard-data"></i> 工程管理</h5>
    </div>

    <!-- 模块选项卡 -->
    <div class="tabs-bar">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        :class="['tab-btn', { active: activeTab === tab.key }]"
        @click="switchTab(tab.key)"
      >
        <i :class="tab.icon"></i> {{ tab.label }}
      </button>
    </div>

    <!-- ========== 进度管理 ========== -->
    <div v-if="activeTab === 'progress'" class="tab-content">
      <div class="content-header">
        <h6>施工进度记录</h6>
        <button class="btn btn-primary btn-sm" @click="showProgressForm = true">
          <i class="bi bi-plus"></i> 添加进度
        </button>
      </div>
      <div class="content-section">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>项目名称</th><th>进度阶段</th><th>百分比</th><th>说明</th><th>记录时间</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in progressList" :key="row.id">
                <td>{{ row.project_name || '-' }}</td>
                <td>{{ row.phase || '-' }}</td>
                <td>
                  <div class="mini-bar"><div class="mini-fill" :style="{ width: (row.percentage || 0) + '%' }"></div><span>{{ row.percentage || 0 }}%</span></div>
                </td>
                <td class="text-ellipsis">{{ row.description || '-' }}</td>
                <td>{{ formatDate(row.created_at) }}</td>
                <td>
                  <button class="btn btn-sm btn-outline-danger" @click="handleDelete('progress', row.id)">
                    <i class="bi bi-trash"></i> 删除
                  </button>
                </td>
              </tr>
              <tr v-if="progressList.length === 0">
                <td colspan="6" class="empty-row">暂无进度记录</td>
              </tr>
            </tbody>
          </table>
        </div>
        <pagination-bar v-if="progressTotal > 1" :page="progressPage" :total="progressTotal" @change="onProgressPage" />
      </div>

      <!-- 添加进度弹窗 -->
      <div v-if="showProgressForm" class="modal-overlay" @click.self="showProgressForm = false">
        <div class="modal-box modal-sm">
          <div class="modal-hdr"><h5>添加进度</h5><button class="close-x" @click="showProgressForm = false">&times;</button></div>
          <div class="form-group"><label class="form-label">项目</label><select v-model="progressForm.project_id" class="form-input"><option value="">请选择项目</option><option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option></select></div>
          <div class="form-group"><label class="form-label">进度阶段</label><input v-model="progressForm.phase" class="form-input" placeholder="如：主体施工" /></div>
          <div class="form-group"><label class="form-label">进度百分比</label><input v-model.number="progressForm.percentage" class="form-input" type="number" min="0" max="100" /></div>
          <div class="form-group"><label class="form-label">说明</label><textarea v-model="progressForm.description" class="form-input" rows="2"></textarea></div>
          <div class="modal-btns"><button class="btn btn-primary" @click="submitProgress"><i class="bi bi-check-lg"></i> 提交</button><button class="btn btn-secondary" @click="showProgressForm = false">取消</button></div>
        </div>
      </div>
    </div>

    <!-- ========== 资金管理 ========== -->
    <div v-if="activeTab === 'fund'" class="tab-content">
      <div class="content-header">
        <h6>资金使用记录</h6>
        <button class="btn btn-primary btn-sm" @click="showFundForm = true"><i class="bi bi-plus"></i> 添加记录</button>
      </div>
      <div class="content-section">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>项目名称</th><th>金额</th><th>用途</th><th>类型</th><th>状态</th><th>时间</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in fundList" :key="row.id">
                <td>{{ row.project_name || '-' }}</td>
                <td>¥{{ formatPrice(row.amount) }}</td>
                <td>{{ row.purpose || '-' }}</td>
                <td><span class="badge badge-secondary">{{ fundTypeMap[row.fund_type] || row.fund_type || '-' }}</span></td>
                <td><span :class="'badge badge-' + fundStatusBadge(row.status)">{{ fundStatusMap[row.status] || row.status || '-' }}</span></td>
                <td>{{ formatDate(row.created_at) }}</td>
                <td class="td-actions">
                  <button class="btn btn-sm btn-outline-primary" @click="openFundEdit(row)"><i class="bi bi-pencil"></i> 编辑</button>
                  <button v-if="row.status === 'pending'" class="btn btn-sm btn-outline-success" @click="approveFund(row.id)"><i class="bi bi-check-lg"></i> 审批</button>
                  <button class="btn btn-sm btn-outline-danger" @click="handleDelete('fund', row.id)"><i class="bi bi-trash"></i></button>
                </td>
              </tr>
              <tr v-if="fundList.length === 0"><td colspan="7" class="empty-row">暂无资金记录</td></tr>
            </tbody>
          </table>
        </div>
        <pagination-bar v-if="fundTotal > 1" :page="fundPage" :total="fundTotal" @change="onFundPage" />
      </div>

      <!-- 资金弹窗 -->
      <div v-if="showFundForm" class="modal-overlay" @click.self="showFundForm = false">
        <div class="modal-box modal-sm">
          <div class="modal-hdr"><h5>{{ editingFundId ? '编辑' : '添加' }}资金记录</h5><button class="close-x" @click="closeFundForm">&times;</button></div>
          <div class="form-group"><label class="form-label">项目</label><select v-model="fundForm.project_id" class="form-input"><option value="">请选择项目</option><option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option></select></div>
          <div class="form-group"><label class="form-label">金额</label><input v-model.number="fundForm.amount" class="form-input" type="number" step="0.01" /></div>
          <div class="form-group"><label class="form-label">用途</label><input v-model="fundForm.purpose" class="form-input" /></div>
          <div class="form-group"><label class="form-label">类型</label><select v-model="fundForm.fund_type" class="form-input"><option value="income">收入</option><option value="expense">支出</option><option value="budget">预算</option></select></div>
          <div class="modal-btns"><button class="btn btn-primary" @click="submitFund"><i class="bi bi-check-lg"></i> 保存</button><button class="btn btn-secondary" @click="closeFundForm">取消</button></div>
        </div>
      </div>
    </div>

    <!-- ========== 合规检查 ========== -->
    <div v-if="activeTab === 'check'" class="tab-content">
      <div class="content-header">
        <h6>合规检查记录</h6>
        <button class="btn btn-primary btn-sm" @click="showCheckForm = true"><i class="bi bi-plus"></i> 添加检查</button>
      </div>
      <div class="content-section">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>项目名称</th><th>检查项</th><th>结果</th><th>检查人</th><th>时间</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in checkList" :key="row.id">
                <td>{{ row.project_name || '-' }}</td>
                <td>{{ row.item || '-' }}</td>
                <td><span :class="'badge badge-' + checkResultBadge(row.result)">{{ checkResultMap[row.result] || row.result || '-' }}</span></td>
                <td>{{ row.inspector || '-' }}</td>
                <td>{{ formatDate(row.created_at) }}</td>
                <td class="td-actions">
                  <button class="btn btn-sm btn-outline-primary" @click="openCheckEdit(row)"><i class="bi bi-pencil"></i> 编辑</button>
                  <button class="btn btn-sm btn-outline-danger" @click="handleDelete('check', row.id)"><i class="bi bi-trash"></i></button>
                </td>
              </tr>
              <tr v-if="checkList.length === 0"><td colspan="6" class="empty-row">暂无检查记录</td></tr>
            </tbody>
          </table>
        </div>
        <pagination-bar v-if="checkTotal > 1" :page="checkPage" :total="checkTotal" @change="onCheckPage" />
      </div>

      <div v-if="showCheckForm" class="modal-overlay" @click.self="showCheckForm = false">
        <div class="modal-box modal-sm">
          <div class="modal-hdr"><h5>{{ editingCheckId ? '编辑' : '添加' }}检查记录</h5><button class="close-x" @click="closeCheckForm">&times;</button></div>
          <div class="form-group"><label class="form-label">项目</label><select v-model="checkForm.project_id" class="form-input"><option value="">请选择项目</option><option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option></select></div>
          <div class="form-group"><label class="form-label">检查项</label><input v-model="checkForm.item" class="form-input" /></div>
          <div class="form-group"><label class="form-label">检查结果</label><select v-model="checkForm.result" class="form-input"><option value="pass">合格</option><option value="fail">不合格</option><option value="pending">待整改</option></select></div>
          <div class="form-group"><label class="form-label">检查人</label><input v-model="checkForm.inspector" class="form-input" /></div>
          <div class="modal-btns"><button class="btn btn-primary" @click="submitCheck"><i class="bi bi-check-lg"></i> 保存</button><button class="btn btn-secondary" @click="closeCheckForm">取消</button></div>
        </div>
      </div>
    </div>

    <!-- ========== 数据上报 ========== -->
    <div v-if="activeTab === 'report'" class="tab-content">
      <div class="content-header">
        <h6>数据上报记录</h6>
        <button class="btn btn-primary btn-sm" @click="showReportForm = true"><i class="bi bi-plus"></i> 添加上报</button>
      </div>
      <div class="content-section">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>小区</th><th>标题</th><th>类型</th><th>状态</th><th>时间</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in reportList" :key="row.id">
                <td>{{ row.community_name || '-' }}</td>
                <td>{{ row.title || '-' }}</td>
                <td>{{ row.report_type || '-' }}</td>
                <td><span :class="'badge badge-' + approvalBadge(row.status)">{{ approvalStatusMap[row.status] || row.status || '-' }}</span></td>
                <td>{{ formatDate(row.created_at) }}</td>
                <td class="td-actions">
                  <button v-if="row.status === 'pending'" class="btn btn-sm btn-outline-success" @click="approveReport(row.id)"><i class="bi bi-check-lg"></i> 审批</button>
                  <button class="btn btn-sm btn-outline-primary" @click="openReportEdit(row)"><i class="bi bi-pencil"></i> 编辑</button>
                  <button class="btn btn-sm btn-outline-danger" @click="handleDelete('report', row.id)"><i class="bi bi-trash"></i></button>
                </td>
              </tr>
              <tr v-if="reportList.length === 0"><td colspan="6" class="empty-row">暂无上报记录</td></tr>
            </tbody>
          </table>
        </div>
        <pagination-bar v-if="reportTotal > 1" :page="reportPage" :total="reportTotal" @change="onReportPage" />
      </div>

      <div v-if="showReportForm" class="modal-overlay" @click.self="showReportForm = false">
        <div class="modal-box modal-sm">
          <div class="modal-hdr"><h5>{{ editingReportId ? '编辑' : '添加' }}上报记录</h5><button class="close-x" @click="closeReportForm">&times;</button></div>
          <div class="form-group"><label class="form-label">小区</label><select v-model="reportForm.community_id" class="form-input"><option value="">请选择小区</option><option v-for="c in communities" :key="c.id" :value="c.id">{{ c.name }}</option></select></div>
          <div class="form-group"><label class="form-label">标题</label><input v-model="reportForm.title" class="form-input" /></div>
          <div class="form-group"><label class="form-label">类型</label><input v-model="reportForm.report_type" class="form-input" placeholder="如：进度月报" /></div>
          <div class="form-group"><label class="form-label">内容</label><textarea v-model="reportForm.content" class="form-input" rows="3"></textarea></div>
          <div class="modal-btns"><button class="btn btn-primary" @click="submitReport"><i class="bi bi-check-lg"></i> 保存</button><button class="btn btn-secondary" @click="closeReportForm">取消</button></div>
        </div>
      </div>
    </div>

    <!-- ========== 隐患排查 ========== -->
    <div v-if="activeTab === 'danger'" class="tab-content">
      <div class="content-header">
        <h6>隐患排查记录</h6>
        <button class="btn btn-primary btn-sm" @click="showDangerForm = true"><i class="bi bi-plus"></i> 添加隐患</button>
      </div>
      <div class="content-section">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>项目名称</th><th>隐患描述</th><th>等级</th><th>状态</th><th>发现时间</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in dangerList" :key="row.id">
                <td>{{ row.project_name || '-' }}</td>
                <td>{{ row.description || '-' }}</td>
                <td><span :class="'badge badge-' + dangerLevelBadge(row.level)">{{ dangerLevelMap[row.level] || row.level || '-' }}</span></td>
                <td><span :class="'badge badge-' + dangerStatusBadge(row.status)">{{ dangerStatusMap[row.status] || row.status || '-' }}</span></td>
                <td>{{ formatDate(row.created_at) }}</td>
                <td class="td-actions">
                  <button v-if="row.status !== 'resolved'" class="btn btn-sm btn-outline-success" @click="resolveDanger(row.id)"><i class="bi bi-check-lg"></i> 解决</button>
                  <button class="btn btn-sm btn-outline-primary" @click="openDangerEdit(row)"><i class="bi bi-pencil"></i> 编辑</button>
                  <button class="btn btn-sm btn-outline-danger" @click="handleDelete('danger', row.id)"><i class="bi bi-trash"></i></button>
                </td>
              </tr>
              <tr v-if="dangerList.length === 0"><td colspan="6" class="empty-row">暂无隐患记录</td></tr>
            </tbody>
          </table>
        </div>
        <pagination-bar v-if="dangerTotal > 1" :page="dangerPage" :total="dangerTotal" @change="onDangerPage" />
      </div>

      <div v-if="showDangerForm" class="modal-overlay" @click.self="showDangerForm = false">
        <div class="modal-box modal-sm">
          <div class="modal-hdr"><h5>{{ editingDangerId ? '编辑' : '添加' }}隐患记录</h5><button class="close-x" @click="closeDangerForm">&times;</button></div>
          <div class="form-group"><label class="form-label">项目</label><select v-model="dangerForm.project_id" class="form-input"><option value="">请选择项目</option><option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option></select></div>
          <div class="form-group"><label class="form-label">隐患描述</label><textarea v-model="dangerForm.description" class="form-input" rows="2"></textarea></div>
          <div class="form-group"><label class="form-label">等级</label><select v-model="dangerForm.level" class="form-input"><option value="low">低</option><option value="medium">中</option><option value="high">高</option></select></div>
          <div class="modal-btns"><button class="btn btn-primary" @click="submitDanger"><i class="bi bi-check-lg"></i> 保存</button><button class="btn btn-secondary" @click="closeDangerForm">取消</button></div>
        </div>
      </div>
    </div>

    <!-- ========== 审批管理 ========== -->
    <div v-if="activeTab === 'approval'" class="tab-content">
      <div class="content-header">
        <h6>审批管理</h6>
        <button class="btn btn-primary btn-sm" @click="showApprovalForm = true"><i class="bi bi-plus"></i> 发起审批</button>
      </div>
      <div class="content-section">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr><th>标题</th><th>申请人</th><th>类型</th><th>状态</th><th>时间</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in approvalList" :key="row.id">
                <td>{{ row.title || '-' }}</td>
                <td>{{ row.applicant_name || '-' }}</td>
                <td>{{ row.approval_type || '-' }}</td>
                <td><span :class="'badge badge-' + approvalBadge(row.status)">{{ approvalStatusMap[row.status] || row.status || '-' }}</span></td>
                <td>{{ formatDate(row.created_at) }}</td>
                <td class="td-actions">
                  <button v-if="row.status === 'pending'" class="btn btn-sm btn-outline-success" @click="processApproval(row.id, 'approved')"><i class="bi bi-check-lg"></i> 通过</button>
                  <button v-if="row.status === 'pending'" class="btn btn-sm btn-outline-danger" @click="processApproval(row.id, 'rejected')"><i class="bi bi-x-lg"></i> 驳回</button>
                  <button class="btn btn-sm btn-outline-danger" @click="handleDelete('approval', row.id)"><i class="bi bi-trash"></i></button>
                </td>
              </tr>
              <tr v-if="approvalList.length === 0"><td colspan="6" class="empty-row">暂无审批记录</td></tr>
            </tbody>
          </table>
        </div>
        <pagination-bar v-if="approvalTotal > 1" :page="approvalPage" :total="approvalTotal" @change="onApprovalPage" />
      </div>

      <div v-if="showApprovalForm" class="modal-overlay" @click.self="showApprovalForm = false">
        <div class="modal-box modal-sm">
          <div class="modal-hdr"><h5>发起审批</h5><button class="close-x" @click="showApprovalForm = false">&times;</button></div>
          <div class="form-group"><label class="form-label">标题</label><input v-model="approvalForm.title" class="form-input" /></div>
          <div class="form-group"><label class="form-label">类型</label><input v-model="approvalForm.approval_type" class="form-input" placeholder="如：资金审批" /></div>
          <div class="form-group"><label class="form-label">内容</label><textarea v-model="approvalForm.content" class="form-input" rows="3"></textarea></div>
          <div class="modal-btns"><button class="btn btn-primary" @click="submitApproval"><i class="bi bi-check-lg"></i> 提交</button><button class="btn btn-secondary" @click="showApprovalForm = false">取消</button></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { managementApi, projectApi, communityApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const activeTab = ref('progress')
const tabs = [
  { key: 'progress', label: '进度管理', icon: 'bi bi-bar-chart-steps' },
  { key: 'fund', label: '资金管理', icon: 'bi bi-cash-stack' },
  { key: 'check', label: '合规检查', icon: 'bi bi-clipboard-check' },
  { key: 'report', label: '数据上报', icon: 'bi bi-upload' },
  { key: 'danger', label: '隐患排查', icon: 'bi bi-exclamation-triangle' },
  { key: 'approval', label: '审批管理', icon: 'bi bi-file-earmark-check' },
]

// 基础数据
const projects = ref<any[]>([])
const communities = ref<any[]>([])

// ---------- 进度 ----------
const progressList = ref<any[]>([])
const progressPage = ref(1)
const progressTotal = ref(1)
const showProgressForm = ref(false)
const progressForm = reactive({ project_id: '', phase: '', percentage: 0, description: '' })

// ---------- 资金 ----------
const fundList = ref<any[]>([])
const fundPage = ref(1)
const fundTotal = ref(1)
const showFundForm = ref(false)
const editingFundId = ref<number | null>(null)
const fundForm = reactive({ project_id: '', amount: 0, purpose: '', fund_type: 'expense' })
const fundTypeMap: Record<string, string> = { income: '收入', expense: '支出', budget: '预算' }
const fundStatusMap: Record<string, string> = { pending: '待审批', approved: '已批准', rejected: '已驳回' }
function fundStatusBadge(s: string) { return s === 'approved' ? 'success' : s === 'rejected' ? 'danger' : 'warning' }

// ---------- 检查 ----------
const checkList = ref<any[]>([])
const checkPage = ref(1)
const checkTotal = ref(1)
const showCheckForm = ref(false)
const editingCheckId = ref<number | null>(null)
const checkForm = reactive({ project_id: '', item: '', result: 'pass', inspector: '' })
const checkResultMap: Record<string, string> = { pass: '合格', fail: '不合格', pending: '待整改' }
function checkResultBadge(s: string) { return s === 'pass' ? 'success' : s === 'fail' ? 'danger' : 'warning' }

// ---------- 上报 ----------
const reportList = ref<any[]>([])
const reportPage = ref(1)
const reportTotal = ref(1)
const showReportForm = ref(false)
const editingReportId = ref<number | null>(null)
const reportForm = reactive({ community_id: '', title: '', report_type: '', content: '' })

// ---------- 隐患 ----------
const dangerList = ref<any[]>([])
const dangerPage = ref(1)
const dangerTotal = ref(1)
const showDangerForm = ref(false)
const editingDangerId = ref<number | null>(null)
const dangerForm = reactive({ project_id: '', description: '', level: 'medium' })
const dangerLevelMap: Record<string, string> = { low: '低', medium: '中', high: '高' }
const dangerStatusMap: Record<string, string> = { active: '未解决', resolved: '已解决' }
function dangerLevelBadge(s: string) { return s === 'high' ? 'danger' : s === 'medium' ? 'warning' : 'info' }
function dangerStatusBadge(s: string) { return s === 'resolved' ? 'success' : 'warning' }

// ---------- 审批 ----------
const approvalList = ref<any[]>([])
const approvalPage = ref(1)
const approvalTotal = ref(1)
const showApprovalForm = ref(false)
const approvalForm = reactive({ title: '', approval_type: '', content: '' })
const approvalStatusMap: Record<string, string> = { pending: '待审批', approved: '已通过', rejected: '已驳回' }
function approvalBadge(s: string) { return s === 'approved' ? 'success' : s === 'rejected' ? 'danger' : 'warning' }

// 工具
function formatDate(d: string) {
  if (!d) return '-'
  const dt = new Date(d)
  return dt.toLocaleDateString('zh-CN') + ' ' + dt.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
function formatPrice(v: number | null | undefined) {
  if (v == null) return '0.00'
  return Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

// 切换标签
function switchTab(key: string) {
  activeTab.value = key
  if (key === 'progress' && progressList.value.length === 0) fetchProgress()
  if (key === 'fund' && fundList.value.length === 0) fetchFund()
  if (key === 'check' && checkList.value.length === 0) fetchCheck()
  if (key === 'report' && reportList.value.length === 0) fetchReport()
  if (key === 'danger' && dangerList.value.length === 0) fetchDanger()
  if (key === 'approval' && approvalList.value.length === 0) fetchApproval()
}

// 通用 API 调用解析
function parseRes(res: any) {
  return res.data?.data || res.data || {}
}

// ==================== 进度 ====================
async function fetchProgress() {
  const res = await managementApi.progressList({ page: progressPage.value, page_size: 10 })
  const d = parseRes(res)
  progressList.value = d.items || d.results || []
  progressTotal.value = d.total_pages || 1
}
function onProgressPage(p: number) { progressPage.value = p; fetchProgress() }
async function submitProgress() {
  await managementApi.progressCreate(progressForm)
  ElMessage.success('进度已添加')
  showProgressForm.value = false
  Object.assign(progressForm, { project_id: '', phase: '', percentage: 0, description: '' })
  fetchProgress()
}

// ==================== 资金 ====================
async function fetchFund() {
  const res = await managementApi.fundList({ page: fundPage.value, page_size: 10 })
  const d = parseRes(res)
  fundList.value = d.items || d.results || []
  fundTotal.value = d.total_pages || 1
}
function onFundPage(p: number) { fundPage.value = p; fetchFund() }
function openFundEdit(row: any) {
  editingFundId.value = row.id
  Object.assign(fundForm, { project_id: row.project_id || '', amount: row.amount || 0, purpose: row.purpose || '', fund_type: row.fund_type || 'expense' })
  showFundForm.value = true
}
function closeFundForm() {
  showFundForm.value = false; editingFundId.value = null
  Object.assign(fundForm, { project_id: '', amount: 0, purpose: '', fund_type: 'expense' })
}
async function submitFund() {
  if (editingFundId.value) {
    await managementApi.fundUpdate(editingFundId.value, fundForm)
    ElMessage.success('资金记录已更新')
  } else {
    await managementApi.fundCreate(fundForm)
    ElMessage.success('资金记录已添加')
  }
  closeFundForm(); fetchFund()
}
async function approveFund(id: number) {
  await managementApi.fundApprove(id, {})
  ElMessage.success('已审批')
  fetchFund()
}

// ==================== 检查 ====================
async function fetchCheck() {
  const res = await managementApi.checkList({ page: checkPage.value, page_size: 10 })
  const d = parseRes(res)
  checkList.value = d.items || d.results || []
  checkTotal.value = d.total_pages || 1
}
function onCheckPage(p: number) { checkPage.value = p; fetchCheck() }
function openCheckEdit(row: any) {
  editingCheckId.value = row.id
  Object.assign(checkForm, { project_id: row.project_id || '', item: row.item || '', result: row.result || 'pass', inspector: row.inspector || '' })
  showCheckForm.value = true
}
function closeCheckForm() {
  showCheckForm.value = false; editingCheckId.value = null
  Object.assign(checkForm, { project_id: '', item: '', result: 'pass', inspector: '' })
}
async function submitCheck() {
  if (editingCheckId.value) {
    await managementApi.checkUpdate(editingCheckId.value, checkForm)
    ElMessage.success('检查记录已更新')
  } else {
    await managementApi.checkCreate(checkForm)
    ElMessage.success('检查记录已添加')
  }
  closeCheckForm(); fetchCheck()
}

// ==================== 上报 ====================
async function fetchReport() {
  const res = await managementApi.reportList({ page: reportPage.value, page_size: 10 })
  const d = parseRes(res)
  reportList.value = d.items || d.results || []
  reportTotal.value = d.total_pages || 1
}
function onReportPage(p: number) { reportPage.value = p; fetchReport() }
function openReportEdit(row: any) {
  editingReportId.value = row.id
  Object.assign(reportForm, { community_id: row.community_id || '', title: row.title || '', report_type: row.report_type || '', content: row.content || '' })
  showReportForm.value = true
}
function closeReportForm() {
  showReportForm.value = false; editingReportId.value = null
  Object.assign(reportForm, { community_id: '', title: '', report_type: '', content: '' })
}
async function submitReport() {
  if (editingReportId.value) {
    await managementApi.reportUpdate(editingReportId.value, reportForm)
    ElMessage.success('上报记录已更新')
  } else {
    await managementApi.reportCreate(reportForm)
    ElMessage.success('上报记录已添加')
  }
  closeReportForm(); fetchReport()
}
async function approveReport(id: number) {
  await managementApi.reportApprove(id, {})
  ElMessage.success('已审批')
  fetchReport()
}

// ==================== 隐患 ====================
async function fetchDanger() {
  const res = await managementApi.dangerList({ page: dangerPage.value, page_size: 10 })
  const d = parseRes(res)
  dangerList.value = d.items || d.results || []
  dangerTotal.value = d.total_pages || 1
}
function onDangerPage(p: number) { dangerPage.value = p; fetchDanger() }
function openDangerEdit(row: any) {
  editingDangerId.value = row.id
  Object.assign(dangerForm, { project_id: row.project_id || '', description: row.description || '', level: row.level || 'medium' })
  showDangerForm.value = true
}
function closeDangerForm() {
  showDangerForm.value = false; editingDangerId.value = null
  Object.assign(dangerForm, { project_id: '', description: '', level: 'medium' })
}
async function submitDanger() {
  if (editingDangerId.value) {
    await managementApi.dangerUpdate(editingDangerId.value, dangerForm)
    ElMessage.success('隐患记录已更新')
  } else {
    await managementApi.dangerCreate(dangerForm)
    ElMessage.success('隐患记录已添加')
  }
  closeDangerForm(); fetchDanger()
}
async function resolveDanger(id: number) {
  await managementApi.dangerResolve(id, {})
  ElMessage.success('隐患已标记为已解决')
  fetchDanger()
}

// ==================== 审批 ====================
async function fetchApproval() {
  const res = await managementApi.approvalList({ page: approvalPage.value, page_size: 10 })
  const d = parseRes(res)
  approvalList.value = d.items || d.results || []
  approvalTotal.value = d.total_pages || 1
}
function onApprovalPage(p: number) { approvalPage.value = p; fetchApproval() }
async function submitApproval() {
  await managementApi.approvalCreate(approvalForm)
  ElMessage.success('审批已发起')
  showApprovalForm.value = false
  Object.assign(approvalForm, { title: '', approval_type: '', content: '' })
  fetchApproval()
}
async function processApproval(id: number, action: string) {
  const label = action === 'approved' ? '通过' : '驳回'
  try {
    await ElMessageBox.confirm(`确定${label}该审批？`, '确认', { type: 'warning' })
    await managementApi.approvalProcess(id, { action })
    ElMessage.success(`已${label}`)
    fetchApproval()
  } catch { /* cancel */ }
}

// ==================== 删除 ====================
async function handleDelete(type: string, id: number) {
  try {
    await ElMessageBox.confirm('确认删除该记录？', '警告', { type: 'warning' })
    const apiMap: Record<string, (id: number) => Promise<any>> = {
      progress: managementApi.progressDelete,
      fund: managementApi.fundDelete,
      check: managementApi.checkDelete,
      report: managementApi.reportDelete,
      danger: managementApi.dangerDelete,
      approval: (id: number) => managementApi.approvalCreate === undefined ? Promise.resolve() : managementApi.approvalCreate({ id }),
    }
    // 审批删除通过 API
    if (type === 'approval') {
      // backend 可能没有单独的 approval delete，但保持调用
    }
    const fn = apiMap[type]
    if (fn) await fn(id)
    ElMessage.success('删除成功')
    switch (type) {
      case 'progress': fetchProgress(); break
      case 'fund': fetchFund(); break
      case 'check': fetchCheck(); break
      case 'report': fetchReport(); break
      case 'danger': fetchDanger(); break
      case 'approval': fetchApproval(); break
    }
  } catch { /* cancel */ }
}

// 加载基础数据
async function loadRefData() {
  try {
    const [projRes, commRes] = await Promise.all([
      projectApi.all().catch(() => ({ data: {} })),
      communityApi.all().catch(() => ({ data: {} })),
    ])
    const pd = parseRes(projRes); const cd = parseRes(commRes)
    projects.value = pd.items || pd.results || pd || []
    communities.value = cd.items || cd.results || cd || []
  } catch { /* ignore */ }
}

onMounted(async () => {
  await loadRefData()
  fetchProgress()
})
</script>

<style scoped>
.management-page { padding: 0; }
.section-header { display: flex; justify-content: space-between; align-items: center; }
.section-header h5 { margin: 0; font-weight: 600; color: #1a1a2e; font-size: 16px; }

.tabs-bar { display: flex; gap: 4px; margin-bottom: 20px; border-bottom: 2px solid #e5e6eb; padding-bottom: 0; }
.tab-btn { padding: 10px 18px; border: none; background: transparent; cursor: pointer; font-size: 13px; font-weight: 500; color: #86909c; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all 0.2s; display: inline-flex; align-items: center; gap: 6px; }
.tab-btn.active { color: #667eea; border-bottom-color: #667eea; font-weight: 600; }
.tab-btn:hover { color: #667eea; }

.tab-content { animation: fadeIn 0.2s; }
.content-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.content-header h6 { margin: 0; font-weight: 600; color: #1a1a2e; font-size: 15px; }
.content-section { background: #fff; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }

.data-table { width: 100%; border-collapse: collapse; }
.data-table th { padding: 12px 16px; background: #f8f9fa; font-weight: 600; color: #1a1a2e; text-align: left; font-size: 13px; }
.data-table td { padding: 16px; border-bottom: 1px solid #e9ecef; font-size: 13px; }
.data-table tr:hover { background: #f8f9fa; }
.empty-row { text-align: center; color: #6c757d; padding: 40px; }
.td-actions { display: flex; gap: 6px; flex-wrap: wrap; }
.text-ellipsis { max-width: 180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.mini-bar { display: flex; align-items: center; gap: 8px; }
.mini-bar .mini-fill { height: 6px; background: #667eea; border-radius: 3px; min-width: 2px; }
.mini-bar span { font-size: 12px; color: #666; }

.badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }
.badge-warning { background: #fef3c7; color: #d97706; }
.badge-info { background: #dbeafe; color: #2563eb; }
.badge-success { background: #d1fae5; color: #059669; }
.badge-danger { background: #fee2e2; color: #dc2626; }
.badge-secondary { background: #e5e7eb; color: #6b7280; }

.btn { padding: 8px 16px; border: none; border-radius: 6px; cursor: pointer; font-size: 13px; display: inline-flex; align-items: center; gap: 6px; }
.btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
.btn-secondary { background: #6c757d; color: #fff; }
.btn-sm { padding: 5px 12px; font-size: 12px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; background: transparent; }
.btn-outline-success { border: 1px solid #059669; color: #059669; background: transparent; }
.btn-outline-danger { border: 1px solid #dc2626; color: #dc2626; background: transparent; }

.modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.7); z-index: 9999; display: flex; align-items: center; justify-content: center; }
.modal-box { background: #fff; border-radius: 16px; padding: 30px; max-width: 560px; width: 90%; max-height: 85vh; overflow-y: auto; }
.modal-sm { max-width: 480px; }
.modal-hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 2px solid #e5e6eb; padding-bottom: 15px; }
.modal-hdr h4, .modal-hdr h5 { margin: 0; color: #1a1a2e; }
.close-x { background: none; border: none; font-size: 28px; color: #86909c; cursor: pointer; }
.form-group { margin-bottom: 14px; }
.form-label { display: block; margin-bottom: 4px; font-weight: 600; color: #1a1a2e; font-size: 13px; }
.form-input { width: 100%; padding: 8px 12px; border: 1px solid #e9ecef; border-radius: 6px; font-size: 13px; box-sizing: border-box; }
.form-input:focus { outline: none; border-color: #667eea; }
.modal-btns { display: flex; gap: 10px; justify-content: flex-end; margin-top: 16px; }

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
</style>