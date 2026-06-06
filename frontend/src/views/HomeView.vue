<template>
  <div class="home-page">
    <!-- ========== 顶部页头 ========== -->
    <div class="top-header">
      <h1 class="page-title">老旧小区微更新管理平台</h1>
      <div class="search-box">
        <input type="text" class="search-input" placeholder="搜索项目、小区...">
        <div class="user-avatar">管</div>
      </div>
    </div>

    <div class="mt-4">
      <!-- ========== 统计卡片行 ========== -->
      <div class="row">
        <div class="col-md-3">
          <div class="stat-card">
            <div class="stat-icon stat-icon-1">
              <i class="bi bi-building"></i>
            </div>
            <div class="stat-content">
              <div class="stat-number">{{ stats.total_communities }}</div>
              <div class="stat-label">在管小区</div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="stat-card">
            <div class="stat-icon stat-icon-2">
              <i class="bi bi-share"></i>
            </div>
            <div class="stat-content">
              <div class="stat-number">{{ stats.total_projects }}</div>
              <div class="stat-label">微更新项目</div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="stat-card">
            <div class="stat-icon stat-icon-3">
              <i class="bi bi-currency-yen"></i>
            </div>
            <div class="stat-content">
              <div class="stat-number">{{ stats.total_budget || 0 }}万</div>
              <div class="stat-label">累计投资金额</div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="stat-card">
            <div class="stat-icon stat-icon-4">
              <i class="bi bi-graph-up"></i>
            </div>
            <div class="stat-content">
              <div class="stat-number">{{ stats.projects_completed || 0 }}</div>
              <div class="stat-label">已完成项目</div>
            </div>
          </div>
        </div>
      </div>

      <div class="row">
        <!-- ========== 左列：图表 + 近期项目 ========== -->
        <div class="col-lg-8">
          <div class="content-section">
            <div class="section-header">
              <h3 class="section-title">项目进度概览</h3>
              <div class="time-filter">
                <button class="time-btn">本月</button>
                <button class="time-btn active">本季度</button>
              </div>
            </div>
            <div class="chart-placeholder">
              <i class="bi bi-bar-chart-line chart-icon"></i>
              <span>项目进度图表区域</span>
            </div>
          </div>

          <div class="content-section">
            <div class="section-header">
              <h3 class="section-title">近期项目</h3>
              <button class="view-all-btn" @click="$router.push('/project/list')">查看全部</button>
            </div>
            <div class="table-responsive">
              <table class="project-table">
                <thead>
                  <tr>
                    <th>项目名称</th>
                    <th>所属小区</th>
                    <th>改造类型</th>
                    <th>进度</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="project in recent_projects" :key="project.id">
                    <td>{{ project.name }}</td>
                    <td>{{ project.community_name || project.community?.name }}</td>
                    <td>
                      <span class="badge bg-info">{{ project.project_type_label || project.project_type_display }}</span>
                    </td>
                    <td>{{ project.progress_label || project.progress_display }}</td>
                    <td>
                      <span v-if="project.progress === 'planning'" class="status-badge status-planning">规划中</span>
                      <span v-else-if="project.progress === 'construction'" class="status-badge status-construction">施工中</span>
                      <span v-else class="status-badge status-completed">已完成</span>
                    </td>
                    <td>
                      <router-link to="/project/list" class="btn btn-sm btn-outline-primary">查看</router-link>
                    </td>
                  </tr>
                  <tr v-if="recent_projects.length === 0">
                    <td colspan="6" class="text-center text-muted" style="padding: 40px;">暂无项目数据</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- ========== 右列：饼图 + 通知 ========== -->
        <div class="col-lg-4">
          <div class="content-section">
            <h3 class="section-title" style="margin-bottom: 20px;">重点项目进度</h3>
            <div ref="pieChartPlaceholder" class="chart-placeholder" style="height: 200px;">
              <i class="bi bi-pie-chart chart-icon"></i>
              <span>项目类型分布图表</span>
            </div>
          </div>

          <div class="content-section">
            <h3 class="section-title" style="margin-bottom: 20px;">最新通知</h3>
            <div class="notification-item">
              <div style="display: flex; align-items: flex-start;">
                <div class="notification-icon notification-icon-1">
                  <i class="bi bi-info-circle"></i>
                </div>
                <div class="notification-content">
                  <div class="notification-title">项目审批通过</div>
                  <div class="notification-text">新增小区微更新项目已通过审批</div>
                  <div class="notification-time">2 小时前</div>
                </div>
              </div>
            </div>
            <div class="notification-item">
              <div style="display: flex; align-items: flex-start;">
                <div class="notification-icon notification-icon-2">
                  <i class="bi bi-check-circle"></i>
                </div>
                <div class="notification-content">
                  <div class="notification-title">项目完成验收</div>
                  <div class="notification-text">{{ stats.projects_completed || 0 }}个项目已完成验收</div>
                  <div class="notification-time">1 天前</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { managementApi } from '@/api'

