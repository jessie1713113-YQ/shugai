<template>
  <div class="dashboard-page">
    <!-- ========== 顶部统计卡片区域 ========== -->
    <div class="row mb-4">
      <div class="col-md-3">
        <div class="dashboard-card d-flex align-items-center">
          <div class="stat-icon community">
            <i class="bi bi-building"></i>
          </div>
          <div class="ms-3">
            <div class="stat-value">{{ stats.total_communities || 0 }}</div>
            <div class="stat-label">在管小区</div>
          </div>
        </div>
      </div>

      <div class="col-md-3">
        <div class="dashboard-card d-flex align-items-center">
          <div class="stat-icon project">
            <i class="bi bi-kanban"></i>
          </div>
          <div class="ms-3">
            <div class="stat-value">{{ stats.total_projects || 0 }}</div>
            <div class="stat-label">微更新项目</div>
          </div>
        </div>
      </div>

      <div class="col-md-3">
        <div class="dashboard-card d-flex align-items-center">
          <div class="stat-icon budget">
            <i class="bi bi-currency-yen"></i>
          </div>
          <div class="ms-3">
            <div class="stat-value">{{ stats.total_budget || 0 }}万</div>
            <div class="stat-label">累计投资</div>
          </div>
        </div>
      </div>

      <div class="col-md-3">
        <div class="dashboard-card d-flex align-items-center" style="cursor: pointer" @click="startDataAnalysis">
          <div class="stat-icon facility">
            <i class="bi bi-graph-up-arrow"></i>
          </div>
          <div class="ms-3">
            <div class="stat-value" style="font-size: 18px">AI分析</div>
            <div class="stat-label">智能数据分析</div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========== 图表区域 ========== -->
    <div class="row mb-4 g-3">
      <div class="col-lg-8">
        <div class="dashboard-card">
          <div class="card-header-custom">
            <h5><i class="bi bi-bar-chart-line"></i> 项目类型分布</h5>
            <span :style="{fontSize:'12px', color: barChartHintColor}">
              <i :class="selectedCategory ? 'bi-hand-index-fill' : 'bi-hand-index'"></i>
              {{ barChartHintText }}
            </span>
          </div>
          <div class="chart-container">
            <div ref="barChartRef" style="width: 100%; height: 100%"></div>
          </div>
        </div>
      </div>

      <div class="col-lg-4">
        <div class="dashboard-card">
          <div class="card-header-custom">
            <h5><i class="bi bi-pie-chart"></i> 项目进度统计</h5>
          </div>
          <div class="chart-container-sm">
            <div ref="fundChartRef" style="width: 100%; height: 100%"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========== 数据列表区域 ========== -->
    <div class="row mb-4 g-3">
      <!-- 左侧：近期项目表格 -->
      <div class="col-lg-8">
        <div class="dashboard-card">
          <div class="card-header-custom">
            <h5><i class="bi bi-list-task"></i> 近期项目</h5>
            <router-link to="/admin/projects" class="btn btn-sm btn-outline-primary">查看全部</router-link>
          </div>
          <div class="table-responsive">
            <table class="table table-custom">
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
                  <td><strong>{{ project.name }}</strong></td>
                  <td>{{ project.community_name }}</td>
                  <td><span class="badge bg-info">{{ project.project_type_label }}</span></td>
                  <td>
                    <div class="progress-bar-custom" style="width: 120px">
                      <div
                        class="progress-fill"
                        :class="project.progress"
                        :style="{width: progressWidth(project.progress) + '%'}"
                      ></div>
                    </div>
                  </td>
                  <td>
                    <span class="badge-status" :class="project.progress">
                      {{ progressLabel(project.progress) }}
                    </span>
                  </td>
                  <td>
                    <router-link :to="'/admin/projects/' + project.id" class="btn btn-sm btn-link">详情</router-link>
                  </td>
                </tr>
                <tr v-if="recent_projects.length === 0">
                  <td colspan="6">
                    <div class="empty-state">
                      <i class="bi bi-inbox"></i>
                      <span>暂无项目数据</span>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- 右侧：小区列表 + 待办事项 -->
      <div class="col-lg-4">
        <!-- 小区列表 -->
        <div class="dashboard-card mb-3">
          <div class="card-header-custom">
            <h5><i class="bi bi-building"></i> 小区列表</h5>
          </div>
          <template v-if="recent_communities.length > 0">
            <div
              v-for="community in recent_communities"
              :key="community.id"
              class="community-item"
            >
              <div>
                <i class="bi bi-building" style="color: var(--primary-color); margin-right: 8px"></i>
                <strong style="color: var(--text-primary)">{{ community.name }}</strong>
              </div>
              <span class="badge-project-count">{{ community.projects_count }}个项目</span>
            </div>
          </template>
          <div v-else class="empty-state">
            <i class="bi bi-building"></i>
            <span>暂无小区数据</span>
          </div>
        </div>

        <!-- 待办事项 -->
        <div class="dashboard-card" style="max-height: 240px; overflow-y: auto">
          <div class="card-header-custom">
            <h5><i class="bi bi-bell"></i> 待办事项</h5>
            <span class="badge bg-primary">{{ todo_count }}</span>
          </div>
          <template v-if="todo_items.length > 0">
            <div
              v-for="(todo, idx) in todo_items"
              :key="idx"
              class="todo-item"
              @click="navigateTo(todo.link)"
            >
              <div style="flex-shrink: 0">
                <span class="priority-badge" :class="todo.priority">{{ todo.priority_label }}</span>
              </div>
              <div style="flex: 1; min-width: 0">
                <div class="todo-title">
                  <i :class="'bi ' + todo.icon" style="margin-right: 4px; color: var(--text-tertiary)"></i>
                  {{ todo.title }}
                </div>
                <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 4px">
                  <i class="bi bi-building" style="margin-right: 4px"></i>{{ todo.community }}
                </div>
                <div style="font-size: 11px; color: var(--text-tertiary)">
                  <i class="bi bi-clock" style="margin-right: 4px"></i>截止：{{ todo.deadline }}
                </div>
              </div>
              <div style="flex-shrink: 0; align-self: center">
                <a
                  :href="todo.link"
                  class="btn btn-sm todo-action-btn"
                  :class="'todo-priority-' + todo.priority"
                  @click.stop
                >处理</a>
              </div>
            </div>
          </template>
          <div v-else class="empty-state">
            <i class="bi bi-check-circle" style="color: var(--success-color)"></i>
            <span>暂无待办事项</span>
          </div>
          <div style="text-align: center; padding-top: 12px; border-top: 1px solid var(--border-color); margin-top: 8px">
            <a href="#" style="font-size: 12px; color: var(--primary-color)">查看全部 →</a>
          </div>
        </div>
      </div>
    </div>

    <!-- ========== AI分析弹窗 ========== -->
    <Teleport to="body">
      <!-- 加载中 -->
      <div v-if="aiLoading" class="analysis-overlay">
        <div class="analysis-loading-box">
          <i class="bi bi-hourglass-split" style="font-size:48px; color:#165DFF; display:block; margin-bottom:20px; animation: spin 1s linear infinite"></i>
          <h5 style="margin: 0 0 10px 0; color: #1D2129">AI数据分析中...</h5>
          <p style="margin: 0; color: #86909C; font-size: 14px">正在分析设施数据、项目进度、资金使用情况</p>
        </div>
      </div>
      <!-- 结果弹窗 -->
      <div v-if="aiResult" class="analysis-overlay" @click.self="aiResult = null">
        <div class="analysis-result-box">
          <div class="analysis-result-header">
            <h4><i class="bi bi-graph-up-arrow"></i> AI智能数据分析</h4>
            <button @click="aiResult = null" class="analysis-close-btn">&times;</button>
          </div>
          <div class="analysis-stats-grid">
            <div style="padding: 15px; background: #E8F3FF; border-radius: 10px; text-align: center">
              <div style="font-size: 28px; font-weight: bold; color: #165DFF">{{ aiResult.total_facilities }}</div>
              <div style="font-size: 12px; color: #4E5969; margin-top: 5px">设施总数</div>
            </div>
            <div style="padding: 15px; background: #E8FFEA; border-radius: 10px; text-align: center">
              <div style="font-size: 28px; font-weight: bold; color: #00B42A">{{ aiResult.facility_status_summary?.normal || 0 }}</div>
              <div style="font-size: 12px; color: #4E5969; margin-top: 5px">正常设施</div>
            </div>
            <div style="padding: 15px; background: #FFF7E8; border-radius: 10px; text-align: center">
              <div style="font-size: 28px; font-weight: bold; color: #FF7D00">{{ aiResult.facility_status_summary?.damaged || 0 }}</div>
              <div style="font-size: 12px; color: #4E5969; margin-top: 5px">损坏设施</div>
            </div>
            <div style="padding: 15px; background: #F7F8FA; border-radius: 10px; text-align: center">
              <div style="font-size: 28px; font-weight: bold; color: #86909C">{{ aiResult.project_statistics?.completed || 0 }}</div>
              <div style="font-size: 12px; color: #4E5969; margin-top: 5px">已完成项目</div>
            </div>
          </div>
          <div class="analysis-section">
            <h5 style="color: #165DFF; margin-bottom: 12px"><i class="bi bi-lightbulb"></i> 关键发现</h5>
            <div v-for="(insight, i) in (aiResult.key_insights || [])" :key="'i'+i" class="analysis-insight">
              <span>{{ insight }}</span>
            </div>
          </div>
          <div class="analysis-section">
            <h5 style="color: #00B42A; margin-bottom: 12px"><i class="bi bi-check-circle"></i> 改进建议</h5>
            <div v-for="(sug, i) in (aiResult.improvement_suggestions || [])" :key="'s'+i" class="analysis-suggestion">
              <span>{{ sug }}</span>
            </div>
          </div>
          <div class="analysis-trend">
            <strong>📈 趋势分析</strong>
            <p>{{ aiResult.trend_analysis }}</p>
          </div>
          <div class="analysis-summary">
            <strong>📝 AI总结</strong>
            <p>{{ aiResult.ai_summary }}</p>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { managementApi } from '@/api'

