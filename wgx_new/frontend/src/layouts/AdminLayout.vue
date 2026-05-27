 <template>
  <div class="admin-layout" :class="{ 'sidebar-collapsed': sidebarCollapsed }">
    <!-- 侧边栏折叠切换按钮（独立于侧边栏，避免 overflow 裁剪） -->
    <button class="sidebar-toggle" @click="sidebarCollapsed = !sidebarCollapsed" :title="sidebarCollapsed ? '展开侧边栏' : '收起侧边栏'">
      <i :class="sidebarCollapsed ? 'bi bi-list' : 'bi bi-chevron-left'"></i>
    </button>

    <!-- 左侧固定侧边栏 — 还原 Django backend/base.html 深色侧边栏 -->
    <aside class="admin-sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <img src="/logo.png" alt="Logo" class="sidebar-logo" />
        <h4>城市更新平台</h4>
      </div>

      <!-- 导航模块（分组折叠 — 还原原版所有模块） -->
      <nav class="sidebar-nav">
        <!-- 仪表盘 -->
        <router-link to="/admin" class="nav-item" active-class="active" exact-active-class="active">
          <i class="bi bi-speedometer2"></i>
          <span>仪表盘</span>
        </router-link>

        <!-- 数据采集 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('dataCollection')">
            <i class="bi bi-clipboard-data"></i>
            <span>数据采集模块</span>
            <i class="bi ms-auto" :class="openGroups.dataCollection ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.dataCollection">
            <router-link to="/admin/communities" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-building"></i>
              <span>小区档案</span>
            </router-link>
            <router-link to="/admin/houses" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-houses"></i>
              <span>房屋信息管理</span>
            </router-link>
            <router-link to="/admin/owners" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-people"></i>
              <span>业主信息管理</span>
            </router-link>
          </div>
        </div>

        <!-- 方案设计 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('planDesign')">
            <i class="bi bi-pencil-square"></i>
            <span>方案设计模块</span>
            <i class="bi ms-auto" :class="openGroups.planDesign ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.planDesign">
            <router-link to="/admin/plans" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-diagram-3"></i>
              <span>初步设计方案</span>
            </router-link>
            <router-link to="/admin/drawings" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-image"></i>
              <span>设计图纸管理</span>
            </router-link>
          </div>
        </div>

        <!-- 资金管理 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('fundManagement')">
            <i class="bi bi-cash-stack"></i>
            <span>资金管理模块</span>
            <i class="bi ms-auto" :class="openGroups.fundManagement ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.fundManagement">
            <router-link to="/admin/funds" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-wallet2"></i>
              <span>资金概览</span>
            </router-link>
            <router-link to="/admin/contracts" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-file-earmark-text"></i>
              <span>工程合同</span>
            </router-link>
          </div>
        </div>

        <!-- 施工管控 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('constructionCtrl')">
            <i class="bi bi-cone-striped"></i>
            <span>施工管控模块</span>
            <i class="bi ms-auto" :class="openGroups.constructionCtrl ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.constructionCtrl">
            <router-link to="/admin/projects" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-kanban"></i>
              <span>项目管理</span>
            </router-link>
            <router-link to="/admin/safety" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-shield-check"></i>
              <span>安全检查</span>
            </router-link>
            <router-link to="/admin/progress" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-graph-up"></i>
              <span>进度管控</span>
            </router-link>
          </div>
        </div>

        <!-- 审批协同 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('approvalCollab')">
            <i class="bi bi-check2-circle"></i>
            <span>审批协同模块</span>
            <i class="bi ms-auto" :class="openGroups.approvalCollab ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.approvalCollab">
            <router-link to="/admin/approvals" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-clipboard-check"></i>
              <span>审批流程</span>
            </router-link>
            <router-link to="/admin/tasks" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-list-check"></i>
              <span>任务分配</span>
            </router-link>
          </div>
        </div>

        <!-- 居民互动 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('residentInteraction')">
            <i class="bi bi-chat-dots"></i>
            <span>居民互动模块</span>
            <i class="bi ms-auto" :class="openGroups.residentInteraction ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.residentInteraction">
            <router-link to="/admin/feedback" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-chat-square-text"></i>
              <span>反馈互动</span>
            </router-link>
            <router-link to="/admin/surveys" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-journal-check"></i>
              <span>问卷调查</span>
            </router-link>
            <router-link to="/admin/announcements" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-megaphone"></i>
              <span>社区公告</span>
            </router-link>
          </div>
        </div>

        <!-- 运维管理 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('opsManagement')">
            <i class="bi bi-tools"></i>
            <span>运维管理模块</span>
            <i class="bi ms-auto" :class="openGroups.opsManagement ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.opsManagement">
            <router-link to="/admin/management" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-gear"></i>
              <span>设施管理</span>
            </router-link>
            <router-link to="/admin/maintenance" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-wrench-adjustable"></i>
              <span>维护工单</span>
            </router-link>
            <router-link to="/admin/hazards" class="nav-sub-item" active-class="active" exact-active-class="active">
              <i class="bi bi-exclamation-triangle"></i>
              <span>隐患管理</span>
            </router-link>
          </div>
        </div>

        <!-- CIM系统 -->
        <div class="nav-group">
          <div class="nav-group-title" @click="toggleGroup('cimSystem')">
            <i class="bi bi-cpu"></i>
            <span>CIM系统</span>
            <i class="bi ms-auto" :class="openGroups.cimSystem ? 'bi-chevron-down' : 'bi-chevron-right'"></i>
          </div>
          <div class="nav-group-items" v-show="openGroups.cimSystem">
            <a href="http://localhost:3010" target="_blank" class="nav-sub-item">
              <i class="bi bi-box-arrow-up-right"></i>
              <span>打开CIM</span>
              <span class="badge-notification">外部</span>
            </a>
          </div>
        </div>

        <!-- 数字大屏 -->
        <a href="#" class="nav-item" @click.prevent="openScreen">
          <i class="bi bi-display"></i>
          <span>数字大屏</span>
        </a>
      </nav>

      <!-- 侧边栏底部用户区 -->
      <div class="sidebar-footer">
        <div class="sidebar-user">
          <div class="sidebar-avatar">{{ (auth.username || 'A').charAt(0) }}</div>
          <div class="sidebar-user-info">
            <span class="sidebar-username">{{ user?.username || '管理员' }}</span>
            <span class="sidebar-role">{{ roleLabel }}</span>
          </div>
        </div>
        <button class="sidebar-logout" @click="handleLogout" title="退出登录">
          <i class="bi bi-box-arrow-right"></i>
        </button>
      </div>
    </aside>

    <!-- 右侧主内容区 -->
    <div class="admin-main">
      <!-- 固定顶栏 — 还原 Django backend/base.html 顶栏 -->
      <header class="admin-topbar">
        <div class="topbar-left">
          <h2 class="topbar-title">{{ pageTitle }}</h2>
        </div>
        <div class="topbar-right">
          <div class="topbar-search">
            <input type="text" class="topbar-search-input" placeholder="搜索..." v-model="searchQuery" />
            <i class="bi bi-search"></i>
          </div>
          <div class="topbar-user">
            <div class="topbar-avatar" :title="auth.username">{{ (auth.username || 'A').charAt(0) }}</div>
            <div class="topbar-user-detail">
              <span class="topbar-username">{{ user?.username || '管理员' }}</span>
              <span class="topbar-role-tag">{{ roleLabel }}</span>
            </div>
          </div>
          <button class="topbar-logout-btn" @click="handleLogout" title="退出系统">
            <i class="bi bi-box-arrow-right"></i>
            <span>退出</span>
          </button>
        </div>
      </header>

      <!-- 内容区 -->
      <main class="admin-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const user = auth.user

