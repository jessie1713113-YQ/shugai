<template>
  <div class="page-container">
    <div class="page-header">
      <h3>资金管理</h3>
      <button class="btn btn-primary" @click="showDialog = true; editMode = false; formData = {}">
        <i class="bi bi-plus-lg"></i> 新增资金记录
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
        <label>资金类型：</label>
        <select v-model="filters.fund_type" @change="fetchList">
          <option value="">全部类型</option>
          <option value="income">收入</option>
          <option value="expense">支出</option>
        </select>
      </div>
      <div class="filter-item">
        <label>状态：</label>
        <select v-model="filters.status_filter" @change="fetchList">
          <option value="">全部状态</option>
          <option value="pending">待审批</option>
          <option value="approved">已批准</option>
          <option value="rejected">已拒绝</option>
        </select>
      </div>
    </div>

    <!-- 表格 -->
    <div class="card">
      <div class="card-body">
        <div v-if="list.length" class="table-responsive">
          <table class="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>项目名称</th>
                <th>资金类型</th>
                <th>支出分类</th>
                <th>金额 (元)</th>
                <th>描述</th>
                <th>状态</th>
                <th>创建时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td>{{ item.id }}</td>
                <td>{{ getProjectName(item.project_id) }}</td>
                <td>
                  <span :class="item.fund_type === 'income' ? 'text-success' : 'text-danger'">
                    {{ item.fund_type === 'income' ? '收入' : '支出' }}
                  </span>
                </td>
                <td>{{ item.expense_type || '-' }}</td>
                <td class="amount">¥{{ formatAmount(item.amount) }}</td>
                <td>{{ item.description || '-' }}</td>
                <td>
                  <span class="badge" :class="statusClass(item.status)">
                    {{ statusText(item.status) }}
                  </span>
                </td>
                <td>{{ formatDate(item.created_at) }}</td>
                <td>
                  <button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)" title="编辑">
                    <i class="bi bi-pencil"></i>
                  </button>
                  <button v-if="item.status === 'pending'" class="btn btn-sm btn-outline-success me-1" @click="approveItem(item, 'approved')" title="批准">
                    <i class="bi bi-check-circle"></i>
                  </button>
                  <button v-if="item.status === 'pending'" class="btn btn-sm btn-outline-danger me-1" @click="approveItem(item, 'rejected')" title="拒绝">
                    <i class="bi bi-x-circle"></i>
                  </button>
                  <button class="btn btn-sm btn-outline-danger" @click="del(item.id)" title="删除">
                    <i class="bi bi-trash"></i>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="empty-state">暂无资金数据</div>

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
          <h4>{{ editMode ? '编辑资金记录' : '新增资金记录' }}</h4>
          <button class="btn-close" @click="showDialog = false">×</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="submitForm">
            <div class="form-group">
              <label>所属项目 *</label>
              <select v-model="formData.project_id" required>
                <option value="">请选择项目</option>
                <option v-for="p in projectList" :key="p.id" :value="p.id">{{ p.name }}</option>
              </select>
            </div>
            <div class="form-group">
              <label>资金类型 *</label>
              <select v-model="formData.fund_type" required>
                <option value="income">收入</option>
                <option value="expense">支出</option>
              </select>
            </div>
            <div class="form-group">
              <label>支出分类</label>
              <input type="text" v-model="formData.expense_type" placeholder="如：人工费、材料费等" />
            </div>
            <div class="form-group">
              <label>金额 (元) *</label>
              <input type="number" step="0.01" v-model.number="formData.amount" required />
            </div>
            <div class="form-group">
              <label>描述</label>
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
import { ref, onMounted } from 'vue'
import { managementApi, projectApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const list = ref<any[]>([])
const projectList = ref<any[]>([])
const filters = ref({ project_id: '', fund_type: '', status_filter: '' })
const showDialog = ref(false)
const editMode = ref(false)
const formData = ref<any>({})
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

function statusClass(s: string) {
  return s === 'approved' ? 'bg-success' : s === 'pending' ? 'bg-warning' : 'bg-danger'
}

function statusText(s: string) {
  return s === 'approved' ? '已批准' : s === 'pending' ? '待审批' : '已拒绝'
}

function formatAmount(amount: number) {
  return amount.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function formatDate(date: string | null) {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN', { 
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit'
  })
}