const stats = reactive({
  total_communities: 0,
  total_projects: 0,
  total_budget: 0,
  projects_completed: 0,
})

const recent_projects = ref<any[]>([])
const pieChartPlaceholder = ref<HTMLElement | null>(null)

// 项目类型分布数据
const project_types = reactive<{ labels: string[]; data: number[] }>({
  labels: [],
  data: [],
})

onMounted(async () => {
  try {
    const r = await managementApi.dashboard()
    const d = r.data.data || r.data
    if (d.stats) {
      stats.total_communities = d.stats.total_communities || 0
      stats.total_projects = d.stats.total_projects || 0
      stats.total_budget = d.stats.total_budget || 0
      stats.projects_completed = d.stats.projects_completed || 0
    } else {
      stats.total_communities = d.total_communities || 0
      stats.total_projects = d.total_projects || 0
      stats.total_budget = d.total_budget || 0
      stats.projects_completed = d.projects_completed || 0
    }
    recent_projects.value = d.recent_projects || []
    // 类型分布
    const typeStats = d.type_progress_stats || d.project_types || []
    if (typeStats.length > 0) {
      project_types.labels = typeStats.map((t: any) => t.type || t.name)
      project_types.data = typeStats.map((t: any) => t.completed || t.value || 0)
    }
  } catch {}

  // 使用 Chart.js 绘制饼图（同原 index.html 逻辑）
  if (pieChartPlaceholder.value && project_types.data.length > 0) {
    pieChartPlaceholder.value.innerHTML = ''
    const canvas = document.createElement('canvas')
    canvas.style.maxHeight = '200px'
    pieChartPlaceholder.value.appendChild(canvas)

    try {
      // 动态加载 Chart.js
      const ChartModule = await import('chart.js/auto')
      const Chart = ChartModule.default || ChartModule.Chart
      new Chart(canvas.getContext('2d')!, {
        type: 'doughnut',
        data: {
          labels: project_types.labels,
          datasets: [{
            data: project_types.data,
            backgroundColor: [
              '#667eea', '#f093fb', '#4facfe', '#43e97b',
              '#fa709a', '#fee140', '#30cfd0', '#a8edea'
            ],
            borderWidth: 0
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: true,
          plugins: {
            legend: {
              position: 'right',
              labels: {
                usePointStyle: true,
                padding: 15,
                font: {
                  size: 12,
                  family: "'Microsoft YaHei', sans-serif"
                }
              }
            }
          }
        }
      })
    } catch {}
  }
})
</script>

<style>
/* ========== 侧边栏覆盖（已在 base.html 定义，由此页面复用） ========== */
.sidebar {
  background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
  min-height: 100vh;
  box-shadow: 2px 0 8px rgba(0,0,0,0.1);
}
.sidebar-brand {
  padding: 20px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
  margin-bottom: 20px;
}
.sidebar-brand h4 {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 10px;
}
.sidebar-brand-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 20px;
}
.sidebar .nav-link {
  color: rgba(255,255,255,0.8);
  padding: 14px 20px;
  margin: 4px 10px;
  border-radius: 8px;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  gap: 12px;
}
.sidebar .nav-link:hover {
  background: rgba(255,255,255,0.1);
  color: #fff;
}
.sidebar .nav-link.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}
.sidebar .nav-link i {
  font-size: 18px;
}
.badge-notification {
  background: #00d26a;
  color: #fff;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-left: auto;
}

