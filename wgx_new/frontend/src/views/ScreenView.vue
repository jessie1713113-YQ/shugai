<template>
  <div class="screen-container">
    <!-- 顶部栏 -->
    <header class="top-bar">
      <span class="title">老旧小区改造数字管理平台</span>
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
            <div class="community-item" v-for="item in communities" :key="item.name">
              <span class="community-name">{{ item.name }}</span>
              <span class="status-tag" :style="{ color: item.statusColor, background: item.statusBg, borderColor: item.statusColor }">
                {{ item.statusText }}
              </span>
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
      <section class="center-area">
        <span class="placeholder-text">CIM地图区域</span>
      </section>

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
import { ref, onMounted, onUnmounted } from 'vue'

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

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
})

// ===== 模拟数据 =====

// 左侧 - 小区概览
const communities = [
  { name: '翠苑新村', statusText: '改造中', statusColor: '#f59e0b', statusBg: 'rgba(245,158,11,0.15)' },
  { name: '景芳小区', statusText: '已完成', statusColor: '#22c55e', statusBg: 'rgba(34,197,94,0.15)' },
  { name: '和睦新村', statusText: '待启动', statusColor: '#6b7280', statusBg: 'rgba(107,114,128,0.15)' },
]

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

.top-bar .clock {
  color: #ffffff;
  font-size: 16px;
  font-family: monospace;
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

/* ===== 中间区域 ===== */
.center-area {
  flex: 1;
  background: rgba(0, 212, 255, 0.03);
  border: 1px solid rgba(0, 212, 255, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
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

/* ===== 占位文字 ===== */
.placeholder-text {
  color: rgba(0, 212, 255, 0.4);
  font-size: 18px;
  letter-spacing: 2px;
}
</style>