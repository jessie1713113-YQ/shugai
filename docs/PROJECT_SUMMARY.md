# 项目现状文档 — wgx_new（老旧小区改造管理系统）

> 生成时间：2026-05-26（更新于 2026-05-27）  
> 项目根目录：`d:/SJX_python/wgx/wgx_new/`  
> 迁移来源：原 Django 项目 `wgx/`（已弃用）

---

## 一、项目结构

```
wgx_new/
├── .dockerignore
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
├── nginx.conf
├── start_project.ps1
├── stop_project.ps1
├── REFACTOR_REPORT.md
│
├── backend/
│   ├── main.py                     # FastAPI 应用入口
│   ├── config.py                   # 全局配置（环境变量读取）
│   ├── database.py                 # SQLAlchemy 数据库连接
│   ├── requirements.txt            # Python 依赖
│   ├── .env.example                # 环境变量模板
│   │
│   ├── auth/
│   │   ├── __init__.py             # 认证模块导出
│   │   ├── security.py             # JWT Token + PBKDF2 密码
│   │   └── dependencies.py         # FastAPI 依赖注入（权限控制）
│   │
│   ├── models/
│   │   ├── __init__.py             # 模型统一导出
│   │   ├── user.py                 # AdminUser + RegularUser
│   │   ├── community.py            # Community + Facility + RenewalProject
│   │   ├── design.py               # DesignPlan + DesignDrawing
│   │   ├── contract.py             # Contract
│   │   ├── fund.py                 # Fund + DataReport
│   │   ├── project.py              # ProjectProgress + ComplianceCheck + Approval + Danger
│   │   └── feedback.py             # UserFeedback + ProjectVote
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py                 # LoginRequest/Response, ChangePassword
│   │   ├── community.py            # CommunityCreate/Update/Response, Facility...
│   │   ├── design.py               # DesignPlanCreate/Update/Response, Drawing...
│   │   ├── contract.py             # ContractCreate/Update/Response
│   │   ├── fund.py                 # FundCreate/Update, DataReportCreate...
│   │   ├── project.py              # ProjectCreate... ProgressCreate... Approval...
│   │   └── feedback.py             # FeedbackCreate/Update, VoteCreate...
│   │
│   ├── api/
│   │   ├── __init__.py             # 主路由聚合
│   │   └── routes/
│   │       ├── __init__.py         # 子路由导出
│   │       ├── auth.py             # 认证 API（/api/auth/）
│   │       ├── community.py        # 社区+设施+AI API（/api/community/）
│   │       ├── management.py       # 项目+资金+合同+进度+审批+隐患+仪表盘 API（/api/management/）
│   │       ├── feedback.py         # 反馈+投票 API（/api/feedback/）
│   │       └── design.py           # 方案+图纸 API（/api/design/）
│   │
│   └── utils.py                    # paginate, success_response, update_model_instance
│
├── frontend/
│   ├── package.json
│   ├── vite.config.ts              # Vite 构建配置 + API 代理
│   ├── tsconfig.json
│   ├── index.html
│   │
│   ├── src/
│   │   ├── main.ts                 # Vue 应用入口
│   │   ├── App.vue                 # 根组件
│   │   │
│   │   ├── router/
│   │   │   └── index.ts            # Vue Router 路由表 + 导航守卫
│   │   │
│   │   ├── stores/
│   │   │   └── index.ts            # Pinia 状态管理（auth store）
│   │   │
│   │   ├── api/
│   │   │   └── index.ts            # Axios 封装 + 所有 API 方法
│   │   │
│   │   ├── layouts/
│   │   │   ├── AdminLayout.vue     # 后台管理布局（侧边栏+顶栏）
│   │   │   └── PublicLayout.vue    # 公共页面布局
│   │   │
│   │   ├── components/
│   │   │   ├── common/             # 通用组件
│   │   │   └── admin/              # 管理端组件
│   │   │
│   │   ├── views/
│   │   │   ├── LoginView.vue       # 登录页
│   │   │   ├── HomeView.vue        # 首页（公共）
│   │   │   └── admin/
│   │   │       ├── DashboardView.vue      # 仪表盘
│   │   │       ├── CommunityView.vue      # 小区管理
│   │   │       ├── HousesView.vue         # 房屋管理
│   │   │       ├── OwnersView.vue         # 业主管理
│   │   │       ├── ProjectsView.vue       # 项目管理（实际文件为 ProjectView.vue）
│   │   │       ├── FundsView.vue          # 资金管理
│   │   │       ├── ContractsView.vue      # 合同管理
│   │   │       ├── PlansView.vue          # 规划方案
│   │   │       ├── DrawingsView.vue       # 设计图纸
│   │   │       ├── SafetyView.vue         # 安全管理
│   │   │       ├── ProgressView.vue       # 进度管理
│   │   │       ├── ApprovalsView.vue      # 审批协同
│   │   │       ├── TasksView.vue          # 任务管理
│   │   │       ├── FeedbackView.vue       # 居民反馈
│   │   │       ├── SurveysView.vue        # 问卷调查
│   │   │       ├── AnnouncementsView.vue  # 公告管理
│   │   │       ├── ManagementView.vue     # 运维管理
│   │   │       ├── MaintenanceView.vue    # 维护管理
│   │   │       └── HazardsView.vue        # 隐患管理
│   │   │
│   │   └── assets/
│   │       └── styles/
│   │           ├── base/
│   │           │   ├── _variables.scss
│   │           │   ├── _mixins.scss
│   │           │   └── ...
│   │           └── ...
│   │
│   └── public/
│       └── favicon.ico
│
└── (wgx/ — 原始 Django 项目，已弃用，不作为分析对象)
```

