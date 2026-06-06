<template>
  <div class="screen-container">
    <!-- 顶部栏 -->
    <header class="top-bar">
      <span class="title">老旧小区改造数字管理平台</span>
      <button class="back-btn" @click="goBack">← 返回仪表盘</button>
      <div class="stats-row">
        <div class="stat-item">
          <span class="stat-value">{{ stats.totalCommunities !== 0 ? stats.totalCommunities : (loading ? '--' : 0) }}</span>
          <span class="stat-label">改造小区总数</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.activeProjects !== 0 ? stats.activeProjects : (loading ? '--' : 0) }}</span>
          <span class="stat-label">进行中项目</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.totalFunds !== '0' ? stats.totalFunds : (loading ? '--' : '0') }}</span>
          <span class="stat-label">资金总额(万元)</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.totalDangers !== 0 ? stats.totalDangers : (loading ? '--' : 0) }}</span>
          <span class="stat-label">安全隐患</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.satisfaction >= 0 ? stats.satisfaction + '%' : '--' }}</span>
          <span class="stat-label">居民满意度</span>
        </div>
      </div>
      <span class="clock">{{ currentTime }}</span>
    </header>

    <!-- 主区域：三栏布局 -->
    <main class="main-area">
      <!-- ========== 左侧面板 ========== -->
      <aside class="left-panel">
        <!-- 区块1：小区概览 30% -->
        <section class="block" style="height: 30%">
          <div class="block-title">小区概览</div>
          <div class="block-body">
            <div class="community-item" v-for="item in communityList" :key="item.id || item.name">
              <span class="community-name">{{ item.name }}</span>
              <span
                class="status-tag"
                :style="{
                  color: item.status === 'completed' ? '#22c55e' : item.status === 'pending' ? '#6b7280' : '#f59e0b',
                  background: item.status === 'completed' ? 'rgba(34,197,94,0.15)' : item.status === 'pending' ? 'rgba(107,114,128,0.15)' : 'rgba(245,158,11,0.15)',
                  borderColor: item.status === 'completed' ? '#22c55e' : item.status === 'pending' ? '#6b7280' : '#f59e0b'
                }"
              >
                {{ item.status === 'completed' ? '已完成' : item.status === 'pending' ? '待启动' : '改造中' }}
              </span>
            </div>
            <div v-if="communityList.length === 0" style="color: rgba(255,255,255,0.35); font-size: 12px; padding: 16px 0; text-align: center">
              暂无小区数据
            </div>
          </div>
        </section>

        <!-- 区块2：改造类型分布 35% -->
        <section class="block" style="height: 35%">
          <div class="block-title">改造类型分布</div>
          <div class="block-body">
            <div class="progress-item" v-for="item in progressItems" :key="item.label">
              <div class="progress-label">
                <span>{{ item.label }}</span>
                <span class="progress-percent">{{ item.percent }}%</span>
              </div>
              <div class="progress-bar">
                <div class="progress-fill" :style="{ width: item.percent + '%' }"></div>
              </div>
            </div>
          </div>
        </section>

        <!-- 区块3：今日动态 35% -->
        <section class="block" style="height: 35%">
          <div class="block-title">今日动态</div>
          <div class="block-body">
            <div class="activity-item" v-for="item in activities" :key="item.time">
              <span class="activity-dot" :style="{ background: item.dotColor }"></span>
              <span class="activity-time">{{ item.time }}</span>
              <span class="activity-content">{{ item.content }}</span>
            </div>
          </div>
        </section>
      </aside>

      <!-- ========== 中间区域 ========== -->
      <div id="cesium-container" class="center-area cesium-container"></div>

      <!-- ========== 右侧面板 ========== -->
      <aside class="right-panel">
        <!-- 区块1：安全预警 50% -->
        <section class="block" style="height: 50%">
          <div class="block-title">安全预警</div>
          <div class="block-body">
            <div class="warning-item" v-for="item in warnings" :key="item.id">
              <span class="warning-level" :style="{ color: item.levelColor, background: item.levelBg }">
                {{ item.levelText }}
              </span>
              <div class="warning-info">
                <span class="warning-content">{{ item.content }}</span>
                <span class="warning-time">{{ item.time }}</span>
              </div>
            </div>
          </div>
        </section>

        <!-- 区块2：最新反馈 50% -->
        <section class="block" style="height: 50%">
          <div class="block-title">最新反馈</div>
          <div class="block-body">
            <div class="feedback-item" v-for="item in feedbacks" :key="item.id">
              <div class="feedback-avatar">{{ item.avatar }}</div>
              <div class="feedback-info">
                <span class="feedback-content">{{ item.content }}</span>
                <span class="feedback-time">{{ item.time }}</span>
              </div>
            </div>
          </div>
        </section>
      </aside>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import * as Cesium from 'cesium'
