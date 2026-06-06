/**
 * API 请求模块
 * 基于 axios，封装 FastAPI 后端接口调用
 * 100% 对应原 Django 后端各 view 函数提供的接口能力
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const http = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// 请求拦截 — 自动附 JWT
http.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截 — 统一异常提示
http.interceptors.response.use(
  res => res,
  err => {
    const msg = err.response?.data?.detail || err.message || '请求失败'
    ElMessage.error(msg)
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      router.push({ name: 'Login' })
    }
    return Promise.reject(err)
  },
)

// ---- 认证 ----
export const authApi = {
  login: (data: { username: string; password: string }) => http.post('/auth/login', data),
  profile: () => http.get('/auth/me'),
  changePassword: (data: any) => http.post('/auth/change-password', data),
}

// ---- 小区管理 ----
export const communityApi = {
  list: (params?: any) => http.get('/community/list', { params }),
  all: (params?: any) => http.get('/community/all', { params }),
  detail: (id: number) => http.get(`/community/detail/${id}`),
  create: (data: any) => http.post('/community/create', data),
  update: (id: number, data: any) => http.put(`/community/update/${id}`, data),
  delete: (id: number) => http.delete(`/community/delete/${id}`),
  // AI 功能
  aiPlan: (id: number) => http.post(`/community/${id}/ai-renovation-plan`),
  aiReport: (id: number, data?: any) => http.post(`/community/${id}/ai-report`, data),
}

// ---- 项目管理 ----
export const projectApi = {
  list: (params?: any) => http.get('/management/project/list', { params }),
  all: (params?: any) => http.get('/management/project/all', { params }),
  detail: (id: number) => http.get(`/management/project/detail/${id}`),
  create: (data: any) => http.post('/management/project/create', data),
  update: (id: number, data: any) => http.put(`/management/project/update/${id}`, data),
  delete: (id: number) => http.delete(`/management/project/delete/${id}`),
}

// ---- 设施管理 ----
export const facilityApi = {
  list: (params?: any) => http.get('/community/facility/list', { params }),
  create: (data: any) => http.post('/community/facility/create', data),
  update: (id: number, data: any) => http.put(`/community/facility/update/${id}`, data),
  delete: (id: number) => http.delete(`/community/facility/delete/${id}`),
}

// ---- 管理功能 ----
export const managementApi = {
  // 进度
  progressList: (params?: any) => http.get('/management/progress/list', { params }),
  progressCreate: (data: any) => http.post('/management/progress/create', data),
  progressDelete: (id: number) => http.delete(`/management/progress/delete/${id}`),
  // 资金
  fundList: (params?: any) => http.get('/management/fund/list', { params }),
  fundCreate: (data: any) => http.post('/management/fund/create', data),
  fundUpdate: (id: number, data: any) => http.put(`/management/fund/update/${id}`, data),
  fundApprove: (id: number, data: any) => http.post(`/management/fund/approve/${id}`, data),
  fundDelete: (id: number) => http.delete(`/management/fund/delete/${id}`),
  // 合规检查
  checkList: (params?: any) => http.get('/management/check/list', { params }),
  checkCreate: (data: any) => http.post('/management/check/create', data),
  checkUpdate: (id: number, data: any) => http.put(`/management/check/update/${id}`, data),
  checkDelete: (id: number) => http.delete(`/management/check/delete/${id}`),
  // 数据上报
  reportList: (params?: any) => http.get('/management/report/list', { params }),
  reportCreate: (data: any) => http.post('/management/report/create', data),
  reportUpdate: (id: number, data: any) => http.put(`/management/report/update/${id}`, data),
  reportApprove: (id: number, data: any) => http.post(`/management/report/submit/${id}`, data),
  reportDelete: (id: number) => http.delete(`/management/report/delete/${id}`),
  // 审批
  approvalList: (params?: any) => http.get('/management/approval/list', { params }),
  approvalCreate: (data: any) => http.post('/management/approval/create', data),
  approvalProcess: (id: number, data: any) => http.post(`/management/approval/process/${id}`, data),
  // 隐患
  dangerList: (params?: any) => http.get('/management/danger/list', { params }),
  dangerCreate: (data: any) => http.post('/management/danger/create', data),
  dangerUpdate: (id: number, data: any) => http.put(`/management/danger/update/${id}`, data),
  dangerResolve: (id: number, data: any) => http.post(`/management/danger/resolve/${id}`, data),
  dangerDelete: (id: number) => http.delete(`/management/danger/delete/${id}`),
  // 合同
  contractList: (params?: any) => http.get('/management/contract/list', { params }),
  contractAll: () => http.get('/management/contract/all'),
  contractDetail: (id: number) => http.get(`/management/contract/detail/${id}`),
  contractCreate: (data: any) => http.post('/management/contract/create', data),
  contractUpdate: (id: number, data: any) => http.put(`/management/contract/update/${id}`, data),
  contractDelete: (id: number) => http.delete(`/management/contract/delete/${id}`),
  // 仪表盘
  dashboard: () => http.get('/management/dashboard'),
  // AI 分析
  aiAnalyze: () => http.post('/management/ai-analyze'),
}

// ---- 反馈互动 ----
export const feedbackApi = {
  list: (params?: any) => http.get('/feedback/list', { params }),
  detail: (id: number) => http.get(`/feedback/detail/${id}`),
  create: (data: any) => http.post('/feedback/create', data),
  update: (id: number, data: any) => http.put(`/feedback/update/${id}`, data),
  reply: (id: number, data: any) => http.post(`/feedback/reply/${id}`, data),
  delete: (id: number) => http.delete(`/feedback/delete/${id}`),
  voteList: (params?: any) => http.get('/feedback/vote/list', { params }),
  voteCreate: (data: any) => http.post('/feedback/vote/create', data),
  voteStats: (projectId: number) => http.get(`/feedback/vote/stats/${projectId}`),
}

// ---- 方案设计 ----
export const planApi = {
  list: (params?: any) => http.get('/design/plan/list', { params }),
  detail: (id: number) => http.get(`/design/plan/detail/${id}`),
  create: (data: any) => http.post('/design/plan/create', data),
  update: (id: number, data: any) => http.put(`/design/plan/update/${id}`, data),
  delete: (id: number) => http.delete(`/design/plan/delete/${id}`),
  uploadImage: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return http.post('/design/plan/upload-image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export const drawingApi = {
  list: (params?: any) => http.get('/design/drawing/list', { params }),
  detail: (id: number) => http.get(`/design/drawing/detail/${id}`),
  create: (data: any) => http.post('/design/drawing/create', data),
  update: (id: number, data: any) => http.put(`/design/drawing/update/${id}`, data),
  delete: (id: number) => http.delete(`/design/drawing/delete/${id}`),
}

export default http
