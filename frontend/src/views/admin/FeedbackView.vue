<template>
  <div class="feedback-page">
    <!-- 页面标题 -->
    <div class="section-header mb-4">
      <h5><i class="bi bi-chat-dots-fill"></i> 用户诉求管理</h5>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon stat-total"><i class="bi bi-inbox"></i></div>
        <div><h3>{{ stats.total }}</h3><p>总诉求数</p></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-pending"><i class="bi bi-clock"></i></div>
        <div><h3>{{ stats.pending }}</h3><p>待处理</p></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-processing"><i class="bi bi-arrow-repeat"></i></div>
        <div><h3>{{ stats.processing }}</h3><p>处理中</p></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-resolved"><i class="bi bi-check-circle"></i></div>
        <div><h3>{{ stats.resolved }}</h3><p>已解决</p></div>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <input class="filter-input" v-model="keyword" placeholder="搜索标题/内容..." @keyup.enter="search" />
      <select class="filter-select" v-model="statusFilter" @change="search">
        <option value="">全部状态</option>
        <option value="pending">待处理</option>
        <option value="processing">处理中</option>
        <option value="resolved">已解决</option>
        <option value="rejected">已驳回</option>
      </select>
      <select class="filter-select" v-model="typeFilter" @change="search">
        <option value="">全部类型</option>
        <option value="suggestion">建议</option>
        <option value="complaint">投诉</option>
        <option value="consultation">咨询</option>
        <option value="repair">报修</option>
        <option value="other">其他</option>
      </select>
      <button class="btn btn-primary" @click="search"><i class="bi bi-search"></i> 搜索</button>
    </div>

    <!-- 诉求列表 -->
    <div class="content-section">
      <div class="table-responsive">
        <table class="data-table">
          <thead>
            <tr>
              <th>诉求标题</th>
              <th>提交用户</th>
              <th>所属小区</th>
              <th>诉求类型</th>
              <th>状态</th>
              <th>提交时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in list" :key="row.id">
              <td><strong>{{ row.title }}</strong></td>
              <td>{{ row.username || '-' }}</td>
              <td>{{ row.community_name || '-' }}</td>
              <td>{{ typeDisplay[row.feedback_type] || row.feedback_type || '-' }}</td>
              <td>
                <span :class="'badge badge-' + statusBadge(row.status)">{{ statusText(row.status) }}</span>
              </td>
              <td>{{ formatDate(row.created_at) }}</td>
              <td>
                <button class="btn btn-sm btn-outline-primary" @click="showDetail(row)">
                  <i class="bi bi-eye"></i> 查看
                </button>
              </td>
            </tr>
            <tr v-if="list.length === 0">
              <td colspan="7" class="empty-row">暂无诉求数据</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- 分页 -->
      <div class="pagination-bar" v-if="totalPages > 1">
        <button :disabled="page <= 1" @click="page--; fetchList()">首页</button>
        <button :disabled="page <= 1" @click="page--; fetchList()">上一页</button>
        <span class="page-info">第 {{ page }} / {{ totalPages }} 页</span>
        <button :disabled="page >= totalPages" @click="page++; fetchList()">下一页</button>
        <button :disabled="page >= totalPages" @click="page = totalPages; fetchList()">末页</button>
      </div>
    </div>

    <!-- 详情弹窗 -->
    <div v-if="detailVisible" class="modal-overlay" @click.self="closeDetail">
      <div class="modal-box">
        <div class="modal-hdr">
          <h4><i class="bi bi-chat-dots-fill"></i> 诉求详情</h4>
          <button class="close-x" @click="closeDetail">&times;</button>
        </div>
        <div class="detail-info">
          <div class="detail-row"><strong>诉求标题：</strong>{{ detailData.title }}</div>
          <div class="detail-row"><strong>提交用户：</strong>{{ detailData.username }}</div>
          <div class="detail-row"><strong>所属小区：</strong>{{ detailData.community_name }}</div>
          <div class="detail-row"><strong>诉求类型：</strong>{{ typeDisplay[detailData.feedback_type] || detailData.feedback_type }}</div>
          <div class="detail-row">
            <strong>详细内容：</strong>
            <p class="detail-content">{{ detailData.content }}</p>
          </div>
          <div class="detail-row" v-if="detailData.image">
            <strong>图片：</strong>
            <img :src="detailData.image" class="detail-img" />
          </div>
          <div class="detail-row"><strong>提交时间：</strong>{{ formatDateTime(detailData.created_at) }}</div>
          <div class="detail-row" v-if="detailData.reply">
            <strong>回复内容：</strong>
            <div class="reply-box">{{ detailData.reply }}</div>
          </div>
          <div class="detail-row"><strong>当前状态：</strong>
            <span :class="'badge badge-' + statusBadge(detailData.status)">{{ statusText(detailData.status) }}</span>
          </div>
        </div>

        <!-- 回复区域 -->
        <div class="reply-section">
          <label class="form-label">回复内容</label>
          <textarea class="form-input" v-model="replyText" rows="4" placeholder="请输入回复内容"></textarea>
        </div>
        <div class="form-group">
          <label class="form-label">状态</label>
          <select class="form-input" v-model="replyStatus">
            <option value="pending">待处理</option>
            <option value="processing">处理中</option>
            <option value="resolved">已解决</option>
            <option value="rejected">已驳回</option>
          </select>
        </div>
        <div class="modal-btns">
          <button class="btn btn-primary" @click="handleReply"><i class="bi bi-reply"></i> 提交回复</button>
          <button class="btn btn-secondary" @click="closeDetail">返回列表</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { feedbackApi } from '@/api'
