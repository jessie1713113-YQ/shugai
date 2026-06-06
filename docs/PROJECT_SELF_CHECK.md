# 项目自检报告 — 老旧小区改造数字管理平台

> 检查日期：2026-06-05 | 分支：main | 审查范围：全栈（后端 + 前端 + 部署配置）

## 项目概览

| 维度 | 说明 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Bootstrap 5 + ECharts |
| 后端 | FastAPI 0.115 + SQLAlchemy 2.0 + PyMySQL + JWT 认证 |
| 地图引擎 | Cesium + 天地图 WMTS |
| 数据库 | MySQL 8.x（`old_community_renewal`） |
| 部署 | Docker Compose（backend + frontend + Nginx） |
| 模块数 | 7 大业务模块（数据采集、方案设计、资金管理、施工管控、审批协同、居民互动、运维管理） |
| 后端路由 | 5 个 Router（auth / community / management / feedback / design） |
| 数据模型 | 15 个 ORM Model（12 张业务表 + 2 张用户表 + 1 张合同表） |
| 当前分支 | `main`，有大量重命名/重组未提交 |

---

## 🔴 严重问题（P0 — 必须立即修复）

### 1. `.env` 文件包含真实凭据且可能残留在 Git 历史中

**文件**：[backend/.env](backend/.env)

| 凭据 | 行 | 风险等级 |
|------|-----|---------|
| `SECRET_KEY=django-insecure-t7ul&v1=+4vi@l(p0lng$p)%@*ru6kyvpiu$=z3yv!_++r!pp^` | L2 | 🔴 严重 — JWT 签名密钥暴露 |
| `DB_PASSWORD=tc1313113` | L13 | 🔴 严重 — MySQL root 密码暴露 |
| `DEEPSEEK_API_KEY=sk-3e2dab04e33a4053a9438c0a9d58419e` | L20 | 🔴 严重 — AI API Key 可被盗刷 |

**证据**：Git 历史中 `wgx_new/backend/.env` 曾以 `D`（deleted from index）状态出现，说明此文件曾被 git 追踪。即使现在 `.gitignore` 中包含 `.env`，历史记录中仍可检出凭据。

**修复建议**：
1. 立即在对应平台轮换所有已暴露的密钥和密码
2. 使用 `git filter-repo` 或 `BFG Repo-Cleaner` 清理 Git 历史
3. 创建 `backend/.env.example` 模板文件（不含真实值）供开发者参考

---

### 2. 天地图 API Key 硬编码在前端源码

**文件**：[frontend/src/views/ScreenView.vue](frontend/src/views/ScreenView.vue)

```ts
TIANDITU_KEY = '5b5d0a8dc619638214d10f0dc87eabaf'
```

该 Key 直接写在前端代码中，构建后会打包进 JS 文件，任何人可通过浏览器 DevTools 获取。

**修复建议**：通过后端 API 代理天地图请求，或至少使用环境变量（`VITE_TIANDITU_KEY`）注入。

---

### 3. `datetime.utcnow()` 已弃用（Python 3.12+）

**文件**：[backend/auth/security.py:47](backend/auth/security.py#L47)

```python
expire = datetime.utcnow() + (expires_delta or timedelta(...))
```

Python 3.12+ 已弃用 `datetime.utcnow()`，运行时会抛出 `DeprecationWarning`，未来版本将移除。

**修复建议**：
```python
from datetime import datetime, timezone
expire = datetime.now(timezone.utc) + (expires_delta or timedelta(...))
```

---

### 4. 缺少数据库迁移工具（Alembic）

**文件**：[backend/main.py:18](backend/main.py#L18)

代码注释明确写道"生产环境请使用 Alembic 迁移"，但项目中：
- 无 `alembic.ini` 配置文件
- 无 `migrations/` 目录
- `requirements.txt` 中未包含 `alembic`

当前只能依赖手动建表，生产环境完全不可接受。

**修复建议**：初始化 Alembic（`alembic init migrations`），生成初始迁移脚本，加入 `requirements.txt`。

---

## 🟡 重要问题（P1 — 应在本次迭代修复）

### 5. 登录接口无暴力破解防护

**文件**：[backend/api/routes/auth.py:20](backend/api/routes/auth.py#L20)

`/api/auth/login` 没有任何速率限制、无验证码、无账户锁定机制。攻击者可无限制尝试用户名/密码组合。

**修复建议**：引入 `slowapi` 中间件，对登录端点做 IP 级别限流（如每分钟 5 次）。

---

### 6. N+1 查询问题（多处，影响性能）

以下接口在循环内对每条记录逐个查询关联数据，导致数据库查询次数 = 1 + N：

| 接口 | 文件:行 | N+1 查询内容 |
|------|---------|-------------|
| `approval_list` | [management.py:578-581](backend/api/routes/management.py#L578-L581) | 每条审批单独查申请人、审批人 |
| `contract_list` | [management.py:958-960](backend/api/routes/management.py#L958-L960) | 每条合同单独查项目名称 |
| `danger_list` | [management.py:659](backend/api/routes/management.py#L659) | 每条隐患单独查小区名称 |
| `plan_list` | [design.py:54](backend/api/routes/design.py#L54) | 每个方案单独查小区名称 |
| `drawing_list` | [design.py:212](backend/api/routes/design.py#L212) | 每张图纸单独查项目名称 |
| `feedback_list` | [feedback.py:55](backend/api/routes/feedback.py#L55) | 每条反馈单独查用户名称 |
| `vote_list` | [feedback.py:210](backend/api/routes/feedback.py#L210) | 每条投票单独查用户名称 |
| `dashboard` | [management.py:817](backend/api/routes/management.py#L817) | 近期项目逐个查小区名称 |

**修复建议**：使用 SQLAlchemy `joinedload()` / `selectinload()` 预加载关联数据，或使用 JOIN + 一次性查询。

---

### 7. 投票统计接口无认证保护

**文件**：[backend/api/routes/feedback.py:220-244](backend/api/routes/feedback.py#L220-L244)

```python
@router.get("/vote/stats/{project_id}")
def vote_stats(project_id: int, db: Session = Depends(get_db)):
    # 没有任何 user_info 依赖！
```

该接口无需登录即可访问，任何人可获取项目投票统计数据。相比之下，`vote_list` 需要 `require_admin`。

---

### 8. 响应格式不统一（前后端对接隐患）

后端 3 种不同的响应格式混用：

| 格式 | 示例 | 使用位置 |
|------|------|---------|
| 直接返回 Pydantic Model | `LoginResponse(...)` | login 接口 |
| `{"success": True, "data": ..., "message": ...}` | `success_response(...)` | 大部分 CRUD |
| `{"status": "ok", "project": ...}` | `health_check()` | 健康检查 |

前端需要针对不同接口做不同解析逻辑，容易导致数据显示异常或静默失败。

---

### 9. 文件上传缺少大小校验

**文件**：[backend/api/routes/design.py:144-169](backend/api/routes/design.py#L144-L169)

`plan_upload_image` 接口：
- 只检查了 MIME 类型（`content_type`），未检查实际文件内容
- 未使用 `config.py` 中已定义的 `FILE_UPLOAD_MAX_MEMORY_SIZE`（100MB）
- `file.file.read()` 会将整个文件读入内存，大文件可导致 OOM

**修复建议**：添加文件大小检查，使用流式写入或 `shutil.copyfileobj`。

---

### 10. ForeignKey 约束不完整，数据库引用完整性缺失

以下字段使用普通 `BigInteger` 而非 `ForeignKey`，数据库层面无法保证引用完整性：

| 模型 | 字段 | 应引用 |
|------|------|--------|
| `ProjectVote` | `user_id` | `regular_user.id` |
| `FundRecord` | `applicant_id` | `admin_user.id` |
| `FundRecord` | `approver_id` | `admin_user.id` |
| `ProjectProgress` | `recorded_by_id` | `admin_user.id` |
| `ComplianceCheck` | `checked_by_id` | `admin_user.id` |
| `DataReport` | `reporter_id` | `admin_user.id` |
| `ApprovalRequest` | `applicant_id` | `admin_user.id` |
| `ApprovalRequest` | `approver_id` | `admin_user.id` |
| `HiddenDangerScan` | `scanned_by_id` | `admin_user.id` |
| `DesignPlan` | `created_by` | `admin_user.id` |
| `DesignDrawing` | `uploaded_by` | `admin_user.id` |
| `Contract` | `created_by_id` | `admin_user.id` |

---

### 11. 静态文件挂载裸 except 吞异常

**文件**：[backend/main.py:52-60](backend/main.py#L52-L60)

```python
try:
    app.mount("/static", StaticFiles(directory=str(settings.STATIC_ROOT)), name="static")
except Exception:
    pass  # 开发模式下静态目录可能不存在
```

`except Exception: pass` 会隐藏权限错误、路径配置错误等真正的问题。应至少记录日志或限定只捕获 `FileNotFoundError` / `NotADirectoryError`。

---

### 12. CORS 端口不匹配

- [backend/config.py:61](backend/config.py#L61)：`CORS_ORIGINS` 配置为 `http://localhost:5177`
- [frontend/vite.config.ts](frontend/vite.config.ts)：dev server 端口可能为其他值

如果前端不使用 Vite proxy 直接访问后端，CORS 可能拒绝请求。建议从环境变量读取。

---

## 🔵 建议改进（P2 — 后续迭代）

### 13. JWT 无状态导致 Token 无法吊销

**文件**：[backend/api/routes/auth.py:125-131](backend/api/routes/auth.py#L125-L131)

Logout 接口是空操作（仅返回 `{"success": True, "message": "已登出"}`）。Token 一经签发在过期前无法主动失效。如果用户修改密码或管理员禁用账号后，已签发的 Token 仍可继续使用。

**修复建议**：引入 Redis 维护 Token 黑名单，或在 `get_current_user` 依赖中增加额外的状态检查。

---

### 14. `middleware/__init__.py` 为空，无请求日志

**文件**：[backend/middleware/__init__.py](backend/middleware/__init__.py) — 空文件

建议至少添加：
- 请求耗时日志中间件
- 全局异常处理中间件（统一错误响应格式）

---

### 15. 前端路由守卫仅检查 Token 存在性，不验证有效性

**文件**：[frontend/src/router/index.ts:68-77](frontend/src/router/index.ts#L68-L77)

```ts
const token = localStorage.getItem('token')
if (to.meta.requiresAuth && !token) {
  next({ name: 'Login' })
}
```

过期 Token 会允许用户进入 `/admin` 页面，直到发起 API 请求时被 401 拦截后才跳转。用户体验差，且可能短暂看到管理界面骨架。

---

### 16. ScreenView 中硬编码假数据

**文件**：[frontend/src/views/ScreenView.vue](frontend/src/views/ScreenView.vue)

`progressItems`、`activities`、`warnings`、`feedbacks` 全部为硬编码假数据，`satisfaction` 默认值 92%。API 失败时静默降级为假数据，用户无法区分真实数据和占位数据。

---

### 17. Docker Compose `depends_on` 缺少健康检查

**文件**：[docker-compose.yml:32-33](docker-compose.yml#L32-L33)

```yaml
depends_on:
  - backend
```

这只保证容器启动顺序，不保证后端已就绪。FastAPI 启动需要时间，此期间 Nginx 代理请求会返回 502。

**修复建议**：添加 `healthcheck` 并使用 `condition: service_healthy`。

---

### 18. 无测试文件

`requirements.txt` 已包含 `pytest==8.3.4` 和 `httpx==0.28.1`，但项目中没有任何测试文件（`test_*.py`）。建议至少为核心认证逻辑和关键 API 添加测试。

---

### 19. ALLOWED_HOSTS 类型注解不完整

**文件**：[backend/config.py:22](backend/config.py#L22)

```python
ALLOWED_HOSTS: list = ["*"]  # 应为 list[str]
```

---

### 20. cesium 依赖归类不当

**文件**：[frontend/package.json](frontend/package.json)

`cesium` 放在 `dependencies`（正确），但 `vite-plugin-cesium` 放在 `devDependencies`（也正确）。经核实，此处与旧报告不同——当前 `cesium` 已在 `dependencies` 中。此项已修正。

---

## ✅ 做得好的方面

| 方面 | 说明 |
|------|------|
| **项目结构** | 清晰的模块分层：models / schemas / routes / auth / utils / middleware |
| **注释文档** | 中英文注释详尽，明确标注了 Django → FastAPI 迁移对应关系 |
| **类型安全** | Pydantic Schema（请求验证）+ SQLAlchemy Model（ORM 映射）双重校验 |
| **ORM 设计** | 正确使用 `relationship()` + `back_populates` + `cascade` |
| **Docker 部署** | 前端多阶段构建（Node build → Nginx），合理的容器编排 |
| **Nginx 配置** | Gzip 压缩、静态资源长期缓存（1y）、History Mode SPA 路由、API 反向代理 |
| **分页支持** | 所有列表接口均实现分页查询（`page` + `page_size`） |
| **角色权限** | 灵活的依赖注入体系：`require_admin` / `require_superuser` / `require_role(...)` / `require_regular_user` |
| **密码安全** | 使用 Django PBKDF2-SHA256 格式，兼容旧系统密码迁移 |
| **API 设计** | RESTful 风格，统一前缀 `/api/`，Swagger 文档自动生成 |
| **前端工程化** | TypeScript 严格模式，Pinia 状态管理，路由懒加载，axios 拦截器 |

---

## 修复优先级总览

| 优先级 | # | 问题 | 影响范围 | 修复难度 |
|--------|---|------|---------|---------|
| **P0** | 1 | 凭据硬编码 + Git 历史残留 | 安全 — 数据库/AI API 被盗用 | 中 |
| **P0** | 2 | 天地图 Key 暴露前端 | 安全 — API Key 滥用 | 低 |
| **P0** | 3 | `datetime.utcnow()` 弃用 | 兼容性 — Python 3.12+ 警告 | 低 |
| **P0** | 4 | 缺少 Alembic 迁移 | 运维 — 数据库无法版本化管理 | 中 |
| **P1** | 5 | 登录无速率限制 | 安全 — 暴力破解风险 | 低 |
| **P1** | 6 | N+1 查询（8 处） | 性能 — 数据库压力线性增长 | 中 |
| **P1** | 7 | 投票统计无认证 | 安全 — 数据泄露 | 低 |
| **P1** | 8 | 响应格式不统一 | 可维护性 — 前后端对接隐患 | 中 |
| **P1** | 9 | 文件上传无大小校验 | 安全 — OOM / 存储耗尽 | 低 |
| **P1** | 10 | ForeignKey 约束缺失 | 数据完整性 | 中 |
| **P1** | 11 | 裸 except 吞异常 | 可观测性 — 错误被隐藏 | 低 |
| **P1** | 12 | CORS 端口配置 | 功能 — 开发环境跨域失败 | 低 |
| **P2** | 13 | JWT 无法吊销 | 安全 — 已签发 Token 不可控 | 高 |
| **P2** | 14 | 中间件缺失 | 可观测性 | 低 |
| **P2** | 15 | 前端路由守卫不验 Token 有效性 | 用户体验 | 低 |
| **P2** | 16 | ScreenView 硬编码假数据 | 功能完整性 | 中 |
| **P2** | 17 | Docker 缺少健康检查 | 运维 — 启动时序不可靠 | 低 |
| **P2** | 18 | 无测试文件 | 质量保障 | 高 |
| **P2** | 19 | 类型注解不完整 | 代码质量 | 低 |
| **P2** | 20 | 已修正（cesium 归类正确） | — | — |

---

## 统计

| 类别 | 数量 |
|------|------|
| 🔴 严重（P0） | 4 |
| 🟡 重要（P1） | 8 |
| 🔵 建议（P2） | 8 |
| **合计** | **20** |