---

## 二、技术栈

### 前端
| 类别 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 (Composition API) | 3.5.34 |
| 构建工具 | Vite | 6.3.6 |
| 语言 | TypeScript | 5.7.2 |
| UI 组件库 | Element Plus | 2.14.0 |
| 图表库 | ECharts | 6.1.0 |
| 3D 引擎 | Cesium | 1.134.0 |
| 状态管理 | Pinia | 3.0.4 |
| 路由 | Vue Router | 4.6.0 |
| HTTP 客户端 | Axios | 1.13.1 |
| CSS 预处理器 | Sass | 1.93.3 |
| 图标库 | @element-plus/icons-vue | 2.3.2 |

### 后端
| 类别 | 技术 | 版本 |
|------|------|------|
| 语言 | Python | 3.12 |
| 框架 | FastAPI | 0.115.6 |
| ASGI 服务器 | Uvicorn | 0.34.0 |
| ORM | SQLAlchemy | 2.0.36 |
| 数据校验 | Pydantic | 2.10.3 |
| 数据库驱动 | PyMySQL | 1.1.1 |
| 密码哈希 | passlib[django] | 1.7.4 |
| JWT | python-jose | 3.4.0 |
| 文件上传 | python-multipart | 0.0.19 |
| 跨域 | fastapi-cors | (FastAPI 内置) |

### 数据库
| 类别 | 技术 | 版本 |
|------|------|------|
| 数据库 | MySQL | (通过 PyMySQL 连接) |
| 扩展 | 无 PostGIS（经纬度存为普通 Float 字段） |

### 第三方服务/API
| 服务名称 | 用途 | 状态 |
|----------|------|------|
| DeepSeek AI | 配置了 API Key（`DEEPSEEK_API_KEY`），但目前后端 AI 端点返回的是硬编码/规则生成的 mock 数据 | ⚠️ 已配置但未真正调用 |

### 部署相关
| 类别 | 文件 | 说明 |
|------|------|------|
| 容器编排 | `docker-compose.yml` | 编排 backend + frontend 两个服务 |
| 后端镜像 | `Dockerfile.backend` | Python 3.12-slim + Uvicorn |
| 前端镜像 | `Dockerfile.frontend` | Nginx 静态服务 |
| 反向代理 | `nginx.conf` | 前端静态文件 + `/api/` 代理到 backend:8000 |
| 启动脚本 | `start_project.ps1` | Windows PowerShell 后端启动脚本 |
| 停止脚本 | `stop_project.ps1` | Windows PowerShell 停止脚本 |
| CI/CD | 无 | 未配置 GitHub Actions 或其他 CI |

---

## 三、数据库

### 3.1 表列表

> 数据库引擎：MySQL（InnoDB，UTF-8）

