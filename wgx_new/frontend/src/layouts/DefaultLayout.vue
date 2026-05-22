<template>
  <div class="container-fluid">
    <div class="row g-0">
      <!-- ========== 侧边栏 ========== -->
      <div class="col-md-2 sidebar">
        <div class="py-4">
          <div class="sidebar-brand">
            <h4>
              <span class="sidebar-brand-icon">
                <i class="bi bi-building"></i>
              </span>
              城市更新平台
            </h4>
          </div>
          <ul class="nav flex-column">
            <li class="nav-item">
              <router-link class="nav-link" to="/">
                <i class="bi bi-speedometer2"></i>
                <span>仪表盘</span>
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/community/list">
                <i class="bi bi-building"></i>
                <span>小区档案</span>
                <span v-if="stats.total_communities > 0" class="badge-notification">{{ stats.total_communities }}</span>
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/project/list">
                <i class="bi bi-kanban"></i>
                <span>项目管理</span>
                <span v-if="stats.total_projects > 0" class="badge-notification">{{ stats.total_projects }}</span>
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/facility/list">
                <i class="bi bi-tools"></i>
                <span>设施管理</span>
              </router-link>
            </li>
            <li class="nav-item">
              <a class="nav-link" href="/cim/map">
                <i class="bi bi-map"></i>
                <span>CIM地图</span>
              </a>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin">
                <i class="bi bi-gear"></i>
                <span>后台管理</span>
              </router-link>
            </li>
          </ul>
        </div>
      </div>

      <!-- ========== 内容区 ========== -->
      <div class="col-md-10 content-area">
        <div class="main-content">
          <slot />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, onMounted } from 'vue'
import { managementApi } from '@/api'

const stats = reactive({
  total_communities: 0,
  total_projects: 0,
})

onMounted(async () => {
  try {
    const r = await managementApi.dashboard()
    const d = r.data.data || r.data
    if (d.stats) {
      stats.total_communities = d.stats.total_communities || 0
      stats.total_projects = d.stats.total_projects || 0
    } else {
      stats.total_communities = d.total_communities || 0
      stats.total_projects = d.total_projects || 0
    }
  } catch {}
})
</script>

<style>
:root {
  --primary-color: #1a1a2e;
  --secondary-color: #667eea;
  --accent-color: #e74c3c;
}
body {
  background-color: #f8f9fa;
  font-family: 'Microsoft YaHei', sans-serif;
  margin: 0;
  padding: 0;
}
.sidebar {
  min-height: 100vh;
  background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
  box-shadow: 2px 0 8px rgba(0,0,0,0.1);
  padding: 0;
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
  width: 20px;
  text-align: center;
}
.badge-notification {
  background: #00d26a;
  color: #fff;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-left: auto;
}
.content-area {
  padding: 0;
  overflow: hidden;
}
.main-content {
  padding: 30px;
}
</style>