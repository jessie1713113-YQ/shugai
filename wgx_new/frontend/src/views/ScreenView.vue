<template>
  <div class="screen-container">
    <!-- 顶部栏 -->
    <header class="top-bar">
      <span class="title">老旧小区改造数字管理平台</span>
      <span class="clock">{{ currentTime }}</span>
    </header>

    <!-- 主区域：三栏布局 -->
    <main class="main-area">
      <!-- 左侧面板 -->
      <aside class="left-panel">
        <span class="placeholder-text">数据面板</span>
      </aside>

      <!-- 中间区域 -->
      <section class="center-area">
        <span class="placeholder-text">CIM地图区域</span>
      </section>

      <!-- 右侧面板 -->
      <aside class="right-panel">
        <span class="placeholder-text">预警面板</span>
      </aside>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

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
  align-items: center;
  justify-content: center;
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

/* ===== 右侧面板 ===== */
.right-panel {
  width: 280px;
  flex-shrink: 0;
  background: rgba(0, 20, 50, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ===== 占位文字 ===== */
.placeholder-text {
  color: rgba(0, 212, 255, 0.4);
  font-size: 18px;
  letter-spacing: 2px;
}
</style>