h<template>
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
        <div class="row g-3" v-if="list.length" key="has-data">
          <div v-for="item in list" :key="item.id" class="col-lg-4 col-md-6">
            <div class="plan-card">
              <div class="plan-img">
                <img v-if="isValidImage(item.image)" :src="item.image" :alt="item.title" @error="handleImageError($event, item)" />
                <div v-else class="plan-img-placeholder">
                  <i class="bi bi-image"></i>
                  <span>暂无图片</span>
                </div>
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
        <div class="pagination-wrapper mt-3">
          <el-pagination
            :current-page="pagination.page"
            :page-size="pagination.pageSize"
            :total="total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            :hide-on-single-page="false"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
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
          <el-upload
            class="image-uploader"
            :action="uploadAction"
            :headers="uploadHeaders"
            :show-file-list="false"
            :on-success="handleImageSuccess"
            :before-upload="beforeImageUpload"
            accept="image/jpeg,image/png,image/gif,image/webp"
          >
            <img v-if="formData.image && !formData.image.includes('<')" :src="getImageUrl(formData.image)" class="uploaded-image" />
            <el-icon v-else class="uploader-icon"><Plus /></el-icon>
          </el-upload>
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
import { ref, onMounted, nextTick, computed } from 'vue'
import { planApi, communityApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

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

// 图片上传相关
const uploadAction = '/api/design/plan/upload-image'
const uploadHeaders = computed(() => ({
  'Authorization': `Bearer ${localStorage.getItem('token') || ''}`,
}))

function beforeImageUpload(file: File): boolean {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2
  
  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB！')
  }
  return isImage && isLt2M
}

function handleImageSuccess(response: any) {
  if (response.success && response.data?.url) {
    formData.value.image = response.data.url
    ElMessage.success('图片上传成功')
  }
}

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

/**
 * 获取图片 URL
 * 如果 image 为空或包含无效字符（如 <template>），返回占位图
 */
function getImageUrl(image: string | undefined | null): string {
  if (!image || image.trim() === '' || image.includes('<')) {
    return '/placeholder.svg'
  }
  return image
}

/**
 * 判断图片路径是否有效
 */
function isValidImage(image: string | undefined | null): boolean {
  return !!image && image.trim() !== '' && !image.includes('<') && !image.includes('>')
}

/**
 * 处理图片加载错误
 */
function handleImageError(event: Event, item: any) {
  // 图片加载失败时，可以在这里记录日志或进行其他处理
  console.warn(`图片加载失败：${item.image}`, event)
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
    // 后端返回格式：{total, page, page_size, total_pages, items}
    list.value = res.data?.items || res.data?.data || res.data?.results || []
    total.value = res.data?.total || 0
  } catch (e) {
    list.value = []
    total.value = 0
  }
}

function handleSizeChange(pageSize: number) {
  pagination.value.pageSize = pageSize
  pagination.value.page = 1
  fetchList()
}

function handleCurrentChange(page: number) {
  pagination.value.page = page
  fetchList()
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
.plan-img img { width: 100%; height: 120px; object-fit: cover; }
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
.pagination-wrapper { display: flex; justify-content: center; min-height: 40px; }

/* 图片上传器样式 */
.image-uploader {
  border: 2px dashed #d9d9d9;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.3s;
}
.image-uploader:hover {
  border-color: #667eea;
}
.uploaded-image {
  max-width: 100%;
  max-height: 200px;
  object-fit: contain;
  border-radius: 4px;
}
.uploader-icon {
  font-size: 48px;
  color: #8c939d;
}

/* 图片占位区域样式 */
.plan-img {
  position: relative;
}
.plan-img-placeholder {
  width: 100%;
  height: 120px;
  background: linear-gradient(135deg, #e0e0e0, #f5f5f5);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #999;
}
.plan-img-placeholder i {
  font-size: 32px;
  margin-bottom: 4px;
}
.plan-img-placeholder span {
  font-size: 12px;
}
</style>