const router = useRouter()

// ===== 数据 =====
const stats = ref<any>({})
const recent_projects = ref<any[]>([])
const recent_communities = ref<any[]>([])
const todo_items = ref<any[]>([])
const todo_count = ref(0)
const type_progress_stats = ref<any[]>([])
const fund_by_type_stats = ref<Record<string, number>>({})
const total_all_fund = ref(0)

const barChartRef = ref<HTMLElement | null>(null)
const fundChartRef = ref<HTMLElement | null>(null)

let barChart: any = null
let fundChart: any = null
let selectedCategory: string | null = null

// ===== AI分析状态 =====
const aiLoading = ref(false)
const aiResult = ref<any>(null)

// ===== 工具函数 =====
function progressWidth(progress: string): number {
  if (progress === 'completed') return 100
  if (progress === 'construction') return 50
  return 20
}
function progressLabel(progress: string): string {
  if (progress === 'planning') return '规划中'
  if (progress === 'construction') return '进行中'
  return '已完成'
}
function navigateTo(link: string) {
  if (!link) return
  if (link.startsWith('http')) window.open(link, '_blank')
  else router.push(link)
}

// ===== 图表提示文字 =====
const barChartHintText = computed(() => {
  if (selectedCategory) return ' 已筛选：' + selectedCategory + ' | 点击空白处重置'
  return ' 点击柱子查看对应类型资金占比'
})
const barChartHintColor = computed(() => selectedCategory ? '#165DFF' : 'var(--text-tertiary)')

