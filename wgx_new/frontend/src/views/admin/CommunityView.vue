<template>
  <div class="community-page">
    <div class="section-header">
      <h2 class="page-title">小区管理</h2>
      <div class="header-actions">
        <input v-model="keyword" class="search-input" placeholder="搜索小区..." @keyup.enter="fetchList" />
        <select v-model="statusFilter" class="filter-select" @change="fetchList">
          <option value="">全部状态</option>
          <option value="active">启用</option>
          <option value="inactive">停用</option>
        </select>
        <button class="btn btn-primary" @click="showCreateModal = true"><i class="bi bi-plus-circle"></i> 新增小区</button>
      </div>
    </div>

    <div class="table-responsive">
      <table class="data-table">
        <thead><tr><th>小区名称</th><th>地址</th><th>建成年代</th><th>项目数</th><th>设施数</th><th>AI功能</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-for="c in items" :key="c.id">
            <td><strong>{{ c.name }}</strong></td>
            <td>{{ c.address }}</td>
            <td>{{ c.build_year || '未知' }}</td>
            <td>{{ c.project_count ?? '-' }}</td>
            <td>{{ c.facility_count ?? '-' }}</td>
            <td>
              <button class="btn btn-sm btn-success" @click="aiPlan(c)"><i class="bi bi-magic"></i> AI推荐方案</button>
              <button class="btn btn-sm btn-info" @click="aiReport(c)"><i class="bi bi-file-earmark-text"></i> AI生成报告</button>
            </td>
            <td>
              <router-link :to="'/cim/map/' + c.id" class="btn btn-sm btn-outline-primary"><i class="bi bi-eye"></i> CIM视图</router-link>
              <button class="btn btn-sm btn-outline-secondary" @click="editCommunity(c)"><i class="bi bi-pencil"></i> 编辑</button>
            </td>
          </tr>
          <tr v-if="items.length === 0"><td colspan="7" class="empty-row">暂无小区数据</td></tr>
        </tbody>
      </table>
    </div>

    <div class="pagination-bar">
      <button :disabled="page <= 1" @click="page--; fetchList()">上一页</button>
      <span v-for="p in total_pages" :key="p" :class="{ active: p === page }" @click="page = p; fetchList()">{{ p }}</span>
      <button :disabled="page >= total_pages" @click="page++; fetchList()">下一页</button>
    </div>

    <!-- 编辑/新建弹窗 -->
    <div v-if="showCreateModal || editingCommunity" class="modal-overlay" @click.self="closeModal">
      <div class="modal-box">
        <h3>{{ editingCommunity ? '编辑小区' : '新增小区' }}</h3>
        <div class="form-group"><label>名称</label><input v-model="form.name" required /></div>
        <div class="form-group"><label>地址</label><input v-model="form.address" /></div>
        <div class="form-group"><label>城市</label><input v-model="form.city" /></div>
        <div class="form-group"><label>辖区</label><input v-model="form.district" /></div>
        <div class="form-group"><label>面积 (㎡)</label><input v-model.number="form.area_size" type="number" /></div>
        <div class="form-group"><label>人口</label><input v-model.number="form.population" type="number" /></div>
        <div class="form-group"><label>楼栋数</label><input v-model.number="form.buildings" type="number" /></div>
        <div class="form-group"><label>描述</label><textarea v-model="form.description" rows="3"></textarea></div>
        <div class="form-group"><label>状态</label><select v-model="form.status"><option value="active">启用</option><option value="inactive">停用</option></select></div>
        <div class="modal-btns">
          <button class="btn btn-primary" @click="submitForm">{{ editingCommunity ? '保存' : '创建' }}</button>
          <button class="btn btn-secondary" @click="closeModal">取消</button>
        </div>
      </div>
    </div>

    <!-- AI方案弹窗 -->
    <div v-if="aiModal.visible" class="modal-overlay" @click.self="aiModal.visible = false">
      <div class="modal-box" style="max-width:780px">
        <div class="modal-hdr"><h4><i class="bi bi-magic"></i> AI推荐改造方案</h4><button class="close-x" @click="aiModal.visible = false">&times;</button></div>
        <div v-if="aiModal.loading" class="loading-block"><i class="bi bi-hourglass-split spin"></i><p>AI生成改造方案中...</p></div>
        <div v-else-if="aiModal.data" class="ai-plan">
          <div class="plan-summary">
            <div><h5>{{ aiModal.data.plan_name }}</h5><p>📍 {{ aiModal.communityName }}</p></div>
            <span :class="'priority-tag ' + aiModal.data.priority_level">优先级：{{ aiModal.data.priority_level }}</span>
          </div>
          <div class="plan-grid">
            <div><div class="num">¥{{ (aiModal.data.estimated_budget / 10000).toFixed(1) }}万</div><small>预估预算</small></div>
            <div><div class="num">{{ aiModal.data.implementation_period }}</div><small>实施周期</small></div>
          </div>
          <h5><i class="bi bi-tools"></i> 改造项目 ({{ aiModal.data.renovation_items?.length || 0 }}个)</h5>
          <div v-for="(item, i) in aiModal.data.renovation_items" :key="i" class="renovation-item" :class="'border-' + item.priority">
            <div class="renovation-hdr"><strong>{{ i+1 }}. {{ item.item }}</strong><span :class="'priority-sm ' + item.priority">{{ item.priority }}优先级</span></div>
            <p>{{ item.description }}</p><div class="budget">预算：¥{{ (item.budget / 10000).toFixed(1) }}万</div>
          </div>
          <div class="benefits"><h5><i class="bi bi-check-circle"></i> 预期效益</h5><span v-for="b in aiModal.data.expected_benefits" :key="b" class="benefit-tag">✓ {{ b }}</span></div>
          <div class="risks"><h5><i class="bi bi-exclamation-triangle"></i> 风险与应对</h5><div v-for="r in aiModal.data.risks_and_solutions" :key="r.risk" class="risk-item"><strong>⚠️ {{ r.risk }}</strong><span>✅ {{ r.solution }}</span></div></div>
          <div class="ai-summary"><strong>📝 AI总结</strong><p>{{ aiModal.data.ai_summary }}</p></div>
        </div>
      </div>
    </div>

    <!-- AI报告弹窗 -->
    <div v-if="reportModal.visible" class="modal-overlay" @click.self="reportModal.visible = false">
      <div class="modal-box" style="max-width:780px">
        <div class="modal-hdr"><div><h4><i class="bi bi-file-earmark-text"></i> {{ reportModal.data?.title }}</h4><small>📍 {{ reportModal.communityName }} | {{ reportTypeName(reportModal.data?.report_type) }} | {{ reportModal.data?.generated_at }}</small></div><button class="close-x" @click="reportModal.visible = false">&times;</button></div>
        <div v-if="reportModal.loading" class="loading-block"><i class="bi bi-file-earmark-text spin"></i><p>AI生成报告中...</p></div>
        <div v-else-if="reportModal.data">
          <div class="report-cards"><div class="rcard blue"><div class="num">{{ reportModal.data.community_overview.total_projects }}</div><small>总项目数</small></div><div class="rcard green"><div class="num">{{ reportModal.data.community_overview.completed_projects }}</div><small>已完成</small></div><div class="rcard orange"><div class="num">¥{{ (reportModal.data.project_summary.total_investment / 10000).toFixed(1) }}万</div><small>总投资</small></div><div class="rcard gray"><div class="num">{{ (reportModal.data.project_summary.planning || 0) + (reportModal.data.project_summary.construction || 0) }}</div><small>进行中</small></div></div>
          <div><h5><i class="bi bi-trophy"></i> 主要成就</h5><div v-for="a in reportModal.data.key_achievements" :key="a" class="ach">✅ {{ a }}</div></div>
          <div><h5><i class="bi bi-exclamation-circle"></i> 待解决问题</h5><div v-for="i in reportModal.data.pending_issues" :key="i" class="issue">⚠️ {{ i }}</div></div>
          <div><h5><i class="bi bi-arrow-right-circle"></i> 下一步计划</h5><div v-for="s in reportModal.data.next_steps" :key="s" class="step">📌 {{ s }}</div></div>
          <div class="ai-summary"><strong>📝 AI总结</strong><p>{{ reportModal.data.ai_summary }}</p></div>
          <div class="print-block"><button class="btn btn-secondary" @click="window.print()"><i class="bi bi-printer"></i> 打印报告</button></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { communityApi } from '@/api'

