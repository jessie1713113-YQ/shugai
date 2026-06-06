<template>
  <div class="page-container">
    <div class="page-header">
      <h3>设计图纸管理</h3>
      <button class="btn btn-primary" @click="showDialog = true; editMode = false; formData = { id: 0, project_id: 0, name: '', drawing_type: '', file_path: '', version: 'V1.0' }">
        <i class="bi bi-plus-lg"></i> 新增图纸
      </button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar card mb-3">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <label class="form-label">所属项目</label>
            <select class="form-select" v-model="filters.project_id">
              <option value="">全部项目</option>
              <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option>
            </select>
          </div>
          <div class="col-md-4">
            <label class="form-label">图纸类型</label>
            <select class="form-select" v-model="filters.drawing_type">
              <option value="">全部类型</option>
              <option value="平面图">平面图</option>
              <option value="立面图">立面图</option>
              <option value="剖面图">剖面图</option>
              <option value="效果图">效果图</option>
              <option value="其他">其他</option>
            </select>
          </div>
          <div class="col-md-4 d-flex align-items-end">
            <button class="btn btn-primary w-100" @click="fetchList">查询</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 图纸列表 -->
    <div class="card">
      <div class="card-body">
        <div class="table-responsive" v-if="list.length">
          <table class="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>图纸名称</th>
                <th>所属项目</th>
                <th>图纸类型</th>
                <th>版本号</th>
                <th>上传日期</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td>{{ item.id }}</td>
                <td>{{ item.name }}</td>
                <td>{{ item.project_name }}</td>
                <td><span class="badge bg-type">{{ item.drawing_type }}</span></td>
                <td>{{ item.version }}</td>
                <td>{{ formatDate(item.upload_date) }}</td>
                <td>
                  <button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)">
                    <i class="bi bi-pencil"></i>
                  </button>
                  <button class="btn btn-sm btn-outline-danger" @click="del(item.id)">
                    <i class="bi bi-trash"></i>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="empty-state">暂无图纸数据</div>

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
    <el-dialog v-model="showDialog" :title="editMode ? '编辑图纸' : '新增图纸'" width="600px">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="所属项目" required>
          <el-select v-model="formData.project_id" placeholder="请选择项目" style="width: 100%">
            <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="图纸名称" required>
          <el-input v-model="formData.name" placeholder="请输入图纸名称" />
        </el-form-item>
        <el-form-item label="图纸类型" required>
          <el-select v-model="formData.drawing_type" placeholder="请选择图纸类型" style="width: 100%">
            <el-option label="平面图" value="平面图" />
            <el-option label="立面图" value="立面图" />
            <el-option label="剖面图" value="剖面图" />
            <el-option label="效果图" value="效果图" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="文件路径" required>
          <el-input v-model="formData.file_path" placeholder="请输入文件路径或URL" />
        </el-form-item>
        <el-form-item label="版本号">
          <el-input v-model="formData.version" placeholder="例如：V1.0" />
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
import { drawingApi, projectApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const list = ref<any[]>([])
const total = ref(0)
const projects = ref<any[]>([])
const showDialog = ref(false)
const editMode = ref(false)

const filters = ref({
  project_id: '',
  drawing_type: '',
})

const pagination = ref({
  page: 1,
  pageSize: 10,
})

const formData = ref({
  id: 0,
  project_id: 0,
  name: '',
  drawing_type: '',
  file_path: '',
  version: 'V1.0',
})

async function fetchProjects() {
  try {
    const res = await projectApi.all()
    projects.value = res.data?.data || []
  } catch (e) {
    projects.value = []
  }
}

async function fetchList() {
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
      project_id: filters.value.project_id || undefined,
      drawing_type: filters.value.drawing_type || undefined,
    }
    const res = await drawingApi.list(params)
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

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function editItem(item: any) {
  editMode.value = true
  formData.value = { ...item }
  showDialog.value = true
}

async function submit() {
  if (!formData.value.project_id) {
    ElMessage.warning('请选择项目')
    return
  }
  if (!formData.value.name) {
    ElMessage.warning('请输入图纸名称')
    return
  }
  if (!formData.value.drawing_type) {
    ElMessage.warning('请选择图纸类型')
    return
  }
  if (!formData.value.file_path) {
    ElMessage.warning('请输入文件路径')
    return
  }

  try {
    if (editMode.value && formData.value.id) {
      await drawingApi.update(formData.value.id, formData.value)
      ElMessage.success('图纸更新成功')
    } else {
      await drawingApi.create(formData.value)
      ElMessage.success('图纸创建成功')
    }
    showDialog.value = false
    fetchList()
  } catch (e) {
    // 错误已在拦截器处理
  }
}

async function del(id: number) {
  try {
    await ElMessageBox.confirm('确定要删除该图纸吗？', '确认删除', { type: 'warning' })
    await drawingApi.delete(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchProjects()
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
.table { margin: 0; }
.table th { font-weight: 600; color: #6c757d; font-size: 13px; border-bottom: 2px solid #e9ecef; padding: 14px 12px; white-space: nowrap; }
.table td { padding: 12px; vertical-align: middle; color: #495057; font-size: 14px; }
.badge { font-size: 12px; padding: 4px 10px; border-radius: 20px; }
.bg-type { background: #e3f2fd; color: #1976d2; }
.empty-state { text-align: center; padding: 60px; color: #adb5bd; }
.btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); border: none; border-radius: 10px; padding: 10px 20px; font-weight: 600; color: #fff; }
.btn-sm { padding: 4px 10px; font-size: 13px; border-radius: 8px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; }
.btn-outline-danger { border: 1px solid #e74c3c; color: #e74c3c; }
.pagination-wrapper { display: flex; justify-content: center; min-height: 40px; }
</style>