// ===== ECharts 动态加载 =====
let echartsModule: any = null
async function ensureEcharts() {
  if (echartsModule) return echartsModule
  echartsModule = await import('echarts')
  return echartsModule
}

const typeCategoryMap: Record<string, string[]> = {
  '基础类改造': ['加装电梯', '管网改造'],
  '完善类改造': ['外立面改造', '停车场改造', '安防设施'],
  '提升类改造': ['绿化改造', '无障碍设施', '其他']
}

function renderFundChart(fundData: {name: string; value: number}[], totalFund: number, label: string) {
  if (!fundChart) return
  const colors = ['#165DFF', '#3B82F6', '#5B8FF9', '#6BA7FF', '#94BFFF']
  fundChart.setOption({
    tooltip: { trigger: 'item', backgroundColor: 'rgba(255,255,255,0.95)', textStyle: { color: '#1D2129' } },
    series: [{
      type: 'pie', radius: ['45%', '72%'], center: ['50%', '48%'],
      data: fundData.map((item, idx) => ({
        name: item.name, value: item.value,
        itemStyle: { color: colors[idx % colors.length] }
      })),
      label: { show: true, formatter: '{b}\n{d}%', fontSize: 11, color: '#4E5969' },
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 }
    }],
    graphic: [{
      type: 'group', left: 'center', top: '46%',
      children: [
        { type: 'text', style: { text: '¥' + (totalFund / 10000).toFixed(1) + '万', textAlign: 'center', fill: '#1D2129', fontSize: 20, fontWeight: 'bold' } },
        { type: 'text', style: { text: label, textAlign: 'center', fill: '#86909C', fontSize: 12, y: 24 } }
      ]
    }]
  }, true)
}

