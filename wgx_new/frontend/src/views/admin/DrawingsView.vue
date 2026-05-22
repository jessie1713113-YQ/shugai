<template>
  <div class="page-container">
    <div class="page-header"><h3>施工图纸管理</h3><button class="btn btn-primary" @click="showCreate = true"><i class="bi bi-plus-lg"></i> 上传图纸</button></div>
    <div class="card"><div class="card-body">
      <div v-if="list.length" class="table-responsive">
        <table class="table"><thead><tr><th>ID</th><th>图纸名称</th><th>所属项目</th><th>图纸类型</th><th>上传日期</th><th>版本号</th><th>操作</th></tr></thead>
          <tbody><tr v-for="item in list" :key="item.id"><td>{{ item.id }}</td><td>{{ item.name }}</td><td>{{ item.project_name }}</td><td>{{ item.type }}</td><td>{{ item.upload_date }}</td><td>{{ item.version }}</td><td><button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)"><i class="bi bi-pencil"></i></button><button class="btn btn-sm btn-outline-danger" @click="del(item.id)"><i class="bi bi-trash"></i></button></td></tr></tbody>
        </table>
      </div>
      <div v-else class="empty-state">暂无图纸数据</div>
    </div></div>
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted } from 'vue'; import { managementApi } from '@/api'; import { ElMessage } from 'element-plus'
const list = ref<any[]>([]); const showCreate = ref(false)
async function fetchList() { try { const res = await managementApi.progressList(); list.value = res.data?.data || res.data?.results || [] } catch { list.value = [] } }
function editItem(item: any) { ElMessage.info('编辑图纸: ' + item.id) }
async function del(id: number) { try { await managementApi.progressDelete(id); fetchList(); ElMessage.success('删除成功') } catch {} }
onMounted(fetchList)
</script>
<style scoped>.page-container{max-width:1400px}.page-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}.page-header h3{margin:0;font-weight:700;color:#1a1a2e}.card{background:#fff;border-radius:16px;box-shadow:0 2px 12px rgba(0,0,0,0.06);border:none}.card-body{padding:24px}.table{margin:0}.table th{font-weight:600;color:#6c757d;font-size:13px;border-bottom:2px solid #e9ecef;padding:14px 12px;white-space:nowrap}.table td{padding:12px;vertical-align:middle;color:#495057;font-size:14px}.empty-state{text-align:center;padding:60px;color:#adb5bd}.btn-primary{background:linear-gradient(135deg,#667eea,#764ba2);border:none;border-radius:10px;padding:10px 20px;font-weight:600;color:#fff}.btn-sm{padding:4px 10px;font-size:13px;border-radius:8px}.btn-outline-primary{border:1px solid #667eea;color:#667eea}.btn-outline-danger{border:1px solid #e74c3c;color:#e74c3c}</style>
