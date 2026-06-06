<template>
  <div class="page-container">
    <div class="page-header">
      <h3>房屋信息管理</h3>
      <button class="btn btn-primary" @click="showCreate = true"><i class="bi bi-plus-lg"></i> 新增房屋</button>
    </div>
    <div class="card">
      <div class="card-body">
        <div v-if="list.length" class="table-responsive">
          <table class="table">
            <thead><tr><th>ID</th><th>房屋编号</th><th>所属小区</th><th>楼栋</th><th>单元</th><th>房号</th><th>面积(m²)</th><th>状态</th><th>操作</th></tr></thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td>{{ item.id }}</td><td>{{ item.house_code }}</td><td>{{ item.community_name }}</td>
                <td>{{ item.building }}</td><td>{{ item.unit }}</td><td>{{ item.room }}</td>
                <td>{{ item.area }}</td>
                <td><span class="badge" :class="statusClass(item.status)">{{ item.status }}</span></td>
                <td>
                  <button class="btn btn-sm btn-outline-primary me-1" @click="editItem(item)"><i class="bi bi-pencil"></i></button>
                  <button class="btn btn-sm btn-outline-danger" @click="del(item.id)"><i class="bi bi-trash"></i></button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="empty-state">暂无房屋数据</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { communityApi } from '@/api'
import { ElMessage } from 'element-plus'
const list = ref<any[]>([])
const showCreate = ref(false)
function statusClass(s: string) { return s === '正常' ? 'bg-success' : s === '待修缮' ? 'bg-warning' : 'bg-danger' }
async function fetchList() {
  try { const res = await communityApi.list({ type: 'house' }); list.value = res.data?.data || res.data?.results || [] } catch { list.value = [] }
}
function editItem(item: any) { ElMessage.info('编辑房屋: ' + item.id) }
async function del(id: number) { try { await communityApi.delete(id); fetchList(); ElMessage.success('删除成功') } catch {} }
onMounted(fetchList)
</script>

<style scoped>
.page-container { max-width: 1400px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h3 { margin: 0; font-weight: 700; color: #1a1a2e; }
.card { background: #fff; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); border: none; }
.card-body { padding: 24px; }
.table { margin: 0; }
.table th { font-weight: 600; color: #6c757d; font-size: 13px; border-bottom: 2px solid #e9ecef; padding: 14px 12px; white-space: nowrap; }
.table td { padding: 12px; vertical-align: middle; color: #495057; font-size: 14px; }
.badge { font-size: 12px; padding: 4px 10px; border-radius: 20px; }
.empty-state { text-align: center; padding: 60px; color: #adb5bd; }
.btn-primary { background: linear-gradient(135deg,#667eea,#764ba2); border: none; border-radius: 10px; padding: 10px 20px; font-weight: 600; color: #fff; }
.btn-sm { padding: 4px 10px; font-size: 13px; border-radius: 8px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; }
.btn-outline-danger { border: 1px solid #e74c3c; color: #e74c3c; }
</style>
