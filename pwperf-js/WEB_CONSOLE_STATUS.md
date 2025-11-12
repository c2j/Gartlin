# pwperf-js Web Console 现状分析

## 📋 概述

本文档分析 pwperf-js (TypeScript 版本) 的 Web Console 功能现状，并与 pwperf (Python 版本) 进行对比。

---

## 🔍 当前状态

### pwperf-js (TypeScript 版本)

**状态**: 🚧 **未开始** (Phase 4)

**目录结构**:
```
pwperf-js/src/web/
├── controllers/     # 空目录
├── database/        # 空目录
└── routes/          # 空目录
```

**package.json 依赖**:
- ❌ 没有 Web 框架 (Express/Fastify)
- ❌ 没有 WebSocket 库 (Socket.IO/ws)
- ❌ 没有数据库库 (SQLite/TypeORM)
- ❌ 没有前端构建工具

**实现进度**: **0%**

---

## ✅ pwperf (Python 版本) - 参考实现

### 架构概览

```
pwperf/web_console/
├── backend/                    # FastAPI 后端
│   ├── main.py                # 主应用入口
│   ├── database/              # SQLite 数据库
│   │   └── db_manager.py      # 数据库管理
│   ├── models/                # 数据模型
│   │   └── schemas.py         # Pydantic 模型
│   ├── utils/                 # 工具类
│   │   ├── metrics_calculator.py    # 指标计算
│   │   ├── test_engine.py           # 测试引擎模拟器
│   │   └── real_test_engine.py      # 真实测试引擎
│   └── websocket/             # WebSocket 管理
│       └── connection_manager.py
│
└── frontend/                   # React 前端
    ├── src/
    │   ├── App.tsx            # 主应用
    │   ├── components/        # UI 组件
    │   │   ├── Dashboard/     # 实时仪表盘
    │   │   ├── RealtimeChart/ # 实时图表
    │   │   ├── TestConfig/    # 测试配置
    │   │   └── TestHistory/   # 测试历史
    │   ├── hooks/             # 自定义 Hooks
    │   │   └── useWebSocket.ts
    │   └── types/             # TypeScript 类型
    └── package.json
```

### 技术栈

| 层级 | Python 版本 | 建议的 TypeScript 版本 |
|------|------------|----------------------|
| **后端框架** | FastAPI | Fastify / Express |
| **WebSocket** | FastAPI WebSocket | Socket.IO / ws |
| **数据库** | SQLite | better-sqlite3 / TypeORM |
| **前端框架** | React + Vite | React + Vite |
| **图表库** | Recharts | Recharts |
| **UI 组件** | Tailwind CSS | Tailwind CSS / Ant Design |
| **状态管理** | React Hooks | React Hooks / Zustand |

### 核心功能

#### 1. 后端 API (FastAPI)

**端点列表**:
```python
GET  /                          # 健康检查
GET  /api/tests/history         # 获取测试历史
GET  /api/tests/{id}/details    # 获取测试详情
GET  /api/tests/{id}/download   # 下载测试数据
POST /api/tests/start           # 启动测试
POST /api/tests/{id}/stop       # 停止测试
WS   /ws/{test_id}              # WebSocket 实时数据
```

**数据库表**:
```sql
-- 测试表
CREATE TABLE tests (
    id TEXT PRIMARY KEY,
    name TEXT,
    url TEXT,
    vusers INTEGER,
    duration INTEGER,
    status TEXT,
    start_time TEXT,
    end_time TEXT,
    config TEXT
);

-- 请求详情表
CREATE TABLE request_details (
    id INTEGER PRIMARY KEY,
    test_id TEXT,
    timestamp TEXT,
    worker_id INTEGER,
    status_code INTEGER,
    response_time REAL,
    ttfb REAL,
    fcp REAL,
    lcp REAL,
    -- ...
);
```

#### 2. WebSocket 实时通信

**消息类型**:
```typescript
// 客户端 → 服务端
{
  type: "start_test",
  data: {
    url: "https://example.com",
    vusers: 10,
    duration: 60
  }
}

// 服务端 → 客户端 (实时进度)
{
  type: "test_progress",
  data: {
    timestamp: 1699876543210,
    concurrent_users: 10,
    response_time: 245.5,
    tps: 8.5,
    success_rate: 0.98
  }
}

// 服务端 → 客户端 (测试完成)
{
  type: "test_completed",
  data: {
    testId: "test-001",
    status: "completed",
    final_metrics: { ... }
  }
}
```

#### 3. 前端界面

**主要组件**:

1. **Dashboard (仪表盘)**
   - 实时指标卡片 (并发数、响应时间、TPS、成功率)
   - 趋势箭头 (上升/下降)
   - 颜色编码 (绿色=好，红色=差)

2. **RealtimeChart (实时图表)**
   - 并发数图表 (折线图)
   - 响应时间图表 (折线图)
   - TPS 图表 (柱状图)
   - 基于 Recharts