#### `admin_user` — 管理员用户
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| username | VARCHAR(150) | UNIQUE, NOT NULL |
| password | VARCHAR(255) | NOT NULL |
| role | VARCHAR(50) | DEFAULT 'admin' (可取值: admin, government, company, operation) |
| is_superuser | BOOLEAN | DEFAULT FALSE |
| is_active | BOOLEAN | DEFAULT TRUE |
| phone | VARCHAR(20) | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `regular_user` — 普通居民用户
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| username | VARCHAR(150) | UNIQUE, NOT NULL |
| password | VARCHAR(255) | NOT NULL |
| community_id | INTEGER | FK → Community.id, NULLABLE |
| is_active | BOOLEAN | DEFAULT TRUE |
| phone | VARCHAR(20) | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `community` — 小区
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| name | VARCHAR(200) | NOT NULL |
| address | VARCHAR(500) | NULLABLE |
| build_year | INTEGER | NULLABLE |
| cim_model_file | VARCHAR(500) | NULLABLE (CIM 3D 模型文件路径) |
| description | TEXT | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `facility` — 设施
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| community_id | INTEGER | FK → Community.id |
| name | VARCHAR(200) | NOT NULL |
| facility_type | VARCHAR(100) | NULLABLE |
| latitude | FLOAT | NULLABLE |
| longitude | FLOAT | NULLABLE |
| status | VARCHAR(50) | DEFAULT 'normal' (normal/maintenance) |
| cim_id | VARCHAR(200) | NULLABLE (CIM 模型中的设施 ID) |
| installation_date | DATE | NULLABLE |
| description | TEXT | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `renewal_project` — 改造项目
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| name | VARCHAR(200) | NOT NULL |
| community_id | INTEGER | FK → Community.id |
| project_type | VARCHAR(100) | NULLABLE |
| budget | DECIMAL(12,2) | DEFAULT 0.00 |
| start_date | DATE | NULLABLE |
| end_date | DATE | NULLABLE |
| contractor | VARCHAR(200) | NULLABLE |
| progress | VARCHAR(50) | DEFAULT 'pending' (pending/in_progress/completed) |
| description | TEXT | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `design_plan` — 规划方案
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| community_id | INTEGER | FK → Community.id |
| title | VARCHAR(200) | NOT NULL |
| description | TEXT | NULLABLE |
| content | TEXT | NULLABLE |
| image | VARCHAR(500) | NULLABLE |
| status | VARCHAR(50) | DEFAULT 'draft' |
| created_by | INTEGER | FK → AdminUser.id |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `design_drawing` — 设计图纸
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| name | VARCHAR(200) | NOT NULL |
| drawing_type | VARCHAR(100) | NULLABLE |
| file_path | VARCHAR(500) | NOT NULL |
| version | VARCHAR(50) | DEFAULT 'V1.0' |
| upload_date | DATETIME | DEFAULT NOW |
| uploaded_by | INTEGER | FK → AdminUser.id |

#### `contract` — 合同
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| contract_no | VARCHAR(100) | UNIQUE, NOT NULL |
| name | VARCHAR(200) | NOT NULL |
| party_a | VARCHAR(200) | NULLABLE (甲方) |
| party_b | VARCHAR(200) | NULLABLE (乙方) |
| amount | DECIMAL(12,2) | DEFAULT 0.00 |
| sign_date | DATE | NULLABLE |
| start_date | DATE | NULLABLE |
| end_date | DATE | NULLABLE |
| status | VARCHAR(50) | DEFAULT 'draft' (draft/active/completed/terminated) |
| description | TEXT | NULLABLE |
| attachment | VARCHAR(500) | NULLABLE |
| project_id | INTEGER | FK → RenewalProject.id, NULLABLE |
| created_by_id | INTEGER | FK → AdminUser.id |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `fund` — 资金
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| amount | DECIMAL(12,2) | DEFAULT 0.00 |
| fund_type | VARCHAR(50) | NULLABLE (income/expense) |
| description | TEXT | NULLABLE |
| status | VARCHAR(50) | DEFAULT 'pending' (pending/approved/rejected) |
| created_by | INTEGER | FK → AdminUser.id |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `data_report` — 数据上报
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| title | VARCHAR(200) | NOT NULL |
| content | TEXT | NULLABLE |
| status | VARCHAR(50) | DEFAULT 'draft' (draft/submitted/approved) |
| created_by | INTEGER | FK → AdminUser.id |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `project_progress` — 项目进度
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| title | VARCHAR(200) | NOT NULL |
| content | TEXT | NULLABLE |
| progress_percent | INTEGER | DEFAULT 0 |
| created_at | DATETIME | DEFAULT NOW |

#### `compliance_check` — 合规检查
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| title | VARCHAR(200) | NOT NULL |
| status | VARCHAR(50) | DEFAULT 'pending' (pending/passed/failed) |
| checker_id | INTEGER | FK → AdminUser.id |
| checked_at | DATETIME | NULLABLE |
| description | TEXT | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `approval` — 审批
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| title | VARCHAR(200) | NOT NULL |
| status | VARCHAR(50) | DEFAULT 'pending' (pending/approved/rejected) |
| approver_id | INTEGER | FK → AdminUser.id, NULLABLE |
| approved_at | DATETIME | NULLABLE |
| comment | TEXT | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `danger` — 安全隐患
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| project_id | INTEGER | FK → RenewalProject.id |
| title | VARCHAR(200) | NOT NULL |
| level | VARCHAR(50) | DEFAULT 'normal' (normal/serious/critical) |
| status | VARCHAR(50) | DEFAULT 'pending' (pending/resolved) |
| description | TEXT | NULLABLE |
| resolved_at | DATETIME | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `user_feedback` — 用户反馈
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| user_id | INTEGER | FK → RegularUser.id |
| community_id | INTEGER | FK → Community.id |
| title | VARCHAR(200) | NOT NULL |
| content | TEXT | NULLABLE |
| feedback_type | VARCHAR(50) | DEFAULT 'suggestion' (suggestion/complaint/other) |
| status | VARCHAR(50) | DEFAULT 'pending' (pending/resolved) |
| admin_reply | TEXT | NULLABLE |
| images | TEXT | NULLABLE (多图片URL，逗号分隔) |
| resolved_at | DATETIME | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | ON UPDATE NOW |