import 'cesium/Source/Widgets/widgets.css'

// ===== Cesium Viewer 引用 =====
const viewerRef = ref<any>(null)
const loading = ref(true)

// ===== 指标数据 =====
const stats = reactive({
  totalCommunities: 0 as number,
  activeProjects: 0 as number,
  totalFunds: '0' as string,
  totalDangers: 0 as number,
  satisfaction: -1 as number,
})

// ===== 小区列表（Cesium 标注 + 左侧面板共用） =====
const communityList = ref<any[]>([])

// ===== 路由跳转 =====
const router = useRouter()
function goBack() {
  router.push({ name: 'Dashboard' })
}

// ===== 时钟 =====
const currentTime = ref('')

function updateTime() {
  const now = new Date()
  const y = now.getFullYear()
  const m = String(now.getMonth() + 1).padStart(2, '0')
  const d = String(now.getDate()).padStart(2, '0')
  const h = String(now.getHours()).padStart(2, '0')
  const mi = String(now.getMinutes()).padStart(2, '0')
  const s = String(now.getSeconds()).padStart(2, '0')
  currentTime.value = `${y}-${m}-${d} ${h}:${mi}:${s}`
}

let timer: ReturnType<typeof setInterval> | null = null

async function loadStats() {
  try {
    const token = localStorage.getItem('token')
    const headers = { Authorization: `Bearer ${token}` }

    const [dashRes, dangerRes, fundRes] = await Promise.all([
      axios.get('/api/management/dashboard', { headers }),
      axios.get('/api/management/danger/list', { 
        params: { page: 1, page_size: 100 }, 
        headers 
      }),
      axios.get('/api/management/fund/list', { 
        params: { page: 1, page_size: 100 }, 
        headers 
      })
    ])
    console.log('dashboard返回:', dashRes.data)
    console.log('dangers返回:', dangerRes.data)
    console.log('funds返回:', fundRes.data)

    // 根据打印结果赋值，先用以下方式尝试：
    const dash = dashRes.data.data || dashRes.data
    stats.totalCommunities = dash.total_communities
      || dash.community_count
      || dash.total
      || 0

    stats.activeProjects = dash.active_projects
      || dash.project_count
      || 0

    const dangers = dangerRes.data.data?.items || dangerRes.data.items || []
    stats.totalDangers = dangers.length

    const funds = fundRes.data.data?.items || fundRes.data.items || []
    const total = funds.reduce((sum: number, f: any) => sum + (f.amount || 0), 0)
    stats.totalFunds = total > 10000 ? (total / 10000).toFixed(1) + '亿' : total.toFixed(0)

    stats.satisfaction = dash.satisfaction ?? -1

    // 填充左侧小区列表
    const communities = dash.recent_communities || []
    communityList.value = communities.slice(0, 5).map((c: any) => ({
      id: c.id,
      name: c.name,
      status: c.projects_count > 0 ? 'in_progress' : 'pending',
    }))

    loading.value = false

  } catch(e) {
    console.warn('统计数据加载失败', e)
    stats.satisfaction = -1
    loading.value = false
  }
}

