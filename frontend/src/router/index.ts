/**
 * Vue Router 路由配置
 * 对应原 Django 模板路由体系，映射到 SPA 组件路由
 */
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    // 根路径自动跳转登录页
    { path: '/', redirect: '/login' },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
    },
    {
      path: '/home',
      name: 'Home',
      component: () => import('@/views/HomeView.vue'),
    },
    {
      path: '/admin',
      component: () => import('@/layouts/AdminLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        { path: '', name: 'Dashboard', component: () => import('@/views/admin/DashboardView.vue') },
        // 数据采集
        { path: 'communities', name: 'Communities', component: () => import('@/views/admin/CommunityView.vue') },
        { path: 'houses', name: 'Houses', component: () => import('@/views/admin/HousesView.vue') },
        { path: 'owners', name: 'Owners', component: () => import('@/views/admin/OwnersView.vue') },
        // 方案设计
        { path: 'plans', name: 'Plans', component: () => import('@/views/admin/PlansView.vue') },
        { path: 'drawings', name: 'Drawings', component: () => import('@/views/admin/DrawingsView.vue') },
        // 资金管理
        { path: 'funds', name: 'Funds', component: () => import('@/views/admin/FundsView.vue') },
        { path: 'contracts', name: 'Contracts', component: () => import('@/views/admin/ContractsView.vue') },
        // 施工管控
        { path: 'projects', name: 'Projects', component: () => import('@/views/admin/ProjectView.vue') },
        { path: 'safety', name: 'Safety', component: () => import('@/views/admin/SafetyView.vue') },
        { path: 'progress', name: 'Progress', component: () => import('@/views/admin/ProgressView.vue') },
        // 审批协同
        { path: 'approvals', name: 'Approvals', component: () => import('@/views/admin/ApprovalsView.vue') },
        { path: 'tasks', name: 'Tasks', component: () => import('@/views/admin/TasksView.vue') },
        // 居民互动
        { path: 'feedback', name: 'Feedback', component: () => import('@/views/admin/FeedbackView.vue') },
        { path: 'surveys', name: 'Surveys', component: () => import('@/views/admin/SurveysView.vue') },
        { path: 'announcements', name: 'Announcements', component: () => import('@/views/admin/AnnouncementsView.vue') },
        // 运维管理
        { path: 'management', name: 'Management', component: () => import('@/views/admin/ManagementView.vue') },
        { path: 'maintenance', name: 'Maintenance', component: () => import('@/views/admin/MaintenanceView.vue') },
        { path: 'hazards', name: 'Hazards', component: () => import('@/views/admin/HazardsView.vue') },
      ],
    },
    // 全屏大屏页面
    {
      path: '/screen',
      name: 'Screen',
      component: () => import('../views/ScreenView.vue'),
      meta: { requiresAuth: false }
    },
    // 404 兜底
    { path: '/:pathMatch(.*)*', redirect: '/login' },
  ],
})

/** 检查 JWT Token 是否已过期（客户端解码，不验证签名） */
function isTokenExpired(token: string): boolean {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    const exp = payload.exp * 1000  // exp 是秒级时间戳，转为毫秒
    return Date.now() >= exp
  } catch {
    return true  // 解析失败视为已过期
  }
}

// 全局导航守卫 — 未登录拦截 /admin 路由，过期 Token 自动清理
router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  const isValidToken = token && !isTokenExpired(token)

  if (to.meta.requiresAuth && !isValidToken) {
    // 清除过期 Token
    if (token && isTokenExpired(token)) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.name === 'Login' && isValidToken) {
    next(to.query.redirect ? { path: to.query.redirect as string } : { name: 'Dashboard' })
  } else {
    next()
  }
})

export default router