const searchQuery = ref('')

// 侧边栏收起状态（默认展开）
const sidebarCollapsed = ref(false)

// 分组折叠状态（默认全部折叠）
const openGroups = reactive<Record<string, boolean>>({
  dataCollection: false,
  planDesign: false,
  fundManagement: false,
  constructionCtrl: false,
  approvalCollab: false,
  residentInteraction: false,
  opsManagement: false,
  cimSystem: false,
})

function toggleGroup(key: string) {
  openGroups[key] = !openGroups[key]
}

// 角色标签
const roleLabel = computed(() => {
  const user = auth.user
  if (!user) return '系统用户'
  if (user.is_superuser) return '超级管理员'
  if (user.role === 'admin') return '管理员'
  if (user.role === 'operator') return '操作员'
  if (user.role === 'viewer') return '查看者'
  if (user.community_id) return '小区用户'
  return '系统用户'
})

// 根据当前路由动态标题
const pageTitle = computed(() => {
  const titles: Record<string, string> = {
    '/admin': '仪表盘',
    '/admin/communities': '小区档案',
    '/admin/houses': '房屋信息管理',
    '/admin/owners': '业主信息管理',
    '/admin/plans': '初步设计方案',
    '/admin/drawings': '设计图纸管理',
    '/admin/funds': '资金概览',
    '/admin/contracts': '工程合同',
    '/admin/projects': '项目管理',
    '/admin/safety': '安全检查',
    '/admin/progress': '进度管控',
    '/admin/approvals': '审批流程',
    '/admin/tasks': '任务分配',
    '/admin/feedback': '反馈互动',
    '/admin/surveys': '问卷调查',
    '/admin/announcements': '社区公告',
    '/admin/management': '设施管理',
    '/admin/maintenance': '维护工单',
    '/admin/hazards': '隐患管理',
  }
  return titles[route.path] || '后台管理'
})