async function initCharts() {
  const echarts = await ensureEcharts()
  if (!barChartRef.value || !fundChartRef.value) return

  if (barChart) barChart.dispose()
  if (fundChart) fundChart.dispose()

  barChart = echarts.init(barChartRef.value)
  fundChart = echarts.init(fundChartRef.value)

  const categoryData = type_progress_stats.value.map((item: any) => item.type)
  const completedData = type_progress_stats.value.map((item: any) => item.completed || 0)
  const constructionData = type_progress_stats.value.map((item: any) => item.construction || 0)
  const planningData = type_progress_stats.value.map((item: any) => item.planning || 0)
  const totalData = categoryData.map((_: any, i: number) => completedData[i] + constructionData[i] + planningData[i])
  const yAxisMax = Math.ceil(Math.max(...totalData, 1) * 1.2)

  barChart.setOption({
    grid: { left: '8%', right: '5%', bottom: '10%', top: '18%', containLabel: true },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255,255,255,0.95)',
      formatter: (params: any) => {
        const dataIndex = params.dataIndex
        let result = `<strong>${params.name}</strong><br/>`
        if (completedData[dataIndex] > 0) result += `<span style="color:#00B42A">●</span> 已完成：${completedData[dataIndex]}<br/>`
        if (constructionData[dataIndex] > 0) result += `<span style="color:#165DFF">●</span> 进行中：${constructionData[dataIndex]}<br/>`
        if (planningData[dataIndex] > 0) result += `<span style="color:#FF7D00">●</span> 规划中：${planningData[dataIndex]}<br/>`
        result += `<strong>总数：${totalData[dataIndex]}</strong>`
        return result
      }
    },
    legend: { data: ['已完成', '进行中', '规划中'], top: 0, right: '2%' },
    xAxis: { type: 'category', data: categoryData, axisLabel: { fontSize: 14, fontWeight: 600 } },
    yAxis: { type: 'value', min: 0, max: yAxisMax, minInterval: 1, splitLine: { lineStyle: { type: 'dashed' } } },
    series: [
      { name: '已完成', type: 'bar', stack: 'total', barWidth: '60%', data: completedData, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#00B42A' }, { offset: 1, color: '#23C343' }]) } },
      { name: '进行中', type: 'bar', stack: 'total', barWidth: '60%', data: constructionData, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#165DFF' }, { offset: 1, color: '#4080FF' }]) } },
      { name: '规划中', type: 'bar', stack: 'total', barWidth: '60%', data: planningData, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#FF7D00' }, { offset: 1, color: '#FF9A3E' }]) } },
      { name: '总数', type: 'bar', stack: 'total', barWidth: '60%', data: totalData, silent: true, itemStyle: { color: 'transparent' }, label: { show: true, position: 'top', fontSize: 14, fontWeight: 'bold', formatter: '{c}个' } }
    ]
  })

  const allFundData = Object.entries(fund_by_type_stats.value)
    .filter(([, v]) => v > 0)
    .map(([n, v]) => ({ name: n, value: v }))
  renderFundChart(allFundData, total_all_fund.value, '全部项目')

  // 点击柱子联动
  barChart.on('click', (params: any) => {
    const clickedType = params.name
    let matchedCategory: string | null = null
    for (const [cat, types] of Object.entries(typeCategoryMap)) {
      if (types.includes(clickedType)) { matchedCategory = cat; break }
    }
    if (!matchedCategory) return

    selectedCategory = matchedCategory
    const highlightIndices = categoryData.map((name: string) => typeCategoryMap[matchedCategory!].includes(name) ? 1 : 0.3)
    barChart.setOption({
      series: [
        { data: completedData.map((v: number, i: number) => ({ value: v, itemStyle: { opacity: highlightIndices[i] } })) },
        { data: constructionData.map((v: number, i: number) => ({ value: v, itemStyle: { opacity: highlightIndices[i] } })) },
        { data: planningData.map((v: number, i: number) => ({ value: v, itemStyle: { opacity: highlightIndices[i] } })) },
        { data: totalData.map((v: number, i: number) => ({ value: v, itemStyle: { opacity: highlightIndices[i] } })) }
      ]
    })

    const catTypes = typeCategoryMap[matchedCategory]
    const catFundData = catTypes.map(t => ({ name: t, value: fund_by_type_stats.value[t] || 0 })).filter(d => d.value > 0)
    const catTotal = catFundData.reduce((sum, d) => sum + d.value, 0)
    renderFundChart(catFundData, catTotal, matchedCategory)
  })

  // 点击空白重置
  barChart.getZr().on('click', (event: any) => {
    if (!event.target) {
      selectedCategory = null
      barChart.setOption({
        series: [
          { data: completedData },
          { data: constructionData },
          { data: planningData },
          { data: totalData }
        ]
      })
      renderFundChart(allFundData, total_all_fund.value, '全部项目')
    }
  })

  window.addEventListener('resize', handleResize)
}

function handleResize() {
  barChart?.resize()
  fundChart?.resize()
}

// ===== AI分析 =====
async function startDataAnalysis() {
  if (!confirm('🤖 确定要启动AI数据分析吗？\n\nAI将分析小区统计数据，生成深度洞察和改进建议。')) return
  aiLoading.value = true
  try {
    const r = await managementApi.aiAnalyze()
    if (r.data.success) {
      aiResult.value = r.data.analysis
    } else {
      alert('AI分析失败：' + r.data.error)
    }
  } catch (err: any) {
    alert('请求失败：' + (err.message || '未知错误'))
  } finally {
    aiLoading.value = false
  }
}

// ===== 数据加载 =====
onMounted(async () => {
  try {
    const r = await managementApi.dashboard()
    const d = r.data.data || r.data
    stats.value = d.stats || d
    recent_projects.value = d.recent_projects || []
    recent_communities.value = d.recent_communities || []
    todo_items.value = d.todo_items || []
    todo_count.value = d.todo_count || 0
    type_progress_stats.value = d.type_progress_stats || []
    fund_by_type_stats.value = d.fund_by_type_stats || {}
    total_all_fund.value = d.total_all_fund || 0

    await nextTick()
    if (type_progress_stats.value.length > 0) {
      initCharts()
    }
  } catch {}
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  barChart?.dispose()
  fundChart?.dispose()
})
</script>

<style scoped>
/* ========== CSS变量（与原版dashboard.html 完全一致） ========== */
.dashboard-page {
  --primary-color: #165DFF;
  --primary-light: #E8F3FF;
  --primary-dark: #0E42D2;
  --success-color: #00B42A;
  --warning-color: #FF7D00;
  --danger-color: #F53F3F;
  --text-primary: #1D2129;
  --text-secondary: #4E5969;
  --text-tertiary: #86909C;
  --border-color: #E5E6EB;
  --bg-hover: #F7F8FA;
}

/* ========== 卡片通用样式 ========== */
.dashboard-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid var(--border-color);
  margin-bottom: 24px;
}
.dashboard-card:hover {
  box-shadow: 0 4px 16px rgba(22, 93, 255, 0.12);
  transform: translateY(-2px);
  border-color: var(--primary-color);
}

/* ========== 统计卡片 ========== */
.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  color: #fff;
  box-shadow: 0 4px 12px rgba(22, 93, 255, 0.25);
  transition: all 0.3s ease;
}
.dashboard-card:hover .stat-icon {
  transform: scale(1.05) rotate(5deg);
  box-shadow: 0 6px 16px rgba(22, 93, 255, 0.35);
}
.stat-icon.community {
  background: linear-gradient(135deg, #165DFF 0%, #0E42D2 100%);
}
.stat-icon.project {
  background: linear-gradient(135deg, #3B82F6 0%, #165DFF 100%);
}
.stat-icon.budget {
  background: linear-gradient(135deg, #5B8FF9 0%, #3B82F6 100%);
}
.stat-icon.facility {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}
.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
  letter-spacing: -0.5px;
}
.stat-label {
  color: var(--text-secondary);
  font-size: 14px;
  margin-top: 6px;
  font-weight: 500;
}

/* ========== 卡片头部 ========== */
.card-header-custom {
  border-bottom: 2px solid var(--border-color);
  padding-bottom: 16px;
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-header-custom h5 {
  margin: 0;
  font-weight: 600;
  color: var(--text-primary);
  font-size: 17px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.card-header-custom h5 i {
  color: var(--primary-color);
  font-size: 18px;
}

/* ========== 进度条 ========== */
.progress-bar-custom {
  height: 12px;
  border-radius: 6px;
  background: #F2F3F5;
  overflow: hidden;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.08);
}
.progress-fill {
  height: 100%;
  border-radius: 6px;
  transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}
.progress-fill.completed {
  background: linear-gradient(90deg, #00B42A 0%, #23C343 100%);
  box-shadow: 0 2px 4px rgba(0, 180, 42, 0.3);
}
.progress-fill.construction {
  background: linear-gradient(90deg, #165DFF 0%, #4080FF 100%);
  box-shadow: 0 2px 4px rgba(22, 93, 255, 0.3);
}
.progress-fill.planning {
  background: linear-gradient(90deg, #FF7D00 0%, #FF9A3E 100%);
  box-shadow: 0 2px 4px rgba(255, 125, 0, 0.3);
}

/* ========== 状态标签 ========== */
.badge-status {
  padding: 6px 14px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  display: inline-block;
  letter-spacing: 0.3px;
}
.badge-status.planning {
  background: #FFF7E8;
  color: #D46B08;
  border: 1px solid #FFD591;
}
.badge-status.construction {
  background: #E8F3FF;
  color: #0E42D2;
  border: 1px solid #ADC6FF;
}
.badge-status.completed {
  background: #E8FFEA;
  color: #008020;
  border: 1px solid #A3E635;
}

/* ========== 表格 ========== */
.table-custom {
  margin-bottom: 0;
}
.table-custom th {
  border-bottom: 2px solid var(--border-color);
  color: var(--text-secondary);
  font-weight: 600;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 14px 12px;
  background: #FAFBFC;
}
.table-custom td {
  vertical-align: middle;
  padding: 16px 12px;
  border-bottom: 1px solid var(--border-color);
  color: var(--text-primary);
  font-size: 14px;
}
.table-custom tbody tr {
  transition: all 0.2s ease;
}
.table-custom tbody tr:hover {
  background: var(--primary-light);
  transform: scale(1.005);
  box-shadow: 0 2px 8px rgba(22, 93, 255, 0.08);
}

/* ========== 图表容器 ========== */
.chart-container {
  position: relative;
  height: 320px;
  width: 100%;
}
.chart-container-sm {
  position: relative;
  height: 280px;
  width: 100%;
}

/* ========== 按钮 ========== */
.btn-outline-primary {
  border-color: var(--primary-color);
  color: var(--primary-color);
  font-weight: 500;
  transition: all 0.3s ease;
}
.btn-outline-primary:hover {
  background: var(--primary-color);
  border-color: var(--primary-color);
  box-shadow: 0 4px 12px rgba(22, 93, 255, 0.3);
}
.btn-link {
  color: var(--primary-color);
  font-weight: 500;
  text-decoration: none;
  transition: all 0.2s ease;
}
.btn-link:hover {
  color: var(--primary-dark);
  text-decoration: underline;
}

/* ========== 待办事项 ========== */
.todo-item {
  padding: 14px 0;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: flex-start;
  gap: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  border-radius: 8px;
  padding-left: 8px;
  padding-right: 8px;
}
.todo-item:hover {
  background: var(--primary-light);
  margin-left: -8px;
  margin-right: -8px;
  padding-left: 16px;
  padding-right: 16px;
}
.todo-item:last-child {
  border-bottom: none;
}
.todo-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ========== 小区列表项 ========== */
.community-item {
  padding: 12px 0;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: all 0.2s ease;
}
.community-item:hover {
  background: var(--primary-light);
  margin: 0 -12px;
  padding-left: 12px;
  padding-right: 12px;
  border-radius: 6px;
}
.community-item:last-child {
  border-bottom: none;
}

/* ========== 优先级标签 ========== */
.priority-badge {
  display: inline-block;
  padding: 3px 10px;
  font-size: 11px;
  border-radius: 4px;
  font-weight: 600;
  letter-spacing: 0.3px;
}
.priority-badge.high {
  background: #FFECE8;
  color: #DC2626;
  border: 1px solid #FECACA;
}
.priority-badge.medium {
  background: #FEF3C7;
  color: #D97706;
  border: 1px solid #FDE68A;
}
.priority-badge.low {
  background: #F3F4F6;
  color: #6B7280;
  border: 1px solid #E5E7EB;
}

/* ========== 待办处理按钮 ========== */
.todo-action-btn {
  padding: 4px 12px;
  font-size: 12px;
  border-radius: 6px;
  white-space: nowrap;
}
.todo-priority-high {
  background: var(--danger-color);
  color: #fff;
  border: none;
}
.todo-priority-medium {
  background: var(--primary-color);
  color: #fff;
  border: none;
}
.todo-priority-low {
  background: #F3F4F6;
  color: var(--text-primary);
  border: 1px solid var(--border-color);
}

/* ========== 滚动条美化 ========== */
.dashboard-page ::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.dashboard-page ::-webkit-scrollbar-track {
  background: #F2F3F5;
  border-radius: 3px;
}
.dashboard-page ::-webkit-scrollbar-thumb {
  background: #C9CDD4;
  border-radius: 3px;
}
.dashboard-page ::-webkit-scrollbar-thumb:hover {
  background: #86909C;
}

/* ========== 徽章 ========== */
.badge-project-count {
  background: var(--primary-light);
  color: var(--primary-color);
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 600;
  border: 1px solid #ADC6FF;
}
.badge.bg-primary {
  background: var(--primary-color) !important;
}
.badge.bg-info {
  background: var(--primary-light) !important;
  color: var(--primary-color) !important;
  border: 1px solid #ADC6FF;
  font-weight: 500;
  padding: 5px 12px;
}

/* ========== 空状态 ========== */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: var(--text-tertiary);
}
.empty-state i {
  font-size: 48px;
  margin-bottom: 12px;
  opacity: 0.5;
}
.empty-state span {
  font-size: 14px;
}

/* ========== AI分析弹窗 ========== */
.analysis-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
}
.analysis-loading-box {
  background: #fff;
  border-radius: 16px;
  padding: 40px;
  text-align: center;
  max-width: 400px;
}
.analysis-result-box {
  background: #fff;
  border-radius: 16px;
  padding: 30px;
  max-width: 700px;
  max-height: 80vh;
  overflow-y: auto;
  width: 90%;
}
.analysis-result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  border-bottom: 2px solid #E5E6EB;
  padding-bottom: 15px;
}
.analysis-result-header h4 {
  margin: 0;
  color: #165DFF;
}
.analysis-close-btn {
  background: none;
  border: none;
  font-size: 28px;
  color: #86909C;
  cursor: pointer;
}
.analysis-stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}
.analysis-section {
  margin-bottom: 20px;
}
.analysis-insight {
  padding: 12px 15px;
  background: #F7F8FA;
  border-radius: 8px;
  margin-bottom: 8px;
  border-left: 3px solid #165DFF;
  color: #1D2129;
  font-size: 14px;
}
.analysis-suggestion {
  padding: 12px 15px;
  background: #E8FFEA;
  border-radius: 8px;
  margin-bottom: 8px;
  border-left: 3px solid #00B42A;
  color: #1D2129;
  font-size: 14px;
}
.analysis-trend {
  padding: 15px;
  background: #FFF7E8;
  border-radius: 10px;
  margin-bottom: 15px;
}
.analysis-trend strong {
  color: #FF7D00;
}
.analysis-trend p {
  margin: 8px 0 0 0;
  font-size: 14px;
  color: #4E5969;
}
.analysis-summary {
  padding: 15px;
  background: #F7F8FA;
  border-radius: 10px;
}
.analysis-summary strong {
  color: #4E5969;
}
.analysis-summary p {
  margin: 8px 0 0 0;
  font-size: 14px;
  color: #1D2129;
}

/* ========== 动画 ========== */
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>