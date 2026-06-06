# 文件结构整理报告

> 检查日期：2026-06-05

## 当前目录树（排除 node_modules / .venv / __pycache__）

```
d:/SJX_python/wgx/
├── .claude/                          # Claude Code 配置
├── .git/                             # Git 仓库
├── .idea/                            # PyCharm IDE 配置
├── .venv/                            # ❌ 孤儿虚拟环境 (79 MB)，可删除
├── .vscode/                          # VS Code 配置
├── backend.log                       # ❌ 旧运行日志 (2 KB)，可删除
├── wg                                # ❌ 旧测试脚本，可删除或移到 tools/
│
└── wgx_new/                          # ===== 实际项目根目录 =====
    ├── .dockerignore
    ├── .env                          # ❌ 重复的凭据文件，已被 git 追踪
    ├── .gitignore
    ├── docker-compose.yml
    ├── Dockerfile.backend
    ├── Dockerfile.frontend
    ├── nginx.conf
    ├── PROJECT_SELF_CHECK.md         # 自检报告
    ├── PROJECT_SUMMARY.md            # 项目说明 (809 行)
    ├── REFACTOR_REPORT.md            # 重构报告 (715 行)
    ├── FILE_STRUCTURE_AUDIT.md       # 本文件
    ├── t.py                          # ❌ 临时测试脚本，可删除或移到 tools/
    ├── start_project.ps1             # 启动脚本 (已在工作区删除)
    ├── stop_project.ps1              # 停止脚本 (已在工作区删除)
    │
    ├── backend/
    │   ├── .env                      # ❌ 重复的凭据文件，已被 git 追踪
    │   ├── .env.example              # ✅ 安全的模板文件
    │   ├── requirements.txt
    │   ├── config.py
    │   ├── database.py
    │   ├── main.py
    │   ├── package-lock.json         # ❌ Node 产物误入 Python 目录
    │   ├── backend.log               # ❌ 运行日志，应 gitignore
    │   ├── auth/                     # ✅ 认证模块
    │   │   ├── __init__.py
    │   │   ├── dependencies.py
    │   │   └── security.py
    │   ├── api/                      # ✅ API 路由
    │   │   ├── __init__.py
    │   │   └── routes/
    │   │       ├── __init__.py
    │   │       ├── auth.py
    │   │       ├── community.py
    │   │       ├── design.py
    │   │       ├── feedback.py
    │   │       └── management.py
    │   ├── models/                   # ✅ ORM 模型
    │   │   ├── __init__.py
    │   │   ├── community.py
    │   │   ├── contract.py
    │   │   ├── design.py
    │   │   ├── feedback.py
    │   │   ├── management.py
    │   │   └── user.py
    │   ├── schemas/                  # ✅ Pydantic 模型
    │   │   ├── __init__.py
    │   │   ├── auth.py
    │   │   ├── common.py
    │   │   ├── community.py
    │   │   ├── contract.py
    │   │   ├── design.py
    │   │   ├── feedback.py
    │   │   └── management.py
    │   ├── middleware/               # ⚠️ 仅有 __init__.py，空模块
    │   ├── services/                 # ⚠️ 仅有 __init__.py，空模块
    │   ├── utils/                    # ✅ 工具函数
    │   │   ├── __init__.py
    │   │   └── helpers.py
    │   ├── media/                    # 上传文件
    │   │   ├── cim_models/
    │   │   └── plan_images/          # 7 张 PNG
    │   └── static/
    │       └── images/logo.png
    │
    └── frontend/
        ├── .gitignore
        ├── index.html
        ├── package.json
        ├── package-lock.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── tsconfig.app.json
        ├── tsconfig.node.json
        ├── README.md                 # 5 行占位文件
        ├── dist/                     # ⚠️ 构建产物 (3.6 MB)，应 gitignore
        ├── public/
        │   ├── favicon.svg
        │   ├── icons.svg
        │   └── logo.png
        ├── src/
        │   ├── main.ts
        │   ├── App.vue
        │   ├── api/index.ts
        │   ├── router/index.ts
        │   ├── stores/index.ts
        │   ├── utils/index.ts
        │   ├── assets/
        │   │   ├── hero.png
        │   │   ├── vite.svg
        │   │   └── styles/
        │   │       ├── global.scss
        │   │       └── base/
        │   │           ├── _variables.scss
        │   │           └── _mixins.scss
        │   ├── components/           # ⚠️ 空目录
        │   ├── layouts/
        │   │   ├── AdminLayout.vue
        │   │   └── DefaultLayout.vue
        │   └── views/
        │       ├── HomeView.vue
        │       ├── LoginView.vue
        │       ├── ScreenView.vue
        │       └── admin/            # 20 个管理页面
        │           ├── AnnouncementsView.vue
        │           ├── ApprovalsView.vue
        │           ├── CommunityView.vue
        │           ├── ContractsView.vue
        │           ├── DashboardView.vue
        │           ├── DrawingsView.vue
        │           ├── FeedbackView.vue
        │           ├── FundsView.vue
        │           ├── HazardsView.vue
        │           ├── HousesView.vue
        │           ├── MaintenanceView.vue
        │           ├── ManagementView.vue
        │           ├── OwnersView.vue
        │           ├── PlansView.vue
        │           ├── ProgressView.vue
        │           ├── ProjectView.vue
        │           ├── SafetyView.vue
        │           ├── SurveysView.vue
        │           └── TasksView.vue
        └── .vscode/
            └── extensions.json
```

---

## 发现的问题及清理建议

### 🔴 必须处理

| # | 问题 | 位置 | 操作 |
|---|------|------|------|
| 1 | 30 个 `.pyc` 文件已被 git 追踪 | `wgx_new/backend/` 下各级 `__pycache__/` | `git rm --cached -r` 移除追踪，`.gitignore` 已有规则 |
| 2 | `.env` 凭据文件被 git 追踪 | `wgx_new/.env` 和 `wgx_new/backend/.env` | 立即轮换所有凭据，然后 `git rm --cached` 移除 |
| 3 | 根目录缺少 `.gitignore` | `d:/SJX_python/wgx/` | 创建根级 `.gitignore` |
| 4 | `package-lock.json` 在 Python 后端目录 | `wgx_new/backend/package-lock.json` | 删除此文件 |

### 🟡 建议清理

| # | 问题 | 位置 | 操作 |
|---|------|------|------|
| 5 | 孤儿 `.venv` (79 MB) | `d:/SJX_python/wgx/.venv/` | 删除，实际使用在 `wgx_new/backend/.venv/` |
| 6 | 两个重复的 `.env` 文件 | `wgx_new/.env` + `wgx_new/backend/.env` | 保留 `backend/.env`，删除 `wgx_new/.env` |
| 7 | 两个 `backend.log` | 根目录 + `wgx_new/backend/` | 删除两个日志文件 |
| 8 | 两个重复的测试脚本 | 根目录 `wg` + `wgx_new/t.py` | 移到 `tools/` 目录或删除 |
| 9 | `dist/` 构建产物 (3.6 MB) | `wgx_new/frontend/dist/` | 已 gitignored，确认未被追踪 |
| 10 | 空目录 | `middleware/`, `services/`, `components/`, `staticfiles/` | 可保留（预留扩展）或删除 |

### 🔵 建议优化

| # | 问题 | 当前 | 建议 |
|---|------|------|------|
| 11 | 大型文档冗余 | `PROJECT_SUMMARY.md` (809行) + `REFACTOR_REPORT.md` (715行) | 合并到 `docs/` 目录 |
| 12 | 缺少 `tools/` 目录 | 测试脚本散落在根目录 | 创建 `tools/` 统一存放辅助脚本 |
| 13 | 缺少 `docs/` 目录 | 文档散落 | 创建 `docs/` 统一存放项目文档 |
| 14 | 根目录 `.gitignore` 缺失 | 无根级保护 | 创建，覆盖 `.venv/`, `*.log`, `.claude/` 等 |
| 15 | 废弃的启动脚本 | `start_project.ps1`, `stop_project.ps1` | 工作区已标记删除，需要 commit |

---

## 建议的目标目录结构

```
d:/SJX_python/wgx/
├── .gitignore                        # ✅ 新增：根级 gitignore
├── .claude/
├── .git/
├── .idea/
├── .vscode/
│
└── wgx_new/                          # 项目根
    ├── .env                          # 仅保留一份（backend/.env 移上来或保留在 backend/）
    ├── .gitignore
    ├── .dockerignore
    ├── docker-compose.yml
    ├── Dockerfile.backend
    ├── Dockerfile.frontend
    ├── nginx.conf
    ├── requirements.txt              # 开发依赖统一放这里或 backend/
    │
    ├── docs/                         # ✅ 新增：文档集中管理
    │   ├── PROJECT_SUMMARY.md
    │   ├── REFACTOR_REPORT.md
    │   ├── PROJECT_SELF_CHECK.md
    │   └── FILE_STRUCTURE_AUDIT.md
    │
    ├── tools/                        # ✅ 新增：辅助脚本
    │   └── test_login.py
    │
    ├── backend/
    │   ├── .env
    │   ├── .env.example
    │   ├── requirements.txt
    │   ├── main.py
    │   ├── config.py
    │   ├── database.py
    │   ├── auth/
    │   ├── api/
    │   ├── models/
    │   ├── schemas/
    │   ├── middleware/
    │   ├── services/
    │   ├── utils/
    │   ├── media/
    │   └── static/
    │
    └── frontend/
        ├── .gitignore
        ├── package.json
        ├── vite.config.ts
        ├── index.html
        ├── public/
        └── src/
            ├── api/
            ├── assets/
            ├── components/
            ├── layouts/
            ├── router/
            ├── stores/
            ├── utils/
            └── views/
```

---

## 体积统计

| 内容 | 大小 | 备注 |
|------|------|------|
| `frontend/node_modules/` | ~457 MB | npm 依赖，不提交 git |
| `.venv/` (根目录) | ~79 MB | ❌ 可删除 |
| `backend/.venv/` | ~78 MB | Python 依赖，不提交 git |
| `frontend/dist/` | ~3.6 MB | ❌ 构建产物，应 gitignore |
| 项目源码 | ~2 MB | 实际的源代码 |
| **合计** | **~620 MB** | 扣除可删除项后约 ~460 MB |

---

## 立即可执行的清理操作

以下操作可以安全执行（不会影响代码运行）：

```bash
# 1. 删除孤儿 .venv
rm -rf .venv

# 2. 删除根目录旧日志
rm backend.log

# 3. 删除 backend 目录错误放置的 package-lock.json
rm wgx_new/backend/package-lock.json

# 4. 删除 backend 日志
rm wgx_new/backend/backend.log

# 5. 创建 docs/ 目录并移动文档
mkdir -p wgx_new/docs
mv wgx_new/PROJECT_SELF_CHECK.md wgx_new/docs/
mv wgx_new/PROJECT_SUMMARY.md wgx_new/docs/
mv wgx_new/REFACTOR_REPORT.md wgx_new/docs/
mv wgx_new/FILE_STRUCTURE_AUDIT.md wgx_new/docs/

# 6. 创建 tools/ 目录并移动测试脚本
mkdir -p wgx_new/tools
mv wg t.py wgx_new/tools/test_login.py

# 7. 创建根目录 .gitignore
# (内容见下方建议)

# 8. 从 git 追踪中移除 .pyc 文件
find wgx_new -name "*.pyc" -exec git rm --cached {} \;

# 9. 从 git 追踪中移除 .env 文件（需先轮换凭据）
git rm --cached wgx_new/.env wgx_new/backend/.env
```