function openScreen() {
  window.open('/screen', '_blank')
}

function handleLogout() {
  auth.logout()
  router.push('/')
}
</script>

<style scoped>
/* ===== 整体布局 ===== */
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f0f2f5;
}

/* ===== 侧边栏 ===== */
.admin-sidebar {
  width: 280px;
  min-width: 280px;
  background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 1000;
  overflow-y: auto;
  overflow-x: hidden;
  box-shadow: 4px 0 20px rgba(0, 0, 0, 0.3);
}

.admin-sidebar::-webkit-scrollbar {
  width: 4px;
}
.admin-sidebar::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 4px;
}

/* 侧边栏折叠切换按钮 */
.sidebar-toggle {
  position: fixed;
  top: 14px;
  left: 280px;
  transform: translateX(-100%);
  width: 36px;
  height: 36px;
  border-radius: 0 8px 8px 0;
  background: #1a1a2e;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.75);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  transition: all 0.25s;
  z-index: 1010;
}

.sidebar-toggle:hover {
  background: #16213e;
  color: #fff;
}

/* 侧边栏收起时按钮跟随到窄栏右侧 */
.sidebar-collapsed .sidebar-toggle {
  left: 72px;
}

/* 收起态 */
.admin-sidebar.collapsed {
  width: 72px;
  min-width: 72px;
}

.admin-sidebar.collapsed .sidebar-header {
  padding: 28px 12px 20px;
  justify-content: center;
}

.admin-sidebar.collapsed .sidebar-header h4 {
  display: none;
}

.admin-sidebar.collapsed .nav-item {
  justify-content: center;
  padding: 13px 12px;
}

.admin-sidebar.collapsed .nav-item span {
  display: none;
}

.admin-sidebar.collapsed .nav-group-title {
  justify-content: center;
  padding: 13px 12px;
  margin: 2px 8px;
  text-transform: none;
  letter-spacing: 0;
}

.admin-sidebar.collapsed .nav-group-title span,
.admin-sidebar.collapsed .nav-group-title i.ms-auto {
  display: none;
}

.admin-sidebar.collapsed .nav-group-items {
  display: none !important;
}

.admin-sidebar.collapsed .sidebar-footer {
  justify-content: center;
  padding: 16px 12px;
}

.admin-sidebar.collapsed .sidebar-user-info,
.admin-sidebar.collapsed .sidebar-logout {
  display: none;
}

/* 侧边栏头部 */
.sidebar-header {
  padding: 28px 24px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  gap: 14px;
}

.sidebar-logo {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  flex-shrink: 0;
  object-fit: contain;
}

.sidebar-header h4 {
  color: #fff;
  font-size: 18px;
  font-weight: 700;
  margin: 0;
  white-space: nowrap;
}

/* 导航区域 */
.sidebar-nav {
  flex: 1;
  padding: 12px 0;
  display: flex;
  flex-direction: column;
  gap: 0;
}