function getProjectName(projectId: number) {
  const p = projectList.value.find(x => x.id === projectId)
  return p ? p.name : '未知项目'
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
  // 过滤掉空值的筛选条件
  const params: any = {
    page: currentPage.value,
    page_size: pageSize.value,
  }
  if (filters.value.project_id) params.project_id = filters.value.project_id
  if (filters.value.fund_type) params.fund_type = filters.value.fund_type
  if (filters.value.status_filter) params.status_filter = filters.value.status_filter
  
  try {
    const res = await managementApi.fundList(params)
    console.log('资金列表响应:', res.data)
    // 后端返回格式：{total, page, page_size, total_pages, items}
    list.value = res.data?.items || res.data?.data || res.data?.results || []
    total.value = res.data?.total || list.value.length
    console.log('列表数据:', list.value, '总数:', total.value)
  } catch (e) {
    console.error('获取列表失败:', e)
    list.value = []
    total.value = 0
  }
}

function changePage(page: number) {
  currentPage.value = page
  const params: any = {
    page: currentPage.value,
    page_size: pageSize.value,
  }
  if (filters.value.project_id) params.project_id = filters.value.project_id
  if (filters.value.fund_type) params.fund_type = filters.value.fund_type
  if (filters.value.status_filter) params.status_filter = filters.value.status_filter
  
  managementApi.fundList(params).then(res => {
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
  if (!formData.value.project_id) {
    ElMessage.warning('请选择项目')
    return
  }
  if (!formData.value.fund_type) {
    ElMessage.warning('请选择资金类型')
    return
  }
  if (!formData.value.amount || formData.value.amount <= 0) {
    ElMessage.warning('请输入有效金额')
    return
  }

  try {
    if (editMode.value) {
      await managementApi.fundUpdate(formData.value.id, formData.value)
      ElMessage.success('更新成功')
    } else {
      await managementApi.fundCreate(formData.value)
      ElMessage.success('创建成功')
    }
    showDialog.value = false
    await fetchList()  // 等待列表刷新完成
    await fetchProjects()
  } catch (e) {
    console.error('提交失败:', e)
    // 错误已在拦截器处理
  }
}

async function approveItem(item: any, status: string) {
  try {
    await ElMessageBox.confirm(`确定要${status === 'approved' ? '批准' : '拒绝'}这条资金记录吗？`, '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await managementApi.fundApprove(item.id, { status, approval_comment: '' })
    ElMessage.success('操作成功')
    fetchList()
  } catch {
    // 取消或错误
  }
}

async function del(id: number) {
  try {
    await ElMessageBox.confirm('确定要删除这条记录吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await managementApi.fundDelete(id)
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
.filter-bar { display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; }
.filter-item { display: flex; align-items: center; gap: 8px; }
.filter-item label { font-size: 14px; color: #6c757d; }
.filter-item select { padding: 8px 12px; border: 1px solid #dee2e6; border-radius: 6px; font-size: 14px; }
.card { background: #fff; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); border: none; }
.card-body { padding: 24px; }
.table { margin: 0; width: 100%; }
.table th { font-weight: 600; color: #6c757d; font-size: 13px; border-bottom: 2px solid #e9ecef; padding: 14px 12px; white-space: nowrap; }
.table td { padding: 12px; vertical-align: middle; color: #495057; font-size: 14px; }
.amount { font-weight: 600; color: #1a1a2e; }
.text-success { color: #27ae60; }
.text-danger { color: #e74c3c; }
.badge { font-size: 12px; padding: 4px 10px; border-radius: 20px; }
.bg-success { background: #27ae60; color: #fff; }
.bg-warning { background: #f39c12; color: #fff; }
.bg-danger { background: #e74c3c; color: #fff; }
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
.btn-outline-success { border: 1px solid #27ae60; color: #27ae60; background: transparent; }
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
  max-width: 500px; 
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
.form-actions { display: flex; justify-content: flex-end; gap: 12px; margin-top: 24px; flex-shrink: 0; }
</style>