const keyword = ref('')
const statusFilter = ref('')
const items = ref<any[]>([])
const page = ref(1)
const total_pages = ref(1)

const showCreateModal = ref(false)
const editingCommunity = ref<any>(null)
const form = reactive({ name:'', address:'', city:'', district:'', area_size:0, population:0, buildings:0, description:'', status:'active' })

const aiModal = reactive({ visible:false, loading:false, data:null as any, communityName:'' })
const reportModal = reactive({ visible:false, loading:false, data:null as any, communityName:'' })

async function fetchList() {
  const r = await communityApi.list({ page: page.value, keyword: keyword.value, status: statusFilter.value })
  const d = r.data?.data || r.data
  items.value = d?.items || d?.results || []
  total_pages.value = d?.total_pages || Math.ceil((d?.total || 0) / 10) || 1
}
onMounted(fetchList)

function editCommunity(c: any) {
  editingCommunity.value = c
  form.name = c.name; form.address = c.address; form.city = c.city; form.district = c.district
  form.area_size = c.area_size; form.population = c.population; form.buildings = c.buildings
  form.description = c.description; form.status = c.status
  showCreateModal.value = true
}
function closeModal() { showCreateModal.value = false; editingCommunity.value = null; resetForm() }
function resetForm() { form.name=''; form.address=''; form.city=''; form.district=''; form.area_size=0; form.population=0; form.buildings=0; form.description=''; form.status='active' }
async function submitForm() {
  if (editingCommunity.value) await communityApi.update(editingCommunity.value.id, form)
  else await communityApi.create(form)
  closeModal(); fetchList()
}