/* 一级导航项 */
.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 24px;
  margin: 2px 12px;
  border-radius: 10px;
  color: rgba(255, 255, 255, 0.75);
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.25s ease;
  cursor: pointer;
}

.nav-item i {
  font-size: 18px;
  width: 20px;
  text-align: center;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.nav-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  box-shadow: 0 4px 14px rgba(102, 126, 234, 0.4);
}

/* 导航分组 */
.nav-group {
  margin-top: 4px;
}

.nav-group-title {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 24px;
  margin: 2px 12px;
  border-radius: 10px;
  color: rgba(255, 255, 255, 0.6);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.25s ease;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.nav-group-title:hover {
  background: rgba(255, 255, 255, 0.06);
  color: rgba(255, 255, 255, 0.85);
}

.nav-group-title i:first-child {
  font-size: 16px;
}

.nav-group-items {
  padding-left: 12px;
}

.nav-sub-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 24px 11px 44px;
  margin: 1px 16px 1px 8px;
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.6);
  text-decoration: none;
  font-size: 13px;
  font-weight: 400;
  transition: all 0.2s ease;
  cursor: pointer;
  position: relative;
}

.nav-sub-item::before {
  content: '';
  position: absolute;
  left: 28px;
  top: 50%;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-50%);
}

.nav-sub-item:hover {
  background: rgba(255, 255, 255, 0.06);
  color: #fff;
}

.nav-sub-item.active {
  background: rgba(102, 126, 234, 0.2);
  color: #fff;
  border-left: 3px solid #667eea;
  border-radius: 0 8px 8px 0;
}

.nav-sub-item.active::before {
  background: #667eea;
}

/* 通知徽章 */
.badge-notification {
  background: #00d26a;
  color: #fff;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
  font-weight: 600;
  margin-left: auto;
}

/* 侧边栏底部 */
.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 12px;
}

.sidebar-avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 15px;
}

.sidebar-user-info {
  display: flex;
  flex-direction: column;
}

.sidebar-username {
  color: #fff;
  font-size: 13px;
  font-weight: 600;
}

.sidebar-role {
  color: rgba(255, 255, 255, 0.5);
  font-size: 11px;
}

.sidebar-logout {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.08);
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  transition: all 0.25s;
}

.sidebar-logout:hover {
  background: rgba(231, 76, 60, 0.3);
  color: #e74c3c;
}

/* ===== 主内容区 ===== */
.admin-main {
  flex: 1;
  margin-left: 280px;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.sidebar-collapsed .admin-main {
  margin-left: 72px;
}

/* ===== 固定顶栏 ===== */
.admin-topbar {
  background: #fff;
  height: 65px;
  padding: 0 30px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #e9ecef;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  position: sticky;
  top: 0;
  z-index: 999;
}

.topbar-left {
  display: flex;
  align-items: center;
}

.topbar-title {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.topbar-search {
  position: relative;
  display: flex;
  align-items: center;
}

.topbar-search-input {
  padding: 8px 16px 8px 38px;
  border: 1px solid #e9ecef;
  border-radius: 20px;
  width: 240px;
  background: #f8f9fa;
  font-size: 13px;
  transition: all 0.3s;
  outline: none;
}

.topbar-search-input:focus {
  border-color: #667eea;
  background: #fff;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.08);
  width: 280px;
}

.topbar-search i {
  position: absolute;
  left: 14px;
  color: #adb5bd;
  font-size: 14px;
  pointer-events: none;
}

.topbar-user {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.topbar-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 14px;
}

.topbar-user-detail {
  display: flex;
  flex-direction: column;
}

.topbar-username {
  color: #1a1a2e;
  font-size: 14px;
  font-weight: 600;
  line-height: 1.2;
}

.topbar-role-tag {
  font-size: 11px;
  color: #667eea;
  font-weight: 500;
}

.topbar-logout-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  background: #fff;
  color: #6c757d;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.25s;
}

.topbar-logout-btn:hover {
  border-color: #e74c3c;
  color: #e74c3c;
  background: rgba(231, 76, 60, 0.04);
}

.topbar-logout-btn i {
  font-size: 16px;
}

/* ===== 内容区 ===== */
.admin-content {
  flex: 1;
  padding: 28px 30px;
}
</style>
