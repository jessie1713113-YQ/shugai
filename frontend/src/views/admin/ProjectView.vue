<template>
  <div class="project-page">
    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon stat-icon-total"><i class="bi bi-kanban"></i></div>
        <div><h3>{{ stats.total }}</h3><p>项目总数</p></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-icon-planning"><i class="bi bi-clock"></i></div>
        <div><h3>{{ stats.planning }}</h3><p>规划中</p></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-icon-construction"><i class="bi bi-tools"></i></div>
        <div><h3>{{ stats.construction }}</h3><p>施工中</p></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-icon-completed"><i class="bi bi-check-circle"></i></div>
        <div><h3>{{ stats.completed }}</h3><p>已完成</p></div>
      </div>
    </div>

    <!-- 项目类型统计 -->
    <div class="content-section">
      <div class="section-header">
        <h5><i class="bi bi-bar-chart-line"></i> 项目类型统计</h5>
      </div>
      <div class="table-responsive">
        <table class="data-table">
          <thead><tr><th>项目类型</th><th>数量</th><th>总预算(万元)</th><th>占比</th></tr></thead>
          <tbody>
            <tr v-for="item in typeStats" :key="item.type">
              <td>{{ item.type_display }}</td>
              <td>{{ item.count }}</td>
              <td>{{ (item.total_budget / 10000).toFixed(2) }}</td>
              <td>
                <div class="progress-bar-wrap">
                  <div class="progress-fill" :style="{ width: (stats.total ? (item.count / stats.total * 100) : 0) + '%' }"></div>
                </div>
                <small>{{ stats.total ? (item.count / stats.total * 100).toFixed(1) : 0 }}%</small>
              </td>
            </tr>
            <tr v-if="typeStats.length === 0"><td colspan="4" class="empty-row">暂无数据</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 项目列表 -->
    <div class="content-section">
      <div class="section-header">
        <h5><i class="bi bi-list"></i> 项目列表</h5>
        <button class="btn btn-primary" @click="openDialog()"><i class="bi bi-plus"></i> 添加项目</button>
      </div>
      <div class="table-responsive">
        <table class="data-table">
          <thead><tr><th>项目名称</th><th>所属小区</th><th>类型</th><th>预算</th><th>进度</th><th>操作</th></tr></thead>
          <tbody>
            <tr v-for="row in list" :key="row.id">
              <td><strong>{{ row.name }}</strong></td>
              <td>{{ row.community_name || row.community?.name }}</td>
              <td><span class="badge badge-info">{{ row.project_type_display || row.project_type }}</span></td>
              <td>¥{{ row.budget || '未设置' }}</td>
              <td>
                <span :class="'badge badge-' + progressBadge(row.progress)">{{ progressText(row.progress) }}</span>
              </td>
              <td>
                <button class="btn btn-sm btn-outline-primary" @click="openDialog(row)"><i class="bi bi-pencil"></i> 编辑</button>
                <button class="btn btn-sm btn-outline-danger" @click="handleDelete(row.id)"><i class="bi bi-trash"></i> 删除</button>
              </td>
            </tr>
            <tr v-if="list.length === 0"><td colspan="6" class="empty-row">暂无项目数据</td></tr>
          </tbody>
        </table>
      </div>

      <!-- 分页 -->
      <div class="pagination-bar" v-if="totalPages > 1">
        <button :disabled="page <= 1" @click="page--; fetchList()">上一页</button>
        <span v-for="p in totalPages" :key="p" :class="{ active: p === page }" @click="page = p; fetchList()">{{ p }}</span>
        <button :disabled="page >= totalPages" @click="page++; fetchList()">下一页</button>
      </div>
    </div>

    <!-- 弹窗 -->
    <div v-if="visible" class="modal-overlay" @click.self="closeDialog">
      <div class="modal-box">
        <div class="modal-hdr">
          <h4>{{ isEdit ? '编辑项目' : '新增项目' }}</h4>
          <button class="close-x" @click="closeDialog">&times;</button>
        </div>
        <div class="form-group">
          <label>项目名称 <span class="text-danger">*</span></label>
          <input class="form-input" v-model="form.name" placeholder="请输入项目名称" />
        </div>
        <div class="form-group">
          <label>所属小区 <span class="text-danger">*</span></label>
          <select class="form-input" v-model.number="form.community_id">
            <option :value="null" disabled>请选择小区</option>
            <option v-for="c in communities" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>项目类型 <span class="text-danger">*</span></label>
          <select class="form-input" v-model="form.project_type">
            <option value="elevator">加装电梯</option>
            <option value="pipeline">管道改造</option>
            <option value="facade">外立面改造</option>
            <option value="landscape">景观提升</option>
            <option value="parking">停车设施</option>
            <option value="security">安防系统</option>
            <option value="energy">节能改造</option>
            <option value="other">其他</option>
          </select>
        </div>
        <div class="form-group">
          <label>预算(元)</label>
          <input type="number" class="form-input" v-model.number="form.budget" min="0" />
        </div>
        <div class="form-group">
          <label>进度</label>
          <select class="form-input" v-model="form.progress">
            <option value="planning">规划中</option>
            <option value="construction">施工中</option>
            <option value="completed">已完成</option>
          </select>
        </div>
        <div class="form-group">
          <label>开始日期</label>
          <input type="date" class="form-input" v-model="form.start_date" />
        </div>
        <div class="form-group">
          <label>结束日期</label>
          <input type="date" class="form-input" v-model="form.end_date" />
        </div>
        <div class="form-group">
          <label>描述</label>
          <textarea class="form-input" v-model="form.description" rows="3"></textarea>
        </div>
        <div class="modal-btns">
          <button class="btn btn-primary" @click="handleSave">保存</button>
          <button class="btn btn-secondary" @click="closeDialog">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { projectApi, communityApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const list = ref<any[]>([])
const communities = ref<any[]>([])
const typeStats = ref<any[]>([])
const visible = ref(false)
const isEdit = ref(false)
const page = ref(1)
const pageSize = ref(10)
const totalPages = ref(1)
const total = ref(0)

const stats = reactive({ total: 0, planning: 0, construction: 0, completed: 0 })

const form = reactive({
  name: '', community_id: null as any, project_type: 'elevator',
  budget: 0, progress: 'planning', start_date: '', end_date: '', description: ''
})

let editingId: number | null = null

function resetForm() {
  editingId = null; isEdit.value = false
  form.name = ''; form.community_id = null; form.project_type = 'elevator'
  form.budget = 0; form.progress = 'planning'; form.start_date = ''; form.end_date = ''; form.description = ''
}

function openDialog(row?: any) {
  resetForm()
  if (row) {
    isEdit.value = true; editingId = row.id
    form.name = row.name; form.community_id = row.community_id || row.community?.id
    form.project_type = row.project_type || 'elevator'; form.budget = row.budget || 0
    form.progress = row.progress || 'planning'; form.start_date = row.start_date || ''
    form.end_date = row.end_date || ''; form.description = row.description || ''
  }
  visible.value = true
}

function closeDialog() { visible.value = false; resetForm() }

function progressBadge(p: string) {
  if (p === 'completed') return 'success'
  if (p === 'construction') return 'info'
  return 'warning'
}

function progressText(p: string) {
  const map: Record<string, string> = { planning: '规划中', construction: '施工中', completed: '已完成' }
  return map[p] || p
}

const projectTypeDisplay: Record<string, string> = {
  elevator: '加装电梯', pipeline: '管道改造', facade: '外立面改造',
  landscape: '景观提升', parking: '停车设施', security: '安防系统',
  energy: '节能改造', other: '其他'
}

async function fetchList() {
  const [pr, cr] = await Promise.all([
    projectApi.list({ page: page.value, page_size: pageSize.value }),
    communityApi.all()
  ])
  const d = pr.data?.data || pr.data
  list.value = d?.items || d?.results || []
  total.value = d?.total || list.value.length
  totalPages.value = d?.total_pages || Math.ceil(total.value / pageSize.value) || 1
  communities.value = cr.data?.data || []

  // 计算统计
  stats.total = total.value
  stats.planning = list.value.filter(r => r.progress === 'planning').length
  stats.construction = list.value.filter(r => r.progress === 'construction').length
  stats.completed = list.value.filter(r => r.progress === 'completed').length

  // 项目类型统计
  const typeMap: Record<string, { count: number; total_budget: number }> = {}
  list.value.forEach(r => {
    const t = r.project_type || 'other'
    if (!typeMap[t]) typeMap[t] = { count: 0, total_budget: 0 }
    typeMap[t].count++
    typeMap[t].total_budget += Number(r.budget || 0)
  })
  typeStats.value = Object.entries(typeMap).map(([type, val]) => ({
    type, type_display: projectTypeDisplay[type] || type, ...val
  }))
}

async function handleSave() {
  if (!form.name.trim()) { ElMessage.warning('请输入项目名称'); return }
  if (!form.community_id) { ElMessage.warning('请选择小区'); return }
  isEdit.value ? await projectApi.update(editingId!, form) : await projectApi.create(form)
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  closeDialog(); fetchList()
}

async function handleDelete(id: number) {
  await ElMessageBox.confirm('确定删除该项目？', '提示', { type: 'warning' })
  await projectApi.delete(id)
  ElMessage.success('删除成功')
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.project-page { padding: 0; }
.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 24px; }
.stat-card { background: #fff; border-radius: 12px; padding: 20px; display: flex; align-items: center; gap: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.stat-card h3 { margin: 0 0 4px; font-size: 28px; font-weight: 700; }
.stat-card p { margin: 0; color: #6c757d; font-size: 14px; }
.stat-icon { width: 52px; height: 52px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; color: #fff; }
.stat-icon-total { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-icon-planning { background: linear-gradient(135deg, #f093fb, #f5576c); }
.stat-icon-construction { background: linear-gradient(135deg, #4facfe, #00f2fe); }
.stat-icon-completed { background: linear-gradient(135deg, #43e97b, #38f9d7); }

.content-section { background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.section-header h5 { margin: 0; font-weight: 600; color: #1a1a2e; font-size: 16px; }

.data-table { width: 100%; border-collapse: collapse; }
.data-table th { padding: 12px 16px; background: #f8f9fa; font-weight: 600; color: #1a1a2e; text-align: left; font-size: 13px; }
.data-table td { padding: 16px; border-bottom: 1px solid #e9ecef; font-size: 13px; }
.data-table tr:hover { background: #f8f9fa; }
.empty-row { text-align: center; color: #6c757d; padding: 40px; }

.badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }
.badge-info { background: #e8f4fd; color: #0d6efd; }
.badge-success { background: #d1fae5; color: #059669; }
.badge-warning { background: #fef3c7; color: #d97706; }

.progress-bar-wrap { height: 8px; background: #e9ecef; border-radius: 4px; overflow: hidden; margin-bottom: 4px; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #667eea, #764ba2); border-radius: 4px; }

.pagination-bar { display: flex; justify-content: center; gap: 8px; margin-top: 20px; }
.pagination-bar button, .pagination-bar span { padding: 6px 14px; border: 1px solid #e9ecef; border-radius: 6px; cursor: pointer; background: #fff; }
.pagination-bar .active { background: #667eea; color: #fff; border-color: #667eea; }
.pagination-bar button:disabled { opacity: 0.5; cursor: not-allowed; }

.btn { padding: 8px 16px; border: none; border-radius: 6px; cursor: pointer; font-size: 13px; display: inline-flex; align-items: center; gap: 6px; }
.btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
.btn-secondary { background: #6c757d; color: #fff; }
.btn-sm { padding: 5px 12px; font-size: 12px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; background: transparent; }
.btn-outline-danger { border: 1px solid #dc3545; color: #dc3545; background: transparent; }

.modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.7); z-index: 9999; display: flex; align-items: center; justify-content: center; }
.modal-box { background: #fff; border-radius: 16px; padding: 30px; max-width: 600px; width: 90%; max-height: 85vh; overflow-y: auto; }
.modal-hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 2px solid #e5e6eb; padding-bottom: 15px; }
.modal-hdr h4 { margin: 0; color: #1a1a2e; }
.close-x { background: none; border: none; font-size: 28px; color: #86909c; cursor: pointer; }
.form-group { margin-bottom: 14px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 600; color: #1a1a2e; font-size: 13px; }
.form-input { width: 100%; padding: 8px 12px; border: 1px solid #e9ecef; border-radius: 6px; font-size: 13px; }
.form-input:focus { outline: none; border-color: #667eea; }
.text-danger { color: #dc3545; }
.modal-btns { display: flex; gap: 10px; justify-content: flex-end; margin-top: 16px; }
</style>