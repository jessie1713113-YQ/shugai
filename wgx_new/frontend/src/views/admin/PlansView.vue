<template>
  <div class="page-container">
    <div class="page-header"><h3>规划方案管理</h3><button class="btn btn-primary" @click="showCreate = true"><i class="bi bi-plus-lg"></i> 新增方案</button></div>
    <div class="card"><div class="card-body">
      <div class="row g-3"><div v-for="item in list" :key="item.id" class="col-lg-4 col-md-6"><div class="plan-card"><div class="plan-img"><img :src="item.image||'/placeholder.svg'" :alt="item.title" /></div><div class="plan-info"><h5>{{ item.title }}</h5><p class="text-muted small">{{ item.description }}</p><div class="d-flex justify-content-between align-items-center"><span class="badge" :class="statusClass(item.status)">{{ item.status }}</span><div><button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)"><i class="bi bi-pencil"></i></button><button class="btn btn-sm btn-outline-danger" @click="del(item.id)"><i class="bi bi-trash"></i></button></div></div></div></div></div></div>
      <div v-if="!list.length" class="empty-state">暂无方案数据</div>
    </div></div>
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted } from 'vue'; import { managementApi } from '@/api'; import { ElMessage } from 'element-plus'
const list = ref<any[]>([]); const showCreate = ref(false)
function statusClass(s: string) { return s === '已通过' ? 'bg-success' : s === '审批中' ? 'bg-warning' : 'bg-secondary' }
async function fetchList() { try { const res = await managementApi.progressList(); list.value = res.data?.data || res.data?.results || [] } catch { list.value = [] } }
function editItem(item: any) { ElMessage.info('编辑方案: ' + item.id) }
async function del(id: number) { try { await managementApi.progressDelete(id); fetchList(); ElMessage.success('删除成功') } catch {} }
onMounted(fetchList)
</script>
<style scoped>.page-container{max-width:1400px}.page-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}.page-header h3{margin:0;font-weight:700;color:#1a1a2e}.card{background:#fff;border-radius:16px;box-shadow:0 2px 12px rgba(0,0,0,0.06);border:none}.card-body{padding:24px}.plan-card{background:#f8f9fa;border-radius:12px;overflow:hidden;transition:transform .2s}.plan-card:hover{transform:translateY(-3px)}.plan-img img{width:100%;height:180px;object-fit:cover}.plan-info{padding:16px}.plan-info h5{font-weight:600;color:#1a1a2e;margin-bottom:6px}.badge{font-size:12px;padding:4px 10px;border-radius:20px}.bg-success{background:#27ae60;color:#fff}.bg-warning{background:#f39c12;color:#fff}.bg-secondary{background:#95a5a6;color:#fff}.empty-state{text-align:center;padding:60px;color:#adb5bd}.btn-primary{background:linear-gradient(135deg,#667eea,#764ba2);border:none;border-radius:10px;padding:10px 20px;font-weight:600;color:#fff}.btn-sm{padding:4px 10px;font-size:13px;border-radius:8px}.btn-outline-primary{border:1px solid #667eea;color:#667eea}.btn-outline-danger{border:1px solid #e74c3c;color:#e74c3c}</style>