/* ========== 页头 ========== */
.top-header {
  background: #fff;
  padding: 20px 30px;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.page-title {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 15px;
}
.search-input {
  padding: 10px 20px;
  border: 1px solid #e9ecef;
  border-radius: 25px;
  width: 280px;
  background: #f8f9fa;
  transition: all 0.3s;
}
.search-input:focus {
  outline: none;
  border-color: #667eea;
  background: #fff;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}
.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  cursor: pointer;
}

/* ========== 统计卡片 ========== */
.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  display: flex;
  align-items: center;
  gap: 20px;
  transition: all 0.3s;
  margin-bottom: 24px;
}
.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}
.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  flex-shrink: 0;
}
.stat-icon-1 {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}
.stat-icon-2 {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
}
.stat-icon-3 {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: #fff;
}
.stat-icon-4 {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: #fff;
}
.stat-content {
  flex: 1;
}
.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 4px;
}
.stat-label {
  color: #6c757d;
  font-size: 14px;
}

/* ========== 内容区卡片 ========== */
.content-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  margin-bottom: 24px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.section-title {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}
.time-filter {
  display: flex;
  gap: 8px;
}
.time-btn {
  padding: 6px 16px;
  border: 1px solid #e9ecef;
  background: #fff;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s;
}
.time-btn:hover {
  border-color: #667eea;
  color: #667eea;
}
.time-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
}

/* ========== 图表占位 ========== */
.chart-placeholder {
  height: 300px;
  background: repeating-linear-gradient(
    45deg,
    #f8f9fa,
    #f8f9fa 10px,
    #e9ecef 10px,
    #e9ecef 20px
  );
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #6c757d;
}
.chart-icon {
  font-size: 48px;
  margin-bottom: 12px;
  opacity: 0.5;
}

/* ========== 通知 ========== */
.notification-item {
  padding: 16px;
  border-radius: 8px;
  background: #f8f9fa;
  margin-bottom: 12px;
  transition: all 0.3s;
  cursor: pointer;
}
.notification-item:hover {
  background: #fff;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  transform: translateX(4px);
}
.notification-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  flex-shrink: 0;
}
.notification-icon-1 {
  background: #e3f2fd;
  color: #2196f3;
}
.notification-icon-2 {
  background: #e8f5e9;
  color: #4caf50;
}
.notification-content {
  flex: 1;
}
.notification-title {
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 4px;
}
.notification-text {
  color: #6c757d;
  font-size: 13px;
  margin-bottom: 4px;
}
.notification-time {
  color: #999;
  font-size: 12px;
}

/* ========== 项目表格 ========== */
.project-table {
  width: 100%;
}
.project-table th {
  padding: 12px 16px;
  background: #f8f9fa;
  font-weight: 600;
  color: #1a1a2e;
  border: none;
  font-size: 13px;
}
.project-table td {
  padding: 16px;
  border-bottom: 1px solid #e9ecef;
  color: #495057;
  font-size: 14px;
}
.project-table tr:hover {
  background: #f8f9fa;
}

/* ========== 状态标签 ========== */
.status-badge {
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
}
.status-planning {
  background: #fff3cd;
  color: #856404;
}
.status-construction {
  background: #cce5ff;
  color: #004085;
}
.status-completed {
  background: #d4edda;
  color: #155724;
}

/* ========== 查看全部按钮 ========== */
.view-all-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s;
}
.view-all-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}
</style>