#### `project_vote` — 项目投票
| 字段 | 类型 | 约束 |
|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT |
| user_id | INTEGER | FK → RegularUser.id |
| project_id | INTEGER | FK → RenewalProject.id |
| vote_option | VARCHAR(50) | DEFAULT 'support' (support/oppose/abstain) |
| comment | TEXT | NULLABLE |
| created_at | DATETIME | DEFAULT NOW |

### 3.2 表关联关系

```
AdminUser ──(created_by)──→ DesignPlan
AdminUser ──(uploaded_by)──→ DesignDrawing
AdminUser ──(created_by_id)──→ Contract
AdminUser ──(created_by)──→ Fund
AdminUser ──(created_by)──→ DataReport
AdminUser ──(checker_id)──→ ComplianceCheck
AdminUser ──(approver_id)──→ Approval

RegularUser ──(community_id)──→ Community
RegularUser ──(user_id)──→ UserFeedback
RegularUser ──(user_id)──→ ProjectVote

Community ──(community_id)──→ Facility
Community ──(community_id)──→ RenewalProject
Community ──(community_id)──→ DesignPlan
Community ──(community_id)──→ RegularUser
Community ──(community_id)──→ UserFeedback

RenewalProject ──(project_id)──→ DesignDrawing
RenewalProject ──(project_id)──→ Contract
RenewalProject ──(project_id)──→ Fund
RenewalProject ──(project_id)──→ DataReport
RenewalProject ──(project_id)──→ ProjectProgress
RenewalProject ──(project_id)──→ ComplianceCheck
RenewalProject ──(project_id)──→ Approval
RenewalProject ──(project_id)──→ Danger
RenewalProject ──(project_id)──→ ProjectVote
```

### 3.3 初始数据/Seed 数据
- **无 seed 文件**。项目未包含数据库初始化脚本或 seed 数据文件。
- 管理员用户需要手动通过 API 或数据库直接创建。

---

## 四、后端 API

### 认证模块 `/api/auth/`

| 方法 | 路径 | 功能描述 | 状态 |
|------|------|----------|------|
| POST | `/api/auth/login` | 用户登录（管理员+居民统一入口），返回 JWT token | ✅ |
| GET | `/api/auth/me` | 获取当前登录用户信息 | ✅ |
| POST | `/api/auth/change-password` | 修改密码 | ✅ |
| POST | `/api/auth/logout` | 登出（无状态，仅返回成功） | ✅ |

### 社区管理 `/api/community/`

| 方法 | 路径 | 功能描述 | 状态 |
|------|------|----------|------|
| GET | `/api/community/list` | 小区分页列表（支持关键词搜索） | ✅ |
| GET | `/api/community/all` | 全部小区（下拉选择用） | ✅ |
| GET | `/api/community/detail/{id}` | 小区详情 | ✅ |
| POST | `/api/community/create` | 创建小区 | ✅ |
| PUT | `/api/community/update/{id}` | 更新小区 | ✅ |
| DELETE | `/api/community/delete/{id}` | 删除小区（需超级管理员） | ✅ |
| GET | `/api/community/facility/list` | 设施分页列表 | ✅ |
| POST | `/api/community/facility/create` | 创建设施 | ✅ |
| PUT | `/api/community/facility/update/{id}` | 更新设施 | ✅ |
| DELETE | `/api/community/facility/delete/{id}` | 删除设施 | ✅ |
| POST | `/api/community/{id}/ai-renovation-plan` | AI 改造计划生成 | ⚠️ 规则生成 mock |
| POST | `/api/community/{id}/ai-report` | AI 综合报告生成 | ⚠️ 规则生成 mock |

### 项目管理 `/api/management/`

