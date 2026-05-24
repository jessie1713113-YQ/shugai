<template>
  <div class="page-container">
    <div class="page-header">
      <h3>规划方案管理</h3>
      <button class="btn btn-primary" @click="showDialog = true; editMode = false; formData = { id: 0, community_id: 0, title: '', description: '', content: '', image: '', status: 'draft' }">
        <i class="bi bi-plus-lg"></i> 新增方案
      </button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar card mb-3">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-3">
            <label class="form-label">所属小区</label>
            <select class="form-select" v-model="filters.community_id">
              <option value="">全部小区</option>
              <option v-for="c in communities" :key="c.id" :value="c.id">{{ c.name }}</option>
            </select>
          </div>
          <div class="col-md-3">
            <label class="form-label">状态</label>
            <select class="form-select" v-model="filters.status_filter">
              <option value="">全部状态</option>
              <option value="draft">草稿</option>
              <option value="审批中">审批中</option>
              <option value="已通过">已通过</option>
              <option value="已驳回">已驳回</option>
            </select>
          </div>
          <div class="col-md-3">
            <label class="form-label">关键字</label>
            <input type="text" class="form-control" v-model="filters.keyword" placeholder="搜索方案标题">
          </div>
          <div class="col-md-3 d-flex align-items-end">
            <button class="btn btn-primary w-100" @click="fetchList">查询</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 方案列表 -->
    <div class="card">
      <div class="card-body">
        <div class="row g-3" v-if="list.length">
          <div v-for="item in list" :key="item.id" class="col-lg-4 col-md-6">
            <div class="plan-card">
              <div class="plan-img">
                <img :src="item.image || '/placeholder.svg'" :alt="item.title" @error="(e: Event) => { const target = e.target as HTMLImageElement; if (target) target.src = '/placeholder.svg'; }" />
              </div>
              <div class="plan-info">
                <h5>{{ item.title }}</h5>
                <p class="text-muted small mb-2">{{ item.description }}</p>
                <p class="text-muted small mb-2"><i class="bi bi-building"></i> {{ item.community_name }}</p>
                <div class="d-flex justify-content-between align-items-center">
                  <span class="badge" :class="statusClass(item.status)">{{ statusText(item.status) }}</span>
                  <div>
                    <button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)">
                      <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger" @click="del(item.id)">
                      <i class="bi bi-trash"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">暂无方案数据</div>

        <!-- 分页 -->
        <div class="pagination-wrapper mt-3" v-if="total > 0">
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :total="total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="fetchList"
            @current-change="fetchList"
          />
        </div>
      </div>
    </div>

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="showDialog" :title="editMode ? '编辑方案' : '新增方案'" width="600px">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="所属小区" required>
          <el-select v-model="formData.community_id" placeholder="请选择小区" style="width: 100%">
            <el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="方案标题" required>
          <el-input v-model="formData.title" placeholder="请输入方案标题" />
        </el-form-item>
        <el-form-item label="方案描述" required>
          <el-input v-model="formData.description" type="textarea" :rows="3" placeholder="请输入方案描述" />
        </el-form-item>
        <el-form-item label="详细内容">
          <el-input v-model="formData.content" type="textarea" :rows="5" placeholder="请输入详细内容" />
        </el-form-item>
        <el-form-item label="封面图片">
          <el-input v-model="formData.image" placeholder="请输入图片URL" />
        </el-form-item>
        <el-form-item label="状态" v-if="editMode">
          <el-select v-model="formData.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="草稿" value="draft" />
            <el-option label="审批中" value="审批中" />
            <el-option label="已通过" value="已通过" />
            <el-option label="已驳回" value="已驳回" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="submit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { planApi, communityApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const list = ref<any[]>([])
const total = ref(0)
const communities = ref<any[]>([])
const showDialog = ref(false)
const editMode = ref(false)

const filters = ref({
  community_id: '',
  status_filter: '',
  keyword: '',
})

const pagination = ref({
  page: 1,
  pageSize: 10,
})

const formData = ref({
  id: 0,
  community_id: 0,
  title: '',
  description: '',
  content: '',
  image: '',
  status: 'draft',
})

function statusClass(s: string) {
  return s === '已通过' ? 'bg-success' : s === '审批中' ? 'bg-warning' : s === '已驳回' ? 'bg-danger' : 'bg-secondary'
}

function statusText(s: string) {
  const map: Record<string, string> = {
    draft: '草稿',
    '审批中': '审批中',
    '已通过': '已通过',
    '已驳回': '已驳回',
  }
  return map[s] || s
}

async function fetchCommunities() {
  try {
    const res = await communityApi.all()
    communities.value = res.data?.data || []
  } catch (e) {
    communities.value = []
  }
}

async function fetchList() {
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
      community_id: filters.value.community_id || undefined,
      status_filter: filters.value.status_filter || undefined,
      keyword: filters.value.keyword || undefined,
    }
    const res = await planApi.list(params)
    list.value = res.data?.data || res.data?.results || []
    total.value = res.data?.total || 0
  } catch (e) {
    list.value = []
    total.value = 0
  }
}

function editItem(item: any) {
  editMode.value = true
  formData.value = { ...item }
  showDialog.value = true
}

async function submit() {
  if (!formData.value.community_id) {
    ElMessage.warning('请选择小区')
    return
  }
  if (!formData.value.title) {
    ElMessage.warning('请输入方案标题')
    return
  }
  if (!formData.value.description) {
    ElMessage.warning('请输入方案描述')
    return
  }

  try {
    if (editMode.value && formData.value.id) {
      await planApi.update(formData.value.id, formData.value)
      ElMessage.success('方案更新成功')
    } else {
      await planApi.create(formData.value)
      ElMessage.success('方案创建成功')
    }
    showDialog.value = false
    fetchList()
  } catch (e) {
    // 错误已在拦截器处理
  }
}

async function del(id: number) {
  try {
    await ElMessageBox.confirm('确定要删除该方案吗？', '确认删除', { type: 'warning' })
    await planApi.delete(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchCommunities()
  fetchList()
})
</script>

<style scoped>
.page-container { max-width: 1400px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h3 { margin: 0; font-weight: 700; color: #1a1a2e; }
.filter-bar { background: #f8f9fa; }
.card { background: #fff; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); border: none; }
.card-body { padding: 24px; }
.plan-card { background: #f8f9fa; border-radius: 12px; overflow: hidden; transition: transform .2s; height: 100%; }
.plan-card:hover { transform: translateY(-3px); }
.plan-img img { width: 100%; height: 180px; object-fit: cover; }
.plan-info { padding: 16px; }
.plan-info h5 { font-weight: 600; color: #1a1a2e; margin-bottom: 6px; }
.badge { font-size: 12px; padding: 4px 10px; border-radius: 20px; }
.bg-success { background: #27ae60; color: #fff; }
.bg-warning { background: #f39c12; color: #fff; }
.bg-danger { background: #e74c3c; color: #fff; }
.bg-secondary { background: #95a5a6; color: #fff; }
.empty-state { text-align: center; padding: 60px; color: #adb5bd; }
.btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); border: none; border-radius: 10px; padding: 10px 20px; font-weight: 600; color: #fff; }
.btn-sm { padding: 4px 10px; font-size: 13px; border-radius: 8px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; }
.btn-outline-danger { border: 1px solid #e74c3c; color: #e74c3c; }
.pagination-wrapper { display: flex; justify-content: center; }
</style>