import { ElMessage } from 'element-plus'

const list = ref<any[]>([])
const page = ref(1)
const pageSize = ref(10)
const totalPages = ref(1)
const keyword = ref('')
const statusFilter = ref('')
const typeFilter = ref('')
const detailVisible = ref(false)
const detailData = ref<any>({})
const replyText = ref('')
const replyStatus = ref('pending')

const stats = reactive({ total: 0, pending: 0, processing: 0, resolved: 0 })

const statusTextMap: Record<string, string> = {
  pending: '待处理', processing: '处理中', resolved: '已解决', rejected: '已驳回'
}
const statusBadgeClasses: Record<string, string> = {
  pending: 'warning', processing: 'info', resolved: 'success', rejected: 'danger'
}
const typeDisplay: Record<string, string> = {
  suggestion: '建议', complaint: '投诉', consultation: '咨询', repair: '报修', other: '其他'
}

function statusText(s: string) { return statusTextMap[s] || s }
function statusBadge(s: string) { return statusBadgeClasses[s] || 'secondary' }

function formatDate(d: string) {
  if (!d) return '-'
  const dt = new Date(d)
  return dt.toLocaleDateString('zh-CN') + ' ' + dt.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
function formatDateTime(d: string) {
  if (!d) return '-'
  const dt = new Date(d)
  return dt.toLocaleDateString('zh-CN') + ' ' + dt.toLocaleTimeString('zh-CN')
}

async function fetchList() {
  const params: any = { page: page.value, page_size: pageSize.value }
  if (keyword.value) params.keyword = keyword.value
  if (statusFilter.value) params.status = statusFilter.value
  if (typeFilter.value) params.feedback_type = typeFilter.value
  const res = await feedbackApi.list(params)
  const d = res.data?.data || res.data
  list.value = d?.items || d?.results || []
  const total = d?.total || list.value.length
  totalPages.value = d?.total_pages || Math.ceil(total / pageSize.value) || 1

  // calculate stats from current page data - for accurate stats we need server-side
  // We'll use the list data and also could fetch stats separately
  stats.total = total
  const allRes = await feedbackApi.list({ page: 1, page_size: 999 })
  const allData = allRes.data?.data
  const allItems = allData?.items || allData?.results || []
  stats.pending = allItems.filter((r: any) => r.status === 'pending').length
  stats.processing = allItems.filter((r: any) => r.status === 'processing').length
  stats.resolved = allItems.filter((r: any) => r.status === 'resolved').length
}

function search() {
  page.value = 1
  fetchList()
}

async function showDetail(row: any) {
  const res = await feedbackApi.detail(row.id)
  detailData.value = res.data?.data || row
  replyText.value = detailData.value.reply || ''
  replyStatus.value = detailData.value.status || 'pending'
  detailVisible.value = true
}

function closeDetail() {
  detailVisible.value = false
  replyText.value = ''
}

async function handleReply() {
  if (!replyText.value.trim()) { ElMessage.warning('请输入回复内容'); return }
  await feedbackApi.reply(detailData.value.id, { reply: replyText.value, status: replyStatus.value })
  ElMessage.success('回复成功')
  closeDetail()
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.feedback-page { padding: 0; }
.section-header { display: flex; justify-content: space-between; align-items: center; }
.section-header h5 { margin: 0; font-weight: 600; color: #1a1a2e; font-size: 16px; }

.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 24px; }
.stat-card { background: #fff; border-radius: 12px; padding: 20px; display: flex; align-items: center; gap: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.stat-card h3 { margin: 0 0 4px; font-size: 28px; font-weight: 700; color: #fff; }
.stat-card p { margin: 0; color: rgba(255,255,255,0.85); font-size: 14px; }
.stat-icon { width: 52px; height: 52px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; color: #fff; }
.stat-total { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-pending { background: linear-gradient(135deg, #f093fb, #f5576c); }
.stat-processing { background: linear-gradient(135deg, #4facfe, #00f2fe); }
.stat-resolved { background: linear-gradient(135deg, #43e97b, #38f9d7); }
.stat-card:nth-child(1) { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-card:nth-child(2) { background: linear-gradient(135deg, #f093fb, #f5576c); }
.stat-card:nth-child(3) { background: linear-gradient(135deg, #4facfe, #00f2fe); }
.stat-card:nth-child(4) { background: linear-gradient(135deg, #43e97b, #38f9d7); }
.stat-card:nth-child(1) .stat-icon, .stat-card:nth-child(2) .stat-icon, .stat-card:nth-child(3) .stat-icon, .stat-card:nth-child(4) .stat-icon { background: transparent; }

.filter-bar { display: flex; gap: 12px; margin-bottom: 20px; align-items: center; }
.filter-input { flex: 1; max-width: 260px; padding: 8px 12px; border: 1px solid #e9ecef; border-radius: 6px; font-size: 13px; }
.filter-select { padding: 8px 12px; border: 1px solid #e9ecef; border-radius: 6px; font-size: 13px; min-width: 120px; }
.filter-input:focus, .filter-select:focus { outline: none; border-color: #667eea; }

.content-section { background: #fff; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }

.data-table { width: 100%; border-collapse: collapse; }
.data-table th { padding: 12px 16px; background: #f8f9fa; font-weight: 600; color: #1a1a2e; text-align: left; font-size: 13px; }
.data-table td { padding: 16px; border-bottom: 1px solid #e9ecef; font-size: 13px; }
.data-table tr:hover { background: #f8f9fa; }
.empty-row { text-align: center; color: #6c757d; padding: 40px; }

.badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }
.badge-warning { background: #fef3c7; color: #d97706; }
.badge-info { background: #dbeafe; color: #2563eb; }
.badge-success { background: #d1fae5; color: #059669; }
.badge-danger { background: #fee2e2; color: #dc2626; }
.badge-secondary { background: #e5e7eb; color: #6b7280; }

.pagination-bar { display: flex; justify-content: center; gap: 8px; margin-top: 20px; align-items: center; }
.pagination-bar button, .page-info { padding: 6px 14px; border: 1px solid #e9ecef; border-radius: 6px; cursor: pointer; background: #fff; font-size: 13px; }
.page-info { background: #667eea; color: #fff; border-color: #667eea; cursor: default; }
.pagination-bar button:disabled { opacity: 0.5; cursor: not-allowed; }

.btn { padding: 8px 16px; border: none; border-radius: 6px; cursor: pointer; font-size: 13px; display: inline-flex; align-items: center; gap: 6px; }
.btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
.btn-secondary { background: #6c757d; color: #fff; }
.btn-sm { padding: 5px 12px; font-size: 12px; }
.btn-outline-primary { border: 1px solid #667eea; color: #667eea; background: transparent; }

.modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.7); z-index: 9999; display: flex; align-items: center; justify-content: center; }
.modal-box { background: #fff; border-radius: 16px; padding: 30px; max-width: 700px; width: 90%; max-height: 85vh; overflow-y: auto; }
.modal-hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 2px solid #e5e6eb; padding-bottom: 15px; }
.modal-hdr h4 { margin: 0; color: #1a1a2e; }
.close-x { background: none; border: none; font-size: 28px; color: #86909c; cursor: pointer; }

.detail-info { margin-bottom: 20px; }
.detail-row { margin-bottom: 12px; font-size: 13px; color: #1a1a2e; }
.detail-row strong { color: #666; }
.detail-content { margin-top: 8px; padding: 12px; background: #f8f9fa; border-radius: 8px; white-space: pre-wrap; line-height: 1.6; }
.detail-img { max-width: 300px; border-radius: 8px; margin-top: 8px; border: 1px solid #e9ecef; }
.reply-box { margin-top: 8px; padding: 12px; background: #e8f4fd; border-radius: 8px; white-space: pre-wrap; line-height: 1.6; color: #0d6efd; }

.reply-section { margin-bottom: 14px; }
.form-label { display: block; margin-bottom: 4px; font-weight: 600; color: #1a1a2e; font-size: 13px; }
.form-group { margin-bottom: 14px; }
.form-input { width: 100%; padding: 8px 12px; border: 1px solid #e9ecef; border-radius: 6px; font-size: 13px; box-sizing: border-box; }
.form-input:focus { outline: none; border-color: #667eea; }
.modal-btns { display: flex; gap: 10px; justify-content: flex-end; margin-top: 16px; }
</style>