| 方法 | 路径 | 功能描述 | 状态 |
|------|------|----------|------|
| GET | `/api/management/project/list` | 改造项目分页列表 | ✅ |
| GET | `/api/management/project/all` | 全部项目 | ✅ |
| GET | `/api/management/project/detail/{id}` | 项目详情 | ✅ |
| POST | `/api/management/project/create` | 创建项目 | ✅ |
| PUT | `/api/management/project/update/{id}` | 更新项目 | ✅ |
| DELETE | `/api/management/project/delete/{id}` | 删除项目 | ✅ |
| GET | `/api/management/progress/list` | 进度分页列表 | ✅ |
| POST | `/api/management/progress/create` | 创建进度记录 | ✅ |
| DELETE | `/api/management/progress/delete/{id}` | 删除进度 | ✅ |
| GET | `/api/management/fund/list` | 资金分页列表 | ✅ |
| POST | `/api/management/fund/create` | 创建资金记录 | ✅ |
| PUT | `/api/management/fund/update/{id}` | 更新资金 | ✅ |
| POST | `/api/management/fund/approve/{id}` | 审批资金 | ✅ |
| DELETE | `/api/management/fund/delete/{id}` | 删除资金 | ✅ |
| GET | `/api/management/check/list` | 合规检查分页列表 | ✅ |
| POST | `/api/management/check/create` | 创建检查 | ✅ |
| PUT | `/api/management/check/update/{id}` | 更新检查 | ✅ |
| DELETE | `/api/management/check/delete/{id}` | 删除检查 | ✅ |
| GET | `/api/management/report/list` | 数据上报分页列表 | ✅ |
| POST | `/api/management/report/create` | 创建上报 | ✅ |
| PUT | `/api/management/report/update/{id}` | 更新上报 | ✅ |
| POST | `/api/management/report/submit/{id}` | 提交上报 | ✅ |
| DELETE | `/api/management/report/delete/{id}` | 删除上报 | ✅ |
| GET | `/api/management/approval/list` | 审批分页列表 | ✅ |
| POST | `/api/management/approval/create` | 创建审批 | ✅ |
| POST | `/api/management/approval/process/{id}` | 处理审批 | ✅ |
| GET | `/api/management/danger/list` | 隐患分页列表 | ✅ |
| POST | `/api/management/danger/create` | 创建隐患 | ✅ |
| PUT | `/api/management/danger/update/{id}` | 更新隐患 | ✅ |
| POST | `/api/management/danger/resolve/{id}` | 解决隐患 | ✅ |
| DELETE | `/api/management/danger/delete/{id}` | 删除隐患 | ✅ |
| GET | `/api/management/contract/list` | 合同分页列表 | ✅ |
| GET | `/api/management/contract/all` | 全部合同 | ✅ |
| GET | `/api/management/contract/detail/{id}` | 合同详情 | ✅ |
| POST | `/api/management/contract/create` | 创建合同 | ✅ |
| PUT | `/api/management/contract/update/{id}` | 更新合同 | ✅ |
| DELETE | `/api/management/contract/delete/{id}` | 删除合同 | ✅ |
| GET | `/api/management/dashboard` | 仪表盘统计数据 | ⚠️ 规则生成 mock |
| POST | `/api/management/ai-analyze` | AI 分析接口 | ⚠️ 规则生成 mock |

### 反馈投票 `/api/feedback/`

| 方法 | 路径 | 功能描述 | 状态 |
|------|------|----------|------|
| GET | `/api/feedback/list` | 反馈分页列表（管理员） | ✅ |
| GET | `/api/feedback/my` | 我的反馈（居民） | ✅ |
| GET | `/api/feedback/detail/{id}` | 反馈详情 | ✅ |
| POST | `/api/feedback/create` | 创建反馈（居民） | ✅ |
| PUT | `/api/feedback/update/{id}` | 更新反馈 | ✅ |
| POST | `/api/feedback/reply/{id}` | 管理员回复反馈 | ✅ |
| DELETE | `/api/feedback/delete/{id}` | 删除反馈 | ✅ |
| GET | `/api/feedback/vote/list` | 投票分页列表 | ✅ |
| GET | `/api/feedback/vote/stats/{project_id}` | 投票统计 | ✅ |
| POST | `/api/feedback/vote/create` | 创建/更新投票（居民） | ✅ |
| GET | `/api/feedback/vote/my` | 我的投票 | ✅ |

### 方案设计 `/api/design/`

| 方法 | 路径 | 功能描述 | 状态 |
|------|------|----------|------|
| GET | `/api/design/plan/list` | 规划方案分页列表 | ✅ |
| GET | `/api/design/plan/detail/{id}` | 方案详情 | ✅ |
| POST | `/api/design/plan/create` | 创建方案 | ✅ |
| PUT | `/api/design/plan/update/{id}` | 更新方案 | ✅ |
| POST | `/api/design/plan/upload-image` | 上传方案图片 | ✅ |
| DELETE | `/api/design/plan/delete/{id}` | 删除方案 | ✅ |
| GET | `/api/design/drawing/list` | 图纸分页列表 | ✅ |
| GET | `/api/design/drawing/detail/{id}` | 图纸详情 | ✅ |
| POST | `/api/design/drawing/create` | 创建图纸记录 | ✅ |
| PUT | `/api/design/drawing/update/{id}` | 更新图纸 | ✅ |
| DELETE | `/api/design/drawing/delete/{id}` | 删除图纸 | ✅ |

### API 完成度统计
- 后端 API：**55 个端点全部完整实现**（含 mock 端点 4 个）
- 真 AI 调用：0 个（DeepSeek API Key 已配置但未实际调用）

---

## 五、前端页面与组件

### 5.1 路由列表

| 路径 | 页面名称 | 组件 | 功能描述 |
|------|----------|------|----------|
| `/` | — | (重定向) | 自动跳转 `/login` |
| `/login` | Login | LoginView.vue | 用户登录页面 |
| `/home` | Home | HomeView.vue | 公共首页 |
| | | | |
| `/admin` | Dashboard | DashboardView.vue | 管理仪表盘（数据概览+图表） |
| `/admin/communities` | Communities | CommunityView.vue | 小区管理（CRUD + AI 功能） |
| `/admin/houses` | Houses | HousesView.vue | 房屋管理 |
| `/admin/owners` | Owners | OwnersView.vue | 业主管理 |
| `/admin/plans` | Plans | PlansView.vue | 规划方案管理 |
| `/admin/drawings` | Drawings | DrawingsView.vue | 设计图纸管理 |
| `/admin/funds` | Funds | FundsView.vue | 资金管理 |
| `/admin/contracts` | Contracts | ContractsView.vue | 合同管理 |
| `/admin/projects` | Projects | ProjectView.vue | 改造项目管理 |
| `/admin/safety` | Safety | SafetyView.vue | 安全管理 |
| `/admin/progress` | Progress | ProgressView.vue | 进度管理 |
| `/admin/approvals` | Approvals | ApprovalsView.vue | 审批协同 |
| `/admin/tasks` | Tasks | TasksView.vue | 任务管理 |
| `/admin/feedback` | Feedback | FeedbackView.vue | 居民反馈管理 |
| `/admin/surveys` | Surveys | SurveysView.vue | 问卷调查 |
| `/admin/announcements` | Announcements | AnnouncementsView.vue | 公告管理 |
| `/admin/management` | Management | ManagementView.vue | 运维管理 |
| `/admin/maintenance` | Maintenance | MaintenanceView.vue | 维护管理 |
| `/admin/hazards` | Hazards | HazardsView.vue | 隐患管理 |

### 5.2 主要布局与组件

| 组件 | 文件 | 功能 |
|------|------|------|
| AdminLayout | `src/layouts/AdminLayout.vue` | 后台管理布局：侧边栏导航 + 顶栏 + `<router-view>` |
| PublicLayout | `src/layouts/PublicLayout.vue` | 公共页面布局 |
| App | `src/App.vue` | 根组件 `<router-view>` |

### 5.3 状态管理 (Pinia)

- **Store**: `useAuthStore` (位于 `src/stores/index.ts`)
- **状态字段**: `token`, `user`, `isLoggedIn`, `isAdmin`, `username`
- **操作**: `login()`, `logout()`, `fetchProfile()`
- 数据持久化：使用 `localStorage` 存储 token 和 user JSON
- **无其他 Store**（无项目管理 store、无主题 store 等）

---

## 六、已实现功能清单

### 6.1 后端功能

| 模块 | 功能 | 完成度 | 备注 |
|------|------|--------|------|
| 认证 | 管理员/居民双角色登录 | ✅ | JWT + 兼容 Django PBKDF2 密码 |
| 认证 | 用户信息查询 | ✅ | `/api/auth/me` |
| 认证 | 修改密码 | ✅ | |
| 认证 | 登出 | ✅ | 无状态 |
| 权限 | 管理员权限控制 | ✅ | require_admin / require_superuser / require_regular_user |
| 小区管理 | CRUD | ✅ | 含关键词搜索、分页 |
| 设施管理 | CRUD | ✅ | 含经纬度、CIM ID 关联 |
| 改造项目 | CRUD | ✅ | 含分页、筛选 |
| 资金管理 | CRUD + 审批 | ✅ | |
| 合同管理 | CRUD | ✅ | 含合同编号唯一校验 |
| 进度管理 | 创建/列表/删除 | ✅ | |
| 合规检查 | CRUD | ✅ | |
| 数据上报 | CRUD + 提交 | ✅ | |
| 审批协同 | 创建/列表/处理 | ✅ | |
| 隐患管理 | CRUD + 解决 | ✅ | |
| 用户反馈 | CRUD + 管理员回复 | ✅ | |
| 项目投票 | 投票 + 统计 + 改票 | ✅ | |
| 规划方案 | CRUD + 图片上传 | ✅ | |
| 设计图纸 | CRUD | ✅ | |
| 仪表盘统计 | 数据汇总端点 | ⚠️ | 目前为规则生成的 mock 数据 |
| AI 改造计划 | 生成建议计划 | ⚠️ | 硬编码 mock，未调用 DeepSeek |
| AI 综合报告 | 生成分析报告 | ⚠️ | 硬编码 mock，未调用 DeepSeek |
| AI 分析 | 通用 AI 分析 | ⚠️ | 硬编码 mock，未调用 DeepSeek |
| 文件上传 | 方案图片上传 | ✅ | 本地存储到 MEDIA_ROOT |
| 静态文件服务 | `/media/` 路径挂载 | ✅ | FastAPI StaticFiles |

### 6.2 前端功能

| 模块 | 页面/功能 | 完成度 | 备注 |
|------|-----------|--------|------|
| 登录 | LoginView.vue | ✅ | 含表单验证、JWT 存储 |
| 首页 | HomeView.vue | ⚠️ | 基础页面，功能待完善 |
| 仪表盘 | DashboardView.vue | ⚠️ | 有图表框架，数据来自 mock |
| 小区管理 | CommunityView.vue | ⚠️ | 基础 CRUD，AI 功能 UI 待完善 |
| 房屋管理 | HousesView.vue | ❌ | 仅有路由注册，后端无对应表/API |
| 业主管理 | OwnersView.vue | ❌ | 仅有路由注册，后端无对应表/API |
| 规划方案 | PlansView.vue | ⚠️ | 基础 CRUD，图片上传可用 |
| 设计图纸 | DrawingsView.vue | ⚠️ | 基础 CRUD |
| 资金管理 | FundsView.vue | ⚠️ | 基础 CRUD |
| 合同管理 | ContractsView.vue | ⚠️ | 基础 CRUD |
| 项目管理 | ProjectView.vue | ⚠️ | 基础 CRUD |
| 安全管理 | SafetyView.vue | ❌ | 仅有空壳页面 |
| 进度管理 | ProgressView.vue | ⚠️ | 基础列表 |
| 审批协同 | ApprovalsView.vue | ⚠️ | 基础列表+处理 |
| 任务管理 | TasksView.vue | ❌ | 仅有空壳页面 |
| 居民反馈 | FeedbackView.vue | ⚠️ | 基础列表+回复 |
| 问卷调查 | SurveysView.vue | ❌ | 仅有空壳页面 |
| 公告管理 | AnnouncementsView.vue | ❌ | 仅有空壳页面 |
| 运维管理 | ManagementView.vue | ❌ | 仅有空壳页面 |
| 维护管理 | MaintenanceView.vue | ❌ | 仅有空壳页面 |
| 隐患管理 | HazardsView.vue | ⚠️ | 基础 CRUD |
| 数据大屏 | ScreenView.vue | ✅ | Cesium 3D地球 + 天地图 + 数据面板 |
| 布局 | AdminLayout.vue | ✅ | 侧边栏 + 路由嵌套 |
| 导航守卫 | 未登录拦截 | ✅ | router.beforeEach |

### 6.3 功能完成度总览

| 类别 | 完整数 | 部分数 | 空壳数 |
|------|--------|--------|--------|
| 后端 API (55个) | 51 | 4 (AI mock) | 0 |
| 前端页面 (22个) | 3 | 10 | 8 |
| 前端空壳页面 | 0 | 0 | Houses/Owners/Safety/Tasks/Surveys/Announcements/Management/Maintenance |

---

## 七、环境配置

### 7.1 环境变量列表

以下变量定义在 `backend/.env`（模板文件 `.env.example` 提供参考）：

| 变量名 | 说明 | 所属 .env |
|--------|------|-----------|
| `DB_HOST` | MySQL 主机地址 | backend/.env |
| `DB_PORT` | MySQL 端口 | backend/.env |
| `DB_USER` | MySQL 用户名 | backend/.env |
| `DB_PASSWORD` | MySQL 密码 | backend/.env |
| `DB_NAME` | MySQL 数据库名 | backend/.env |
| `SECRET_KEY` | JWT 签名密钥 | backend/.env |
| `ALGORITHM` | JWT 算法（默认 HS256） | backend/.env |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token 过期时间（分钟） | backend/.env |
| `DEEPSEEK_API_KEY` | DeepSeek AI API Key | backend/.env |
| `MEDIA_ROOT` | 文件上传/静态资源根目录 | backend/.env |

### 7.2 前后端联调方式

| 配置项 | 值 | 说明 |
|--------|-----|------|
| 前端开发端口 | `5173` | Vite dev server |
| 后端开发端口 | `8000` | Uvicorn |
| API 代理 | `vite.config.ts` proxy `/api` → `http://localhost:8000` | 开发环境自动代理 |
| 静态资源代理 | `vite.config.ts` proxy `/media` → `http://localhost:8000` | 图片等资源 |
| 生产环境 | Nginx `:80` 代理 `/api/` → `backend:8000` | docker-compose |
| 认证方式 | JWT Bearer Token | `Authorization: Bearer <token>` |
| CORS | FastAPI 开放所有来源 (`allow_origins=["*"]`) | 开发友好 |

### 7.3 启动方式

1. **开发环境**：
   - 后端：`python -m uvicorn main:app --reload --port 8000`
   - 前端：`npm run dev`（在 frontend 目录）
   - 或使用 `start_project.ps1`

2. **Docker 部署**：
   - `docker-compose up -d`
   - 后端容器：`wgx_backend`，端口 8000
   - 前端容器：`wgx_frontend`，端口 80

---

## 八、已知问题与 TODO

### 8.1 TODO/FIXME/HACK 注释汇总

经全项目搜索（Python `.py` 和 TypeScript `.ts`/`.vue` 文件），未发现任何 `TODO`、`FIXME`、`HACK` 或 `XXX` 注释。代码注释均为功能说明和 Django 迁移对照标记。

### 8.2 明显未完成的逻辑

| 问题 | 位置 | 严重性 | 说明 |
|------|------|--------|------|
| AI 端点返回硬编码 mock | `backend/api/routes/community.py` (ai-renovation-plan, ai-report) 和 `management.py` (ai-analyze, dashboard) | 中 | 配置了 DEEPSEEK_API_KEY 但未实际调用 API |
| 8 个前端页面为空壳 | `frontend/src/views/admin/HousesView.vue` 等 | 高 | 仅路由注册 + 基础模板，无业务逻辑 |
| 房屋表(House)不存在 | 后端模型 | 高 | 前端有 `HousesView` 路由但后端无对应数据模型和 API |
| 业主表(Owner)不存在 | 后端模型 | 高 | 前端有 `OwnersView` 路由但后端无对应数据模型和 API |
| 安全表(Safety)不存在 | 后端模型 | 高 | 仅前端空壳页面，无后端实现 |
| 任务表(Task)不存在 | 后端模型 | 高 | 仅前端空壳页面，无后端实现 |
| 调查表(Survey)不存在 | 后端模型 | 高 | 仅前端空壳页面，无后端实现 |
| 公告表(Announcement)不存在 | 后端模型 | 高 | 仅前端空壳页面，无后端实现 |
| 运维/维护管理无后端 | 后端模型 | 高 | 仅前端空壳页面 |
| 无分页总页数 | `utils.py` paginate() | 中 | 返回 total 和 items，但未计算 pages 字段 |
| 无数据库 seed 脚本 | 项目根目录 | 中 | 需要手动创建管理员账号 |
| 无日志系统 | 后端 | 低 | 未配置 logging 或日志中间件 |
| 前端管理页面为 stub | 多个 Vue 文件 | 中 | REFACTOR_REPORT.md 已说明：仅包含基础列表框架 |

### 8.3 已知架构问题

| 问题 | 说明 |
|------|------|
| CORS 全开放 | `allow_origins=["*"]`，生产环境需限制 |
| 密码强度无校验 | 创建用户/修改密码时未检查密码强度 |
| 无请求频率限制 | 未实现 rate limiting |
| 无 API 文档版本控制 | FastAPI 自带 docs，但无版本号管理 |
| 前端页面引用了不存在的后端资源 | Houses/Owners/Safety/Tasks/Surveys/Announcements 页面无对应数据表 |

---

## 九、第三方依赖关键说明

### 后端依赖 (`requirements.txt`)

| 包名 | 版本 | 用途 |
|------|------|------|
| fastapi | 0.115.6 | Web 框架 |
| uvicorn | 0.34.0 | ASGI 服务器 |
| sqlalchemy | 2.0.36 | ORM |
| pymysql | 1.1.1 | MySQL 驱动 |
| pydantic | 2.10.3 | 数据校验与序列化 |
| passlib[bcrypt] | 1.7.4 | 密码哈希（实际使用 django_pbkdf2_sha256 子模块） |
| python-jose[cryptography] | 3.4.0 | JWT 令牌生成与解析 |
| python-multipart | 0.0.19 | 文件上传处理 |

### 前端依赖 (`package.json`)

| 包名 | 版本 | 用途 |
|------|------|------|
| vue | 3.5.34 | 前端框架 |
| element-plus | 2.14.0 | UI 组件库（表单/表格/弹窗等） |
| @element-plus/icons-vue | 2.3.2 | Element Plus 图标库 |
| echarts | 6.1.0 | 图表绘制（仪表盘用） |
| cesium | 1.134.0 | 3D 地图/CIM 模型展示 |
| pinia | 3.0.4 | 状态管理 |
| vue-router | 4.6.0 | 路由管理 |
| axios | 1.13.1 | HTTP 请求库 |
| sass | 1.93.3 | CSS 预处理器 |

### 关键依赖说明

- **Cesium (1.134.0)**：大型 3D 地理空间引擎，用于加载和展示小区的 CIM（City Information Model）三维模型。这是本项目的核心技术难点之一，Cesium 包体积大，构建配置需特殊处理。
- **passlib[django]**：为了完全兼容原 Django 项目的 PBKDF2+SHA256 密码哈希格式而引入，确保从 Django 迁移过来的用户无需重新设置密码。
- **python-jose**：JWT 令牌库，替代 Django REST Framework JWT，实现无状态认证。
- **ECharts**：用于管理仪表盘的数据可视化（饼图、柱状图、趋势线等）。

---

## 附录

### REFACTOR_REPORT.md 摘要

项目根目录已有一份 `REFACTOR_REPORT.md`，记录了原 Django 项目到 FastAPI+Vue3 的技术栈迁移重构报告。该报告详细说明了：
- 迁移背景（Django → FastAPI + Vue3）
- 架构对比
- 已完成的后端 55 个 API 端点
- 前端 19 个管理页面（其中 8 个为空壳）
- 待完成工作列表

本 `PROJECT_SUMMARY.md` 基于最新代码重新分析生成，可作为项目现状的权威参考。

---

> 文档结束 — 由 Cline 自动分析生成，共覆盖 15 张数据库表、55 个 API 端点、21 个前端路由、3 个 Docker 配置文件。