onMounted(async () => {
  updateTime()
  timer = setInterval(updateTime, 1000)

  // 并行加载统计数据
  loadStats()

  // 等 DOM 渲染完成后再初始化 Cesium
  await nextTick()

  const TIANDITU_KEY = import.meta.env.VITE_TIANDITU_KEY || ''

  // 先用空底图初始化，避免加载错误
  const viewer = new Cesium.Viewer('cesium-container', {
    animation: false,
    baseLayerPicker: false,
    fullscreenButton: false,
    geocoder: false,
    homeButton: false,
    infoBox: false,
    sceneModePicker: false,
    selectionIndicator: false,
    timeline: false,
    navigationHelpButton: false,
    navigationInstructionsInitiallyVisible: false,
    imageryProvider: false as any,
    skyBox: false as any,
    skyAtmosphere: false as any
  } as any)

  // 设置背景色
  viewer.scene.backgroundColor = Cesium.Color.fromCssColorString('#040e1a')

  // 手动添加天地图卫星影像层
  const imgLayer = new Cesium.WebMapTileServiceImageryProvider({
    url: `https://t0.tianditu.gov.cn/img_w/wmts?tk=${TIANDITU_KEY}`,
    layer: 'img',
    style: 'default',
    format: 'tiles',
    tileMatrixSetID: 'w',
    credit: new Cesium.Credit('天地图'),
    maximumLevel: 18
  })
  viewer.imageryLayers.addImageryProvider(imgLayer)

  // 叠加天地图标注层
  const ciaLayer = new Cesium.WebMapTileServiceImageryProvider({
    url: `https://t0.tianditu.gov.cn/cia_w/wmts?tk=${TIANDITU_KEY}`,
    layer: 'cia',
    style: 'default',
    format: 'tiles',
    tileMatrixSetID: 'w',
    credit: new Cesium.Credit(''),
    maximumLevel: 18
  })
  viewer.imageryLayers.addImageryProvider(ciaLayer)

  viewer.scene.globe.depthTestAgainstTerrain = false
  viewer.scene.globe.showGroundAtmosphere = false

  // 飞到广西南宁
  viewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(108.366, 22.817, 80000),
    orientation: {
      heading: Cesium.Math.toRadians(0),
      pitch: Cesium.Math.toRadians(-50),
      roll: 0
    },
    duration: 2
  })

  viewerRef.value = viewer

  // ===== 加载小区数据并绘制 Cesium 标注 =====
  try {
    const token = localStorage.getItem('token')
    const res = await axios.get('/api/community/list', {
      params: { page: 1, page_size: 50 },
      headers: { Authorization: `Bearer ${token}` }
    })
    const communities = res.data?.data?.items || res.data?.items || []

    // 填充左侧面板"小区概览"列表数据
    communityList.value = communities.slice(0, 5)

    // 没有真实坐标时的默认分散坐标（南宁市区）
    const defaultCoords = [
      { lng: 108.3665, lat: 22.8170 },
      { lng: 108.3800, lat: 22.8250 },
      { lng: 108.3520, lat: 22.8100 },
      { lng: 108.3900, lat: 22.8080 },
      { lng: 108.3450, lat: 22.8300 },
      { lng: 108.3750, lat: 22.8350 },
      { lng: 108.3600, lat: 22.8050 }
    ]

    communities.forEach((community: any, index: number) => {
      const coord = defaultCoords[index % defaultCoords.length]
      const lng = community.longitude || coord.lng
      const lat = community.latitude || coord.lat

      // 根据状态判断颜色
      const statusColor =
        community.status === 'completed' ? '#22c55e' :
        community.status === 'pending' ? '#6b7280' : '#00d4ff'

      viewer.entities.add({
        position: Cesium.Cartesian3.fromDegrees(lng, lat, 0),
        point: {
          pixelSize: 16,
          color: Cesium.Color.fromCssColorString(statusColor),
          outlineColor: Cesium.Color.WHITE,
          outlineWidth: 2,
          disableDepthTestDistance: Number.POSITIVE_INFINITY
        },
        label: {
          text: community.name || '未命名小区',
          font: 'bold 13px Microsoft YaHei',
          fillColor: Cesium.Color.WHITE,
          outlineColor: Cesium.Color.BLACK,
          outlineWidth: 2,
          style: Cesium.LabelStyle.FILL_AND_OUTLINE,
          verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
          pixelOffset: new Cesium.Cartesian2(0, -22),
          disableDepthTestDistance: Number.POSITIVE_INFINITY,
          showBackground: true,
          backgroundColor: Cesium.Color.fromCssColorString('#040e1a').withAlpha(0.8),
          backgroundPadding: new Cesium.Cartesian2(8, 4)
        }
      })
    })

    // 点击标注点弹出信息窗口
    viewer.screenSpaceEventHandler.setInputAction((click: any) => {
      const picked = viewer.scene.pick(click.position)
      if (Cesium.defined(picked) && picked.id) {
        const entity = picked.id
        if (entity.label && entity.position) {
          const name = entity.label.text?.getValue() || '未命名小区'
          const cartographic = Cesium.Cartographic.fromCartesian(entity.position.getValue(Cesium.JulianDate.now()))
          const lng = Cesium.Math.toDegrees(cartographic.longitude).toFixed(4)
          const lat = Cesium.Math.toDegrees(cartographic.latitude).toFixed(4)
          entity.description = `<div style="color:#fff;font-size:13px;padding:4px 8px">${name}<br/>经度: ${lng} 纬度: ${lat}</div>`
          viewer.selectedEntity = entity
        }
      }
    }, Cesium.ScreenSpaceEventType.LEFT_CLICK)

  } catch(e) {
    console.warn('小区标注加载失败', e)
  }
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
  if (viewerRef.value && !viewerRef.value.isDestroyed()) {
    viewerRef.value.destroy()
  }
})