async function aiPlan(c: any) {
  if (!confirm(`🤖 确定要为【${c.name}】生成AI改造方案吗？`)) return
  aiModal.visible = true; aiModal.loading = true; aiModal.data = null; aiModal.communityName = c.name
  try { const r = await communityApi.aiPlan(c.id); aiModal.data = r.data.plan || r.data.data; aiModal.loading = false }
  catch { aiModal.loading = false; alert('AI方案生成失败') }
}
async function aiReport(c: any) {
  if (!confirm(`📄 确定要为【${c.name}】生成AI改造报告吗？`)) return
  reportModal.visible = true; reportModal.loading = true; reportModal.data = null; reportModal.communityName = c.name
  try { const r = await communityApi.aiReport(c.id, { report_type: 'comprehensive' }); reportModal.data = r.data.report || r.data.data; reportModal.loading = false }
  catch { reportModal.loading = false; alert('AI报告生成失败') }
}
function reportTypeName(t: string) { return ({ comprehensive: '综合报告', progress: '进度报告', financial: '资金报告', facility: '设施报告' } as any)[t] || '综合报告' }
</script>

<style scoped>
.community-page { padding: 0; }
.section-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; flex-wrap:wrap; gap:10px; }
.page-title { font-size:20px; font-weight:700; color:#1a1a2e; margin:0; }
.header-actions { display:flex; gap:10px; align-items:center; }
.search-input { padding:8px 14px; border:1px solid #e9ecef; border-radius:6px; } .filter-select { padding:8px 12px; border:1px solid #e9ecef; border-radius:6px; }
.data-table { width:100%; } .data-table th { padding:12px 16px; background:#f8f9fa; font-weight:600; color:#1a1a2e; } .data-table td { padding:16px; border-bottom:1px solid #e9ecef; } .data-table tr:hover { background:#f8f9fa; }
.btn { padding:8px 16px; border:none; border-radius:6px; cursor:pointer; font-size:13px; } .btn-primary { background:linear-gradient(135deg,#667eea,#764ba2); color:#fff; } .btn-secondary { background:#6c757d; color:#fff; } .btn-success { background:#10b981; color:#fff; } .btn-info { background:#165DFF; color:#fff; } .btn-sm { padding:5px 12px; font-size:12px; } .btn-outline-primary { border:1px solid #667eea; color:#667eea; background:transparent; } .btn-outline-secondary { border:1px solid #6c757d; color:#6c757d; background:transparent; }
.empty-row { text-align:center; color:#6c757d; padding:40px; }
.pagination-bar { display:flex; justify-content:center; gap:8px; margin-top:20px; } .pagination-bar button, .pagination-bar span { padding:6px 14px; border:1px solid #e9ecef; border-radius:6px; cursor:pointer; background:#fff; } .pagination-bar .active { background:#667eea; color:#fff; border-color:#667eea; }
.modal-overlay { position:fixed; top:0;left:0;right:0;bottom:0; background:rgba(0,0,0,0.7); z-index:9999; display:flex; align-items:center; justify-content:center; } .modal-box { background:#fff; border-radius:16px; padding:30px; max-width:600px; width:90%; max-height:85vh; overflow-y:auto; } .modal-hdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; border-bottom:2px solid #E5E6EB; padding-bottom:15px; } .close-x { background:none; border:none; font-size:28px; color:#86909C; cursor:pointer; }
.form-group { margin-bottom:14px; } .form-group label { display:block; margin-bottom:4px; font-weight:600; color:#1a1a2e; } .form-group input,.form-group select,.form-group textarea { width:100%; padding:8px 12px; border:1px solid #e9ecef; border-radius:6px; }
.modal-btns { display:flex; gap:10px; justify-content:flex-end; margin-top:16px; }
.loading-block { text-align:center; padding:40px; } .spin { animation:spin 1s linear infinite; font-size:48px; display:block; margin-bottom:20px; }
.plan-summary { background:#F0FDF4; border-radius:12px; padding:20px; margin-bottom:20px; display:flex; justify-content:space-between; align-items:center; } .priority-tag { padding:6px 16px; border-radius:20px; font-weight:bold; font-size:14px; } .priority-tag.高 { background:#FEE2E2; color:#DC2626; } .priority-tag.中 { background:#FEF3C7; color:#D97706; } .priority-tag.低 { background:#D1FAE5; color:#059669; }
.plan-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:10px 0 20px; } .plan-grid > div { padding:10px; background:#fff; border-radius:8px; } .num { font-size:20px; font-weight:bold; color:#059669; }
.renovation-item { padding:15px; background:#F9FAFB; border-radius:10px; margin-bottom:10px; } .border-高 { border-left:3px solid #DC2626; } .border-中 { border-left:3px solid #D97706; } .border-低 { border-left:3px solid #059669; }
.renovation-hdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; } .priority-sm { padding:3px 12px; border-radius:12px; font-size:12px; } .priority-sm.高 { background:#FEE2E2; color:#DC2626; } .priority-sm.中 { background:#FEF3C7; color:#D97706; } .priority-sm.低 { background:#D1FAE5; color:#059669; }
.budget { font-size:14px; color:#059669; font-weight:bold; }
.benefits { margin-top:20px; } .benefit-tag { background:#D1FAE5; color:#059669; padding:6px 14px; border-radius:20px; font-size:13px; display:inline-block; margin:4px; }
.risks { margin-top:20px; } .risk-item { padding:12px; background:#FFFBEB; border-radius:8px; margin-bottom:8px; }
.ai-summary { margin-top:20px; padding:15px; background:#F3F4F6; border-radius:10px; } .ai-summary p { margin:8px 0 0 0; font-size:14px; color:#1D2129; }
.report-cards { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:20px; } .rcard { padding:15px; border-radius:10px; text-align:center; } .rcard.blue { background:#E8F3FF; } .rcard.green { background:#E8FFEA; } .rcard.orange { background:#FFF7E8; } .rcard.gray { background:#F7F8FA; } .rcard .num { font-size:24px; font-weight:bold; } .rcard.blue .num { color:#165DFF; } .rcard.green .num { color:#00B42A; } .rcard.orange .num { color:#FF7D00; } .rcard.gray .num { color:#165DFF; }
.ach { padding:12px 15px; background:#E8FFEA; border-radius:8px; margin-bottom:8px; border-left:3px solid #00B42A; } .issue { padding:12px 15px; background:#FFF7E8; border-radius:8px; margin-bottom:8px; border-left:3px solid #FF7D00; } .step { padding:12px 15px; background:#E8F3FF; border-radius:8px; margin-bottom:8px; border-left:3px solid #165DFF; }
.print-block { margin-top:20px; text-align:center; }
@keyframes spin { from { transform:rotate(0deg) } to { transform:rotate(360deg) } }
</style>