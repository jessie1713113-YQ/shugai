<template>
  <div class="page-container">
    <div class="page-header">
      <h3>工程合同管理</h3>
      <button class="btn btn-primary" @click="showDialog = true; editMode = false; formData = {}">
        <i class="bi bi-plus-lg"></i> 新增合同
      </button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <div class="filter-item">
        <label>项目筛选：</label>
        <select v-model="filters.project_id" @change="fetchList">
          <option value="">全部项目</option>
          <option v-for="p in projectList" :key="p.id" :value="p.id">{{ p.name }}</option>
        </select>
      </div>
      <div class="filter-item">
        <label>状态：</label>
        <select v-model="filters.status_filter" @change="fetchList">
          <option value="">全部状态</option>
          <option value="draft">草稿</option>
          <option value="active">生效中</option>
          <option value="completed">已完成</option>
          <option value="cancelled">已取消</option>
        </select>
      </div>
      <div class="filter-item">
        <label>搜索：</label>
        <input type="text" v-model="filters.keyword" placeholder="合同编号/名称" @keyup.enter="fetchList" />
        <button class="btn btn-sm btn-primary" @click="fetchList">搜索</button>
      </div>
    </div>

    <!-- 表格 -->
    <div class="card">
      <div class="card-body">
        <div v-if="list.length" class="table-responsive">
          <table class="table">
            <thead>
              <tr>
                <th>合同编号</th>
                <th>合同名称</th>
                <th>甲方</th>
                <th>乙方</th>
                <th>金额 (元)</th>
                <th>签订日期</th>
                <th>项目名称</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td class="contract-no">{{ item.contract_no }}</td>
                <td>{{ item.name }}</td>
                <td>{{ item.party_a }}</td>
                <td>{{ item.party_b }}</td>
                <td class="amount">¥{{ formatAmount(item.amount) }}</td>
                <td>{{ formatDate(item.sign_date) }}</td>
                <td>{{ item.project_name || '-' }}</td>
                <td>
                  <span class="badge" :class="statusClass(item.status)">
                    {{ statusText(item.status) }}
                  </span>
                </td>
                <td>
                  <button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)" title="编辑">
                    <i class="bi bi-pencil"></i>
                  </button>
                  <button class="btn btn-sm btn-outline-danger" @click="del(item.id)" title="删除">
                    <i class="bi bi-trash"></i>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="empty-state">暂无合同数据</div>

        <!-- 分页 -->
        <div v-if="total > pageSize" class="pagination">
          <button :disabled="currentPage === 1" @click="changePage(currentPage - 1)">上一页</button>
          <span class="page-info">第 {{ currentPage }} / {{ Math.ceil(total / pageSize) }} 页，共 {{ total }} 条</span>
          <button :disabled="currentPage >= Math.ceil(total / pageSize)" @click="changePage(currentPage + 1)">下一页</button>
        </div>
      </div>
    </div>

    <!-- 新增/编辑对话框 -->
    <div v-if="showDialog" class="modal-overlay" @click.self="showDialog = false">
      <div class="modal-dialog">
        <div class="modal-header">
          <h4>{{ editMode ? '编辑合同' : '新增合同' }}</h4>
          <button class="btn-close" @click="showDialog = false">×</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="submitForm">
            <div class="form-group">
              <label>合同编号 *</label>
              <input type="text" v-model="formData.contract_no" required placeholder="如：HT2024001" />
            </div>
            <div class="form-group">
              <label>合同名称 *</label>
              <input type="text" v-model="formData.name" required placeholder="请输入合同名称" />
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>甲方（发包方）*</label>
                <input type="text" v-model="formData.party_a" required />
              </div>
              <div class="form-group">
                <label>乙方（承包方）*</label>
                <input type="text" v-model="formData.party_b" required />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>合同金额 (元) *</label>
                <input type="number" step="0.01" v-model.number="formData.amount" required />
              </div>
              <div class="form-group">
                <label>状态</label>
                <select v-model="formData.status">
                  <option value="draft">草稿</option>
                  <option value="active">生效中</option>
                  <option value="completed">已完成</option>
                  <option value="cancelled">已取消</option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>签订日期</label>
                <input type="date" v-model="signDateStr" />
              </div>
              <div class="form-group">
                <label>开工日期</label>
                <input type="date" v-model="startDateStr" />
              </div>
              <div class="form-group">
                <label>竣工日期</label>
                <input type="date" v-model="endDateStr" />
              </div>
            </div>
            <div class="form-group">
              <label>关联项目</label>
              <select v-model="formData.project_id">
                <option value="">不关联</option>
                <option v-for="p in projectList" :key="p.id" :value="p.id">{{ p.name }}</option>
              </select>
            </div>
            <div class="form-group">
              <label>合同描述</label>
              <textarea v-model="formData.description" rows="3"></textarea>
            </div>
            <div class="form-actions">
              <button type="button" class="btn btn-secondary" @click="showDialog = false">取消</button>
              <button type="submit" class="btn btn-primary">{{ editMode ? '保存' : '创建' }}</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { managementApi, projectApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const list = ref<any[]>([])
const projectList = ref<any[]>([])
const filters = ref({ project_id: '', status_filter: '', keyword: '' })
const showDialog = ref(false)
const editMode = ref(false)
const formData = ref<any>({})
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 日期字符串绑定
const signDateStr = computed({
  get: () => formData.value.sign_date ? new Date(formData.value.sign_date).toISOString().split('T')[0] : '',
  set: (v) => { formData.value.sign_date = v ? new Date(v) : null }
})
const startDateStr = computed({
  get: () => formData.value.start_date ? new Date(formData.value.start_date).toISOString().split('T')[0] : '',
  set: (v) => { formData.value.start_date = v ? new Date(v) : null }
})
const endDateStr = computed({
  get: () => formData.value.end_date ? new Date(formData.value.end_date).toISOString().split('T')[0] : '',
  set: (v) => { formData.value.end_date = v ? new Date(v) : null }
})

function statusClass(s: string) {
  const map: Record<string, string> = {
    draft: 'bg-secondary',
    active: 'bg-success',
    completed: 'bg-info',
    cancelled: 'bg-danger'
  }
  return map[s] || 'bg-secondary'
}

function statusText(s: string) {
  const map: Record<string, string> = {
    draft: '草稿',
    active: '生效中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[s] || '草稿'
}

function formatAmount(amount: number) {
  return amount.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function formatDate(date: string | null) {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('zh-CN')
}

async function fetchProjects() {
  try {
    const res = await projectApi.all()
    projectList.value = res.data?.data || []
  } catch (e) {
    projectList.value = []
  }
}

async function fetchList() {
  currentPage.value = 1
  const params = {
    page: currentPage.value,
    page_size: pageSize.value,
    ...filters.value
  }
  try {
    const res = await managementApi.contractList(params)
    // 后端返回格式：{total, page, page_size, total_pages, items}
    list.value = res.data?.items || res.data?.data || res.data?.results || []
    total.value = res.data?.total || list.value.length
  } catch {
    list.value = []
    total.value = 0
  }
}

function changePage(page: number) {
  currentPage.value = page
  const params = {
    page: currentPage.value,
    page_size: pageSize.value,
    ...filters.value
  }
  managementApi.contractList(params).then(res => {
    // 后端返回格式：{total, page, page_size, total_pages, items}
    list.value = res.data?.items || res.data?.data || res.data?.results || []
    total.value = res.data?.total || list.value.length
  }).catch(() => {})
}

function editItem(item: any) {
  editMode.value = true
  formData.value = { ...item }
  showDialog.value = true
}

async function submitForm() {
  if (!formData.value.contract_no) {
    ElMessage.warning('请输入合同编号')
    return
  }
  if (!formData.value.name) {
    ElMessage.warning('请输入合同名称')
    return
  }
  if (!formData.value.party_a) {
    ElMessage.warning('请输入甲方')
    return
  }
  if (!formData.value.party_b) {
    ElMessage.warning('请输入乙方')
    return
  }
  if (!formData.value.amount || formData.value.amount <= 0) {
    ElMessage.warning('请输入有效金额')
    return
  }

  // 准备提交数据，将日期对象转换为字符串格式
  const submitData: any = { ...formData.value }
  if (submitData.sign_date instanceof Date) {
    submitData.sign_date = submitData.sign_date.toISOString().split('T')[0]
  }
  if (submitData.start_date instanceof Date) {
    submitData.start_date = submitData.start_date.toISOString().split('T')[0]
  }
  if (submitData.end_date instanceof Date) {
    submitData.end_date = submitData.end_date.toISOString().split('T')[0]
  }

  try {
    if (editMode.value) {
      await managementApi.contractUpdate(formData.value.id, submitData)
      ElMessage.success('更新成功')
    } else {
      await managementApi.contractCreate(submitData)
      ElMessage.success('创建成功')
    }
    showDialog.value = false
    fetchList()
  } catch (e) {
    // 错误已在拦截器处理
  }
}

async function del(id: number) {
  try {
    await ElMessageBox.confirm('确定要删除这个合同吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await managementApi.contractDelete(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch {
    // 取消或错误
  }
}

onMounted(() => {
  fetchList()
  fetchProjects()
})
</script>

<style scoped>
.page-container { max-width: 1400px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h3 { margin: 0; font-weight: 700; color: #1a1a2e; }
.filter-bar { display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; align-items: center; }
.filter-item { display: flex; align-items: center; gap: 8px; }
.filter-item label { font-size: 14px; color: #6c757d; }
.filter-item select, .filter-item input[type="text"] { padding: 8px 12px; border: 1px solid #dee2e6; border-radius: 6px; font-size: 14px; }
.card { background: #fff; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); border: none; }
.card-body { padding: 24px; }
.table { margin: 0; width: 100%; }
.table th { font-weight: 600; color: #6c757d; font-size: 13px; border-bottom: 2px solid #e9ecef; padding: 14px 12px; white-space: nowrap; }
.table td { padding: 12px; vertical-align: middle; color: #495057; font-size: 14px; }
.contract-no { font-weight: 600; color: #667eea; }
.amount { font-weight: 600; color: #1a1a2e; }
.badge { font-size: 12px; padding: 4px 10px; border-radius: 20px; }
.bg-success { background: #27ae60; color: #fff; }
.bg-warning { background: #f39c12; color: #fff; }
.bg-danger { background: #e74c3c; color: #fff; }
.bg-secondary { background: #6c757d; color: #fff; }
.bg-info { background: #17a2b8; color: #fff; }
.empty-state { text-align: center; padding: 60px; color: #adb5bd; }
.pagination { display: flex; justify-content: center; align-items: center; gap: 16px; margin-top: 20px; }
.pagination button { padding: 8px 16px; border: 1px solid #dee2e6; background: #fff; border-radius: 6px; cursor: pointer; }
.pagination button:disabled { opacity: 0.5; cursor: not-allowed; }
.page-info { font-size: 14px; color: #6c757d; }
.btn { padding: 10px 20px; border: none; border-radius: 10px; font-weight: 600; cursor: pointer; font-size: 14px; }
.btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
.btn-secondary { background: #6c757d; color: #fff; }
.btn-sm { padding: 4px 10px; font-size: 13px; border-radius: 8px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; background: transparent; }
.btn-outline-danger { border: 1px solid #e74c3c; color: #e74c3c; background: transparent; }
.me-1 { margin-right: 4px; }

.modal-overlay { 
  position: fixed; 
  inset: 0; 
  background: rgba(0,0,0,0.5); 
  display: flex; 
  align-items: center; 
  justify-content: center; 
  z-index: 2000;
  pointer-events: auto;
}
.modal-dialog { 
  background: #fff; 
  border-radius: 16px; 
  width: 90%; 
  max-width: 650px; 
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  pointer-events: auto;
}
.modal-header { 
  display: flex; 
  justify-content: space-between; 
  align-items: center; 
  padding: 20px 24px; 
  border-bottom: 1px solid #e9ecef;
  flex-shrink: 0;
}
.modal-header h4 { margin: 0; font-weight: 600; color: #1a1a2e; }
.btn-close { background: none; border: none; font-size: 24px; color: #6c757d; cursor: pointer; flex-shrink: 0; }
.modal-body { 
  padding: 24px;
  overflow-y: auto;
  flex: 1;
}
.modal-body::-webkit-scrollbar {
  width: 6px;
}
.modal-body::-webkit-scrollbar-thumb {
  background: #ccc;
  border-radius: 3px;
}
.form-group { margin-bottom: 16px; }
.form-group label { display: block; margin-bottom: 6px; font-weight: 500; color: #495057; font-size: 14px; }
.form-group input, .form-group select, .form-group textarea { width: 100%; padding: 10px 12px; border: 1px solid #dee2e6; border-radius: 8px; font-size: 14px; box-sizing: border-box; }
.form-group textarea { resize: vertical; }
.form-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; }
.form-actions { display: flex; justify-content: flex-end; gap: 12px; margin-top: 24px; flex-shrink: 0; }
</style>