// ===== 模拟数据 =====

// 左侧 - 改造类型分布
const progressItems = [
  { label: '基础类改造', percent: 65 },
  { label: '完善类改造', percent: 45 },
  { label: '提升类改造', percent: 20 },
]

// 左侧 - 今日动态
const activities = [
  { time: '14:30', content: '翠苑新村完成外墙保温层验收', dotColor: '#22c55e' },
  { time: '11:15', content: '景芳小区电梯加装申请已提交', dotColor: '#f59e0b' },
  { time: '08:00', content: '和睦新村消防通道整改通知下发', dotColor: '#ef4444' },
]

// 右侧 - 安全预警
const warnings = [
  { id: 1, levelText: '严重', levelColor: '#ef4444', levelBg: 'rgba(239,68,68,0.15)', content: '翠苑新村3号楼脚手架倾斜', time: '14:25' },
  { id: 2, levelText: '高危', levelColor: '#f97316', levelBg: 'rgba(249,115,22,0.15)', content: '景芳小区施工区域未设围挡', time: '13:10' },
  { id: 3, levelText: '中等', levelColor: '#eab308', levelBg: 'rgba(234,179,8,0.15)', content: '和睦新村临时用电线路老化', time: '10:45' },
  { id: 4, levelText: '严重', levelColor: '#ef4444', levelBg: 'rgba(239,68,68,0.15)', content: '翠苑新村基坑监测数据异常', time: '09:30' },
]

// 右侧 - 最新反馈
const feedbacks = [
  { id: 1, avatar: '张', content: '翠苑新村施工噪音扰民，建议调整作业时间', time: '15:02' },
  { id: 2, avatar: '李', content: '景芳小区绿化恢复进度太慢，希望加快', time: '12:38' },
  { id: 3, avatar: '王', content: '和睦新村楼道照明已修复，表示感谢', time: '09:15' },
]
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.screen-container {
  width: 100vw;
  height: 100vh;
  background-color: #040e1a;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* ===== 顶部栏 ===== */
.top-bar {
  height: 64px;
  background: rgba(0, 20, 50, 0.9);
  border-bottom: 1px solid rgba(0, 212, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  flex-shrink: 0;
}

.top-bar .title {
  color: #00d4ff;
  font-size: 20px;
  font-weight: bold;
}

/* ===== 返回仪表盘按钮 ===== */
.back-btn {
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.3);
  color: #00d4ff;
  padding: 5px 12px;
  cursor: pointer;
  font-size: 13px;
  border-radius: 4px;
  transition: all 0.2s;
  margin-left: 16px;
  flex-shrink: 0;
  line-height: 1.4;
}
.back-btn:hover {
  background: rgba(0, 212, 255, 0.2);
  border-color: #00d4ff;
  box-shadow: 0 0 8px rgba(0, 212, 255, 0.3);
  color: #ffffff;
}

.top-bar .clock {
  color: #ffffff;
  font-size: 16px;
  font-family: monospace;
}

/* ===== 顶部指标栏 ===== */
.stats-row {
  display: flex;
  gap: 28px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.stat-value {
  color: #00d4ff;
  font-size: 18px;
  font-weight: bold;
  font-family: monospace;
  text-shadow: 0 0 8px rgba(0, 212, 255, 0.5);
}

.stat-label {
  color: rgba(255, 255, 255, 0.55);
  font-size: 11px;
}

/* ===== 主区域 ===== */
.main-area {
  flex: 1;
  display: flex;
  gap: 12px;
  padding: 12px;
  min-height: 0;
}

/* ===== 左侧面板 ===== */
.left-panel {
  width: 280px;
  flex-shrink: 0;
  background: rgba(0, 20, 50, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.2);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ===== 右侧面板 ===== */
.right-panel {
  width: 280px;
  flex-shrink: 0;
  background: rgba(0, 20, 50, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.2);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ===== 中间区域（Cesium 地图） ===== */
.center-area {
  flex: 1;
  border: 1px solid rgba(0, 212, 255, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.cesium-container {
  padding: 0;
  background: #000;
}

/* ===== 区块通用 ===== */
.block {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.block-title {
  color: #00d4ff;
  font-size: 13px;
  font-weight: bold;
  border-left: 3px solid #00d4ff;
  padding-left: 8px;
  line-height: 1;
  margin: 12px 12px 8px 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(0, 212, 255, 0.1);
  flex-shrink: 0;
}

.block-body {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 0 12px 8px 12px;
}

.block-body::-webkit-scrollbar {
  width: 3px;
}

.block-body::-webkit-scrollbar-thumb {
  background: rgba(0, 212, 255, 0.2);
  border-radius: 2px;
}

/* ===== 小区概览 ===== */
.community-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid rgba(0, 212, 255, 0.06);
}

.community-item:last-child {
  border-bottom: none;
}

.community-name {
  color: rgba(255, 255, 255, 0.85);
  font-size: 13px;
}

.status-tag {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 2px;
  border: 1px solid;
  white-space: nowrap;
}

/* ===== 进度条 ===== */
.progress-item {
  margin-bottom: 14px;
}

.progress-item:last-child {
  margin-bottom: 0;
}

.progress-label {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.75);
}

.progress-percent {
  color: #00d4ff;
  font-weight: bold;
}

.progress-bar {
  height: 8px;
  background: rgba(0, 212, 255, 0.1);
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #00d4ff;
  border-radius: 4px;
}

/* ===== 今日动态 ===== */
.activity-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 7px 0;
  border-bottom: 1px solid rgba(0, 212, 255, 0.06);
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-top: 5px;
  flex-shrink: 0;
}

.activity-time {
  color: rgba(0, 212, 255, 0.6);
  font-size: 11px;
  font-family: monospace;
  flex-shrink: 0;
  width: 32px;
}

.activity-content {
  color: rgba(255, 255, 255, 0.75);
  font-size: 12px;
  line-height: 1.4;
}

/* ===== 安全预警 ===== */
.warning-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 7px 0;
  border-bottom: 1px solid rgba(0, 212, 255, 0.06);
}

.warning-item:last-child {
  border-bottom: none;
}

.warning-level {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 2px;
  flex-shrink: 0;
  white-space: nowrap;
  font-weight: bold;
}

.warning-info {
  flex: 1;
  min-width: 0;
}

.warning-content {
  display: block;
  color: rgba(255, 255, 255, 0.85);
  font-size: 12px;
  line-height: 1.4;
  margin-bottom: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.warning-time {
  display: block;
  color: rgba(0, 212, 255, 0.5);
  font-size: 11px;
  font-family: monospace;
}

/* ===== 最新反馈 ===== */
.feedback-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid rgba(0, 212, 255, 0.06);
}

.feedback-item:last-child {
  border-bottom: none;
}

.feedback-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(0, 212, 255, 0.2);
  color: #00d4ff;
  font-size: 14px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.feedback-info {
  flex: 1;
  min-width: 0;
}

.feedback-content {
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
  line-height: 1.5;
  margin-bottom: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.feedback-time {
  display: block;
  color: rgba(0, 212, 255, 0.5);
  font-size: 11px;
  font-family: monospace;
}

</style>