3. **TestConfig (测试配置)**
   - 表单输入 (URL、并发数、持续时间等)
   - 快速启动按钮
   - 参数验证

4. **TestHistory (测试历史)**
   - 表格视图 (测试列表)
   - 图表视图 (性能对比)
   - 查看详情弹窗
   - 下载数据 (CSV/JSON)

**UI 特性**:
- ✅ 响应式设计
- ✅ 实时更新 (WebSocket)
- ✅ 状态指示器 (运行中/已完成)
- ✅ 交互式图表
- ✅ 数据导出

---

## 🎯 pwperf-js Web Console 实现建议

### 方案 1: 完整实现 (推荐)

**优点**:
- ✅ 功能完整，与 Python 版本对等
- ✅ 独立部署，适合生产环境
- ✅ 支持多用户、测试历史

**缺点**:
- ❌ 开发工作量大 (2-3 周)
- ❌ 需要额外依赖

**技术栈**:
```json
{
  "backend": {
    "framework": "Fastify",
    "websocket": "Socket.IO",
    "database": "better-sqlite3",
    "validation": "zod"
  },
  "frontend": {
    "framework": "React + Vite",
    "charts": "Recharts",
    "ui": "Tailwind CSS",
    "state": "Zustand"
  }
}
```

### 方案 2: 简化实现

**优点**:
- ✅ 快速实现 (1 周)
- ✅ 核心功能完整

**缺点**:
- ❌ 功能有限
- ❌ 不支持测试历史

**实现范围**:
- ✅ 实时监控 (WebSocket)
- ✅ 基本图表
- ❌ 测试历史
- ❌ 数据导出

### 方案 3: 复用 Python 版本

**优点**:
- ✅ 无需开发
- ✅ 功能完整

**缺点**:
- ❌ 需要同时运行 Python 和 Node.js
- ❌ 架构不统一

**实现方式**:
```bash
# 启动 Python Web Console
cd pwperf/web_console/backend
python main.py

# pwperf-js 通过 HTTP API 调用
```

---

## 📊 功能对比

| 功能 | pwperf (Python) | pwperf-js (建议) |
|------|----------------|-----------------|
| **实时监控** | ✅ WebSocket | ✅ Socket.IO |
| **测试历史** | ✅ SQLite | ✅ better-sqlite3 |
| **数据导出** | ✅ CSV/JSON | ✅ CSV/JSON |
| **图表可视化** | ✅ Recharts | ✅ Recharts |
| **多用户支持** | ✅ | ✅ |
| **测试控制** | ✅ 启动/停止 | ✅ 启动/停止 |
| **配置管理** | ✅ | ✅ |

---

## 🚀 实施计划

### Phase 4.1: 后端基础 (3-4 天)

- [ ] 安装依赖 (Fastify, Socket.IO, better-sqlite3)
- [ ] 创建 Fastify 应用
- [ ] 实现数据库管理器
- [ ] 实现 REST API 端点
- [ ] 实现 WebSocket 服务器

### Phase 4.2: 前端基础 (3-4 天)

- [ ] 创建 React + Vite 项目
- [ ] 实现 WebSocket Hook
- [ ] 实现实时仪表盘
- [ ] 实现实时图表
- [ ] 实现测试配置表单

### Phase 4.3: 高级功能 (3-4 天)

- [ ] 实现测试历史
- [ ] 实现数据导出
- [ ] 实现测试控制 (启动/停止)
- [ ] 优化 UI/UX
- [ ] 添加错误处理

### Phase 4.4: 测试和文档 (2-3 天)

- [ ] 单元测试
- [ ] 集成测试
- [ ] 用户文档
- [ ] API 文档
- [ ] 部署指南

**总计**: 11-15 天

---

## 💡 建议

### 优先级 1: 核心功能

1. **实时监控**: 最重要，用户最需要
2. **基本图表**: 可视化性能数据
3. **测试控制**: 启动/停止测试

### 优先级 2: 增强功能

4. **测试历史**: 查看过去的测试
5. **数据导出**: CSV/JSON 下载

### 优先级 3: 高级功能

6. **多用户支持**: 并发测试
7. **高级配置**: 自定义脚本、认证等

---

## 📚 参考资源

### Python 版本代码

- `pwperf/web_console/backend/main.py` - 后端主应用
- `pwperf/web_console/frontend/src/App.tsx` - 前端主应用
- `pwperf/web_console/backend/utils/real_test_engine.py` - 测试引擎集成

### 设计文档

- `docs/design_v2/03_TUI与Web_Console设计.md` - Web Console 设计规范

### 技术文档

- [Fastify 文档](https://www.fastify.io/)
- [Socket.IO 文档](https://socket.io/)
- [Recharts 文档](https://recharts.org/)
- [better-sqlite3 文档](https://github.com/WiseLibs/better-sqlite3)

---

**文档版本**: V1.0  
**创建日期**: 2025-11-12  
**状态**: 分析完成，等待实施决策

