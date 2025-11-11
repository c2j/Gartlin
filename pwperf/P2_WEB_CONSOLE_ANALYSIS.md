# Pwperf P2 Web 控制台功能分析

## 📋 目录

- [需求分析](#需求分析)
- [技术架构](#技术架构)
- [前端方案](#前端方案)
- [后端方案](#后端方案)
- [实时通信方案](#实时通信方案)
- [数据存储方案](#数据存储方案)
- [实施难度评估](#实施难度评估)
- [开发优先级](#开发优先级)
- [详细实现步骤](#详细实现步骤)
- [技术风险](#技术风险)
- [成本估算](#成本估算)

---

## 🎯 需求分析

### 核心功能

1. **测试配置界面**
   - 参数表单：URL、VU 数、时长、采样间隔等
   - 一键启动测试
   - 预设配置模板

2. **实时监控**
   - 核心性能指标：实时折线图
     - **并发数随时间变化**：展示 VU 数、活跃连接数
     - **响应时间随时间变化**：P50/P90/P95 响应时间曲线
     - **TPS 随时间变化**：每秒事务数（采样次数/秒）
   - **传统性能指标**：实时折线图 P90 FCP/LCP/TTI
   - 动态数据更新（WebSocket）
   - 性能指标滚动展示

3. **运行控制**
   - 实时状态显示
   - "一键 Kill"中止按钮
   - 暂停/恢复（可选）

4. **历史报告**
   - 测试历史记录
   - 报告查看和下载
   - 对比分析（可选）

5. **实时仪表盘**
   - 关键指标卡片显示
   - 当前并发数、平均响应时间、TPS
   - 性能趋势热力图（可选）

---

## 🏗️ 技术架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        Web 前端                            │
│  ┌──────────────┐    ┌────────────────────────────┐   │
│  │ 参数配置面板 │    │     实时性能指标监控      │   │
│  └──────────────┘    │  ┌────────────────────┐   │   │
│       ↓             │  │  并发数变化曲线    │   │   │
│                     │  └────────────────────┘   │   │
│  ┌──────────────┐    │  ┌────────────────────┐   │   │
│  │ 运行控制面板 │◄───┼──┤  响应时间变化曲线 │   │   │
│  └──────────────┘    │  └────────────────────┘   │   │
│       ↑             │  ┌────────────────────┐   │   │
│                     └──┤   TPS 变化曲线     │   │   │
│  ┌──────────────┐    │  └────────────────────┘   │   │
│  │ 测试历史查看 │◄───┼──┤ 核心指标仪表盘    │   │   │
│  └──────────────┘    │  └────────────────────┘   │   │
│                     └────────────────────────────┘   │
└────────────────────────┬──────────────────────────────┘
                         │
┌────────────────────────┴──────────────────────────────┐
│              REST API + WebSocket                    │
│                                                       │
│  ┌────────────────────────────────────────────────┐ │
│  │        WebSocket 实时数据推送                   │ │
│  │  - 并发数统计                                 │ │
│  │  - 响应时间计算                               │ │
│  │  - TPS 计算                                   │ │
│  │  - P90/P95/P99 指标                           │ │
│  └────────────────────────────────────────────────┘ │
└────────────────────────┬──────────────────────────────┘
                         │
┌────────────────────────┴──────────────────────────────┐
│                 后端服务                             │
│  ┌─────────┐  ┌─────────┐  ┌────────────────┐   │
│  │   API   │  │ 任务调度 │  │ 实时数据收集  │   │
│  │ 服务    │  │   器    │  │    模块       │   │
│  └─────────┘  └─────────┘  └────────────────┘   │
│                                                     │
│  ┌────────────────────────────────────────────┐   │
│  │          性能指标计算引擎                 │   │
│  │  - 滑动窗口统计 (1s, 5s, 15s)            │   │
│  │  - 并发连接实时监控                       │   │
│  │  - TPS 吞吐量计算                         │   │
│  │  - 响应时间百分位数                       │   │
│  └────────────────────────────────────────────┘   │
└────────────────────────┬──────────────────────────────┘
                         │
              ┌──────────────────────────┐
              │       测试引擎           │
              │     (多进程/多线程)      │
              │                          │
              │  - 采样数据实时采集       │
              │  - 性能指标实时计算       │
              └──────────────────────────┘
```

---

## 🎨 前端方案

### 技术选型

#### 方案 1：React + TypeScript + Recharts (推荐)
```typescript
// 优点
- 成熟生态，组件丰富
- 实时图表库 Recharts 或 Chart.js
- TypeScript 支持好
- 状态管理简单

// 缺点
- 依赖较重（需要构建工具）
- 学习曲线中等
```

#### 方案 2：Vue 3 + Vite + ECharts
```typescript
// 优点
- 语法简单，上手快
- ECharts 图表功能强大
- 开发体验好

// 缺点
- 生态系统不如 React 丰富
```

#### 方案 3：原生 HTML + Web Components + Chart.js
```typescript
// 优点
- 轻量级，无框架依赖
- 部署简单
- 学习成本低

// 缺点
- 开发效率低
- 代码复用性差
- 状态管理麻烦
```

### 推荐选择：**React + TypeScript + Recharts**

**理由：**
- ✅ 生态成熟，组件丰富
- ✅ 实时图表库支持好
- ✅ 适合复杂前端应用
- ✅ 长期维护性好

### 前端目录结构

```
frontend/
├── public/
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── components/          # 组件
│   │   ├── ConfigForm/      # 配置表单
│   │   ├── RealtimeChart/   # 实时图表
│   │   │   ├── ConcurrentChart.tsx     # 并发数图表
│   │   │   ├── ResponseTimeChart.tsx   # 响应时间图表
│   │   │   ├── TPSChart.tsx            # TPS 图表
│   │   │   └── MetricCards.tsx         # 指标卡片
│   │   ├── Dashboard/       # 实时仪表盘
│   │   │   ├── RealtimeMetrics.tsx     # 实时指标展示
│   │   │   ├── MetricCard.tsx          # 单个指标卡片
│   │   │   └── MetricTrend.tsx         # 趋势箭头
│   │   ├── ControlPanel/    # 控制面板
│   │   └── TestHistory/     # 测试历史
│   ├── hooks/               # 自定义 Hooks
│   │   ├── useWebSocket.ts  # WebSocket 连接
│   │   ├── usePerformanceData.ts  # 性能数据管理
│   │   └── useMetricsCalculation.ts  # 指标计算
│   ├── api/                 # API 调用
│   │   ├── client.ts        # HTTP 客户端
│   │   └── websocket.ts     # WebSocket 客户端
│   ├── types/               # TypeScript 类型定义
│   │   ├── metrics.ts       # 指标类型定义
│   │   └── index.ts
│   ├── utils/               # 工具函数
│   │   ├── metrics.ts       # 指标计算工具
│   │   └── formatters.ts    # 数据格式化
│   ├── App.tsx              # 主应用
│   └── main.tsx             # 入口文件
├── package.json
├── vite.config.ts
└── tsconfig.json
```

### 实时仪表盘设计

#### 界面布局

```
┌─────────────────────────────────────────────────────────────┐
│  Pwperf 实时性能测试控制台                                  │
├─────────────────────────────────────────────────────────────┤
│  [配置面板]              [实时指标仪表盘]                    │
│  ┌─────────────┐         ┌──────────┬──────┬──────┐      │
│  │ URL: [___]  │         │  并发数  │响应时│ TPS  │      │
│  │ VU: [___]   │         │    15    │ 422ms│ 7.5  │      │
│  │ 时长:[___]s │         │    ↑2    │  ↑15 │  ↑0.5│      │
│  │             │         └──────────┴──────┴──────┘      │
│  │ [启动测试]  │         [趋势箭头] (↑↗↓↘)                │
│  │ [停止测试]  │         ┌──────────────────────────┐     │
│  └─────────────┘         │       实时图表区域       │     │
│                           │  ┌────────────────────┐ │     │
│  [状态栏]                 │  │   并发数变化       │ │     │
│  状态: 运行中 │ 已运行: 00:45 │  │    ┌─\ ┌─\      │ │     │
│  进度: ████████░░ 75%     │  │    └─/ └─/      │ │     │
│                           │  └────────────────────┘ │     │
│                           │  ┌────────────────────┐ │     │
│                           │  │ 响应时间 P90       │ │     │
│                           │  │ ┌─\ ┌─\ ┌─\     │ │     │
│                           │  │ └─/ └─/ └─/     │ │     │
│                           │  └────────────────────┘ │     │
│                           │  ┌────────────────────┐ │     │
│                           │  │   TPS 变化         │ │     │
│                           │  │  ┌─\ ┌─\ ┌─\    │ │     │
│                           │  │  └─/ └─/ └─/    │ │     │
│                           │  └────────────────────┘ │     │
│                           └──────────────────────────┘     │
├─────────────────────────────────────────────────────────────┤
│  [历史记录] [导出报告] [设置]                               │
└─────────────────────────────────────────────────────────────┘
```

#### 核心指标定义

```typescript
// 1. 并发数指标
interface ConcurrentMetrics {
  currentVU: number;        // 当前 VU 数
  activeConnections: number; // 活跃连接数
  maxVU: number;            // 最大 VU 数
  trend: 'up' | 'down' | 'stable'; // 趋势
}

// 2. 响应时间指标
interface ResponseTimeMetrics {
  p50: number;              // P50 响应时间 (ms)
  p90: number;              // P90 响应时间 (ms)
  p95: number;              // P95 响应时间 (ms)
  p99: number;              // P99 响应时间 (ms)
  avg: number;              // 平均响应时间 (ms)
  min: number;              // 最小响应时间 (ms)
  max: number;              // 最大响应时间 (ms)
  trend: 'up' | 'down' | 'stable';
}

// 3. TPS 指标
interface TPSMetrics {
  current: number;          // 当前 TPS (样本/秒)
  avg: number;              // 平均 TPS
  peak: number;             // 峰值 TPS
  trend: 'up' | 'down' | 'stable';
}

// 4. 完整的实时数据
interface RealtimeData {
  timestamp: number;
  elapsed: number;          // 已运行时间 (秒)
  concurrent: ConcurrentMetrics;
  responseTime: ResponseTimeMetrics;
  tps: TPSMetrics;
  // 传统性能指标
  fcp?: number;
  lcp?: number;
  tti?: number;
}
```

#### 前端组件实现

```typescript
// MetricCard.tsx - 单个指标卡片
import React from 'react';
import { ArrowUpIcon, ArrowDownIcon } from '@heroicons/react/24/outline';

interface MetricCardProps {
  title: string;
  value: number | string;
  unit: string;
  trend?: 'up' | 'down' | 'stable';
  icon?: React.ReactNode;
  color?: 'green' | 'blue' | 'purple' | 'orange';
}

export function MetricCard({ title, value, unit, trend, icon, color }: MetricCardProps) {
  const colorClasses = {
    green: 'border-green-500 bg-green-50',
    blue: 'border-blue-500 bg-blue-50',
    purple: 'border-purple-500 bg-purple-50',
    orange: 'border-orange-500 bg-orange-50'
  };

  const trendIcon = {
    up: <ArrowUpIcon className="w-4 h-4 text-red-500" />,
    down: <ArrowDownIcon className="w-4 h-4 text-green-500" />,
    stable: <div className="w-4 h-4" />
  };

  return (
    <div className={`border-l-4 ${colorClasses[color]} p-4 rounded-lg`}>
      <div className="flex items-center justify-between">
        <div className="text-sm text-gray-600">{title}</div>
        {icon}
      </div>
      <div className="mt-2 flex items-baseline">
        <div className="text-3xl font-bold text-gray-900">{value}</div>
        <div className="ml-2 text-sm text-gray-600">{unit}</div>
        {trend && (
          <div className="ml-2">
            {trendIcon[trend]}
          </div>
        )}
      </div>
    </div>
  );
}

// RealtimeMetrics.tsx - 实时指标仪表盘
import React from 'react';
import { MetricCard } from './MetricCard';
import { RealtimeData } from '../types/metrics';

interface RealtimeMetricsProps {
  data: RealtimeData;
}

export function RealtimeMetrics({ data }: RealtimeMetricsProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <MetricCard
        title="并发用户"
        value={data.concurrent.currentVU}
        unit="个"
        trend={data.concurrent.trend}
        color="blue"
      />
      <MetricCard
        title="P90 响应时间"
        value={data.responseTime.p90.toFixed(2)}
        unit="ms"
        trend={data.responseTime.trend}
        color="green"
      />
      <MetricCard
        title="TPS"
        value={data.tps.current.toFixed(2)}
        unit="样本/秒"
        trend={data.tps.trend}
        color="purple"
      />
    </div>
  );
}
```

---

## ⚙️ 后端方案

### 技术选型

#### 方案 1：FastAPI (推荐)
```python
# 优点
- Python 技术栈与 P0 一致
- 自动生成 API 文档
- WebSocket 支持好
- 性能优秀
- 与现有代码复用度高

# 依赖
pip install fastapi uvicorn websockets
```

#### 方案 2：Flask + SocketIO
```python
# 优点
- 简单易用
- SocketIO 集成方便

# 缺点
- 需要额外配置
- 异步支持不如 FastAPI
```

#### 方案 3：Node.js + Express
```javascript
// 优点
- 前端开发统一语言
- WebSocket 生态丰富

// 缺点
- 增加技术栈复杂度
- 与现有 Python 代码不统一
```

### 推荐选择：**FastAPI**

**理由：**
- ✅ 与 P0 使用同一技术栈（Python）
- ✅ 开发效率高
- ✅ WebSocket 原生支持
- ✅ 自动生成 API 文档

---

## 🔄 实时通信方案

### WebSocket 通信设计

#### 消息格式

```typescript
// 客户端 → 服务端
interface ClientMessage {
  type: 'start_test' | 'stop_test' | 'get_status';
  data: any;
}

// 服务端 → 客户端
interface ServerMessage {
  type: 'test_started' | 'test_progress' | 'test_completed' | 'test_stopped' | 'error';
  data: any;
  timestamp: number;
}
```

#### 具体消息类型

```typescript
// 1. 测试启动
{
  type: 'test_started',
  data: {
    testId: 'test_20241103_001',
    status: 'running',
    startTime: '2024-11-03T22:00:00Z'
  }
}

// 2. 实时数据推送
{
  type: 'test_progress',
  data: {
    testId: 'test_20241103_001',
    elapsed: 30,  // 已运行秒数
    total: 300,   // 总时长秒数

    // 新的核心性能指标
    concurrentMetrics: {
      currentVU: 15,           // 当前 VU 数
      activeConnections: 15,   // 活跃连接数
      maxVU: 20,               // 最大 VU 数
      trend: 'up'              // 趋势
    },

    responseTimeMetrics: {
      p50: 380,                // P50 响应时间 (ms)
      p90: 597,                // P90 响应时间 (ms)
      p95: 680,                // P95 响应时间 (ms)
      p99: 750,                // P99 响应时间 (ms)
      avg: 450,                // 平均响应时间 (ms)
      min: 320,                // 最小响应时间 (ms)
      max: 1200,               // 最大响应时间 (ms)
      trend: 'up'
    },

    tpsMetrics: {
      current: 7.5,            // 当前 TPS (样本/秒)
      avg: 6.8,                // 平均 TPS
      peak: 9.2,               // 峰值 TPS
      trend: 'up'
    },

    // 传统性能指标（可选）
    webVitals: {
      fcp: 422,
      lcp: 422,
      tti: 1422,
      domContentLoaded: 404,
      load: 405
    }
  }
}

// 3. 测试完成
{
  type: 'test_completed',
  data: {
    testId: 'test_20241103_001',
    status: 'completed',
    summary: { ... }  // 完整测试结果
  }
}
```

### 实时指标计算引擎

#### 核心算法设计

```python
# metrics_calculator.py
import time
from collections import deque
from statistics import mean, median, p50, p90, p95
from typing import Dict, List, Optional

class RealtimeMetricsCalculator:
    """实时性能指标计算器"""

    def __init__(self, window_size: int = 100):
        """
        Args:
            window_size: 滑动窗口大小（最近 N 个样本）
        """
        self.window_size = window_size
        self.response_times = deque(maxlen=window_size)  # 响应时间缓存
        self.sample_times = deque(maxlen=window_size)     # 采样时间戳缓存
        self.samples = []  # 所有样本

    def add_sample(self, sample: dict):
        """添加新样本"""
        self.samples.append(sample)

        # 提取响应时间（使用 load 事件作为响应时间）
        response_time = sample.get('load', 0)
        if response_time > 0:
            self.response_times.append(response_time)
            self.sample_times.append(sample.get('timestamp', time.time()))

    def calculate_concurrent_metrics(self, config_vusers: int) -> dict:
        """计算并发数指标"""
        current_vu = config_vusers  # 当前 VU 数 = 配置的 VU 数
        active_connections = len([s for s in self.samples if s.get('success', False)])

        # 计算趋势（与之前 10 秒平均对比）
        recent_samples = [s for s in self.samples[-10:] if s.get('success', False)]
        if len(recent_samples) >= 10:
            trend = 'stable'
        else:
            trend = 'up' if active_connections > 0 else 'down'

        return {
            'currentVU': current_vu,
            'activeConnections': active_connections,
            'maxVU': current_vu,
            'trend': trend
        }

    def calculate_response_time_metrics(self) -> dict:
        """计算响应时间指标"""
        if not self.response_times:
            return {
                'p50': 0, 'p90': 0, 'p95': 0, 'p99': 0,
                'avg': 0, 'min': 0, 'max': 0,
                'trend': 'stable'
            }

        response_times = list(self.response_times)

        # 计算百分位数
        sorted_times = sorted(response_times)
        n = len(sorted_times)

        p50_val = sorted_times[int(n * 0.5)]
        p90_val = sorted_times[int(n * 0.9)]
        p95_val = sorted_times[int(n * 0.95)]
        p99_val = sorted_times[int(n * 0.99)]

        # 计算趋势（与之前 20 秒平均对比）
        recent_times = response_times[-20:] if len(response_times) >= 20 else response_times
        if len(response_times) >= 40:
            prev_avg = mean(response_times[-40:-20])
            curr_avg = mean(recent_times)
            diff_pct = (curr_avg - prev_avg) / prev_avg * 100

            if diff_pct > 5:
                trend = 'up'
            elif diff_pct < -5:
                trend = 'down'
            else:
                trend = 'stable'
        else:
            trend = 'stable'

        return {
            'p50': p50_val,
            'p90': p90_val,
            'p95': p95_val,
            'p99': p99_val,
            'avg': mean(response_times),
            'min': min(response_times),
            'max': max(response_times),
            'trend': trend
        }

    def calculate_tps_metrics(self, elapsed_seconds: int) -> dict:
        """计算 TPS (Transactions Per Second) 指标"""
        if elapsed_seconds <= 0:
            return {
                'current': 0,
                'avg': 0,
                'peak': 0,
                'trend': 'stable'
            }

        # 当前 TPS = 最近 1 秒的样本数
        current_samples = len([s for s in self.samples if s.get('success', False)])
        current_tps = current_samples / elapsed_seconds

        # 平均 TPS = 总样本数 / 总时间
        total_samples = len([s for s in self.samples if s.get('success', False)])
        avg_tps = total_samples / elapsed_seconds if elapsed_seconds > 0 else 0

        # 峰值 TPS（滑动窗口 10 秒）
        peak_tps = 0
        if elapsed_seconds >= 10:
            # 简化为：峰值 = (总样本数 / 已运行秒数)
            peak_tps = max(current_tps, avg_tps)
        else:
            peak_tps = current_tps

        # 计算趋势
        if elapsed_seconds >= 20:
            prev_samples = len(self.samples[-40:-20]) if len(self.samples) >= 40 else 0
            prev_tps = prev_samples / 10 if elapsed_seconds >= 10 else prev_samples
            curr_samples = len(self.samples[-20:-10])
            curr_tps = curr_samples / 10

            diff_pct = (curr_tps - prev_tps) / prev_tps * 100 if prev_tps > 0 else 0

            if diff_pct > 5:
                trend = 'up'
            elif diff_pct < -5:
                trend = 'down'
            else:
                trend = 'stable'
        else:
            trend = 'stable'

        return {
            'current': current_tps,
            'avg': avg_tps,
            'peak': peak_tps,
            'trend': trend
        }

    def get_realtime_data(self, test_id: str, config: dict) -> dict:
        """获取所有实时数据"""
        elapsed_seconds = self.samples[-1].get('timestamp', time.time()) - self.samples[0].get('timestamp', time.time())

        return {
            'testId': test_id,
            'timestamp': time.time(),
            'elapsed': elapsed_seconds,
            'total': config.get('duration', 0),
            'concurrentMetrics': self.calculate_concurrent_metrics(config.get('vusers', 0)),
            'responseTimeMetrics': self.calculate_response_time_metrics(),
            'tpsMetrics': self.calculate_tps_metrics(elapsed_seconds)
        }

# 使用示例
calculator = RealtimeMetricsCalculator(window_size=200)

# 每次采集到新样本时
calculator.add_sample({
    'timestamp': time.time(),
    'success': True,
    'load': 450,  # 响应时间 (ms)
    'fcp': 422,
    'lcp': 422,
    'tti': 1422
})

# 获取实时数据（每 1 秒推送一次）
realtime_data = calculator.get_realtime_data(
    test_id='test_001',
    config={'vusers': 20, 'duration': 300}
)
```

### WebSocket 实现

```python
# FastAPI WebSocket 端点
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List
from metrics_calculator import RealtimeMetricsCalculator

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)

    async def send_personal_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)

    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            await connection.send_json(message)

manager = ConnectionManager()

@app.websocket("/ws/{test_id}")
async def websocket_endpoint(websocket: WebSocket, test_id: str):
    await manager.connect(websocket, test_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            await handle_client_message(test_id, message)
    except WebSocketDisconnect:
        manager.disconnect(test_id)
```

---

## 💾 数据存储方案

### 方案对比

| 方案 | 复杂度 | 性能 | 持久化 | 实时查询 | 推荐度 |
|------|--------|------|--------|----------|--------|
| **内存缓存** | 低 | 高 | ❌ 否 | ✅ 强 | ⭐⭐⭐ |
| **SQLite** | 中 | 中 | ✅ 是 | ✅ 中 | ⭐⭐⭐⭐⭐ |
| **Redis** | 高 | 最高 | ✅ 是 | ✅ 强 | ⭐⭐⭐ |
| **PostgreSQL** | 高 | 高 | ✅ 是 | ✅ 中 | ⭐⭐⭐ |

### 推荐：SQLite + 内存缓存

**混合方案：**
- ✅ **内存缓存**：实时数据存储，查询速度极快
- ✅ **SQLite**：持久化存储历史测试记录
- ✅ **简单部署**：无需额外依赖

**数据表设计：**

```sql
-- 测试记录表
CREATE TABLE tests (
    id TEXT PRIMARY KEY,
    name TEXT,
    url TEXT NOT NULL,
    vusers INTEGER NOT NULL,
    duration INTEGER NOT NULL,
    sampling_interval INTEGER NOT NULL,
    status TEXT NOT NULL,  -- running, completed, failed, stopped
    start_time DATETIME NOT NULL,
    end_time DATETIME,
    summary TEXT  -- JSON 格式存储完整结果
);

-- 实时数据表（用于历史查询和趋势分析）
CREATE TABLE samples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id TEXT NOT NULL,
    timestamp DATETIME NOT NULL,
    worker_id INTEGER NOT NULL,
    fcp REAL,
    lcp REAL,
    tti REAL,
    dom_content_loaded REAL,
    load REAL,
    js_heap REAL,
    FOREIGN KEY (test_id) REFERENCES tests (id)
);

-- 实时指标聚合表（每 5 秒存储一次聚合数据）
CREATE TABLE realtime_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id TEXT NOT NULL,
    metric_time DATETIME NOT NULL,  -- 指标时间点（每 5 秒）
    elapsed_seconds INTEGER NOT NULL,  -- 测试已运行秒数

    -- 并发指标
    concurrent_current_vu INTEGER,
    concurrent_active_connections INTEGER,
    concurrent_max_vu INTEGER,

    -- 响应时间指标 (ms)
    response_p50 REAL,
    response_p90 REAL,
    response_p95 REAL,
    response_p99 REAL,
    response_avg REAL,
    response_min REAL,
    response_max REAL,

    -- TPS 指标
    tps_current REAL,
    tps_avg REAL,
    tps_peak REAL,

    FOREIGN KEY (test_id) REFERENCES tests (id)
);

-- 创建索引提高查询性能
CREATE INDEX idx_samples_test_id ON samples(test_id);
CREATE INDEX idx_realtime_metrics_test_id ON realtime_metrics(test_id);
CREATE INDEX idx_realtime_metrics_time ON realtime_metrics(metric_time);
```
```

**实现示例：**

```python
import sqlite3
import json
from datetime import datetime
from typing import Optional

class TestDB:
    def __init__(self, db_path: str = "pwperf.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tests (
                id TEXT PRIMARY KEY,
                name TEXT,
                url TEXT NOT NULL,
                vusers INTEGER NOT NULL,
                duration INTEGER NOT NULL,
                sampling_interval INTEGER NOT NULL,
                status TEXT NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME,
                summary TEXT
            )
        """)
        conn.commit()
        conn.close()

    def create_test(self, test_id: str, config: dict) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tests (id, name, url, vusers, duration, sampling_interval, status, start_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            config.get('name'),
            config['url'],
            config['vusers'],
            config['duration'],
            config['sampling_interval'],
            'running',
            datetime.now()
        ))
        conn.commit()
        conn.close()

    def update_test_status(self, test_id: str, status: str, summary: Optional[dict] = None) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if summary:
            cursor.execute("""
                UPDATE tests SET status = ?, end_time = ?, summary = ?
                WHERE id = ?
            """, (status, datetime.now(), json.dumps(summary), test_id))
        else:
            cursor.execute("""
                UPDATE tests SET status = ? WHERE id = ?
            """, (status, test_id))
        conn.commit()
        conn.close()

    def get_test_history(self, limit: int = 50) -> list:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, url, vusers, duration, status, start_time, end_time, summary
            FROM tests ORDER BY start_time DESC LIMIT ?
        """, (limit,))
        tests = []
        for row in cursor.fetchall():
            test = {
                'id': row[0],
                'name': row[1],
                'url': row[2],
                'vusers': row[3],
                'duration': row[4],
                'status': row[5],
                'start_time': row[6],
                'end_time': row[7],
                'summary': json.loads(row[8]) if row[8] else None
            }
            tests.append(test)
        conn.close()
        return tests
```

---

## 💪 实施难度评估

### 模块复杂度

| 模块 | 难度 | 工期 | 依赖 |
|------|------|------|------|
| **WebSocket 通信** | ⭐⭐⭐ | 2-3 天 | WebSocket 协议 |
| **实时指标计算引擎** | ⭐⭐⭐⭐⭐ | 5-7 天 | 统计计算、滑动窗口 |
| **并发数监控** | ⭐⭐⭐ | 2-3 天 | 活动连接跟踪 |
| **响应时间统计** | ⭐⭐⭐ | 3-4 天 | 百分位计算 |
| **TPS 计算** | ⭐⭐⭐ | 2-3 天 | 滑动窗口算法 |
| **前端实时图表** | ⭐⭐⭐ | 3-4 天 | React/图表库 |
| **指标仪表盘** | ⭐⭐ | 2-3 天 | 卡片组件、趋势箭头 |
| **测试配置界面** | ⭐⭐ | 1-2 天 | 表单组件 |
| **历史记录功能** | ⭐⭐⭐ | 2-3 天 | SQLite 数据库 |
| **任务管理** | ⭐⭐⭐⭐ | 3-5 天 | 进程管理 |
| **整体集成** | ⭐⭐⭐⭐ | 4-6 天 | 全栈协调 |

**总工期：3-4 周（1-2 人开发）**

---

## 📊 开发优先级

### Phase 1：基础功能 (P2.1)
**优先级：最高**
1. ✅ WebSocket 通信基础
2. ✅ 测试配置界面
3. ✅ 实时指标计算引擎（并发数、响应时间、TPS）
4. ✅ 指标仪表盘（卡片式展示）
5. ✅ 测试启动/停止控制

### Phase 2：增强功能 (P2.2)
**优先级：高**
1. ✅ 实时图表展示（并发数、响应时间、TPS 趋势线）
2. ✅ 趋势箭头（上升/下降/稳定）
3. ✅ 历史记录功能
4. ✅ 实时数据持久化

### Phase 3：高级功能 (P2.3)
**优先级：中等**
1. ✅ 多测试并行管理
2. ✅ 测试对比分析
3. ✅ 报告导出功能
4. ✅ 性能预算检查（可选）

---

## 🛠️ 详细实现步骤

### Step 1：后端基础框架 (3 天)

#### 1.1 安装依赖

```bash
pip install fastapi uvicorn websockets aiofiles python-multipart
```

#### 1.2 创建项目结构

```
backend/
├── main.py              # FastAPI 应用入口
├── websocket_manager.py # WebSocket 连接管理
├── api/
│   ├── tests.py         # 测试相关 API
│   └── history.py       # 历史记录 API
├── database/
│   └── __init__.py
├── models/
│   └── __init__.py
└── utils/
    └── __init__.py
```

#### 1.3 FastAPI 应用入口

```python
# main.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI(title="Pwperf Web Console")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def get():
    return {"status": "running", "service": "pwperf-web-console"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Step 2：WebSocket 实现 (2 天)

```python
# websocket_manager.py
from fastapi import WebSocket
from typing import Dict, List
import json
import asyncio

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, test_id: str):
        await websocket.accept()
        if test_id not in self.active_connections:
            self.active_connections[test_id] = []
        self.active_connections[test_id].append(websocket)

    def disconnect(self, websocket: WebSocket, test_id: str):
        if test_id in self.active_connections:
            self.active_connections[test_id].remove(websocket)

    async def send_to_test(self, test_id: str, message: dict):
        if test_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[test_id]:
                try:
                    await connection.send_json(message)
                except:
                    disconnected.append(connection)
            # 清理断开的连接
            for conn in disconnected:
                self.disconnect(conn, test_id)

manager = ConnectionManager()

@app.websocket("/ws/{test_id}")
async def websocket_endpoint(websocket: WebSocket, test_id: str):
    await manager.connect(websocket, test_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            # 处理客户端消息
            await handle_client_message(test_id, message)
    except WebSocketDisconnect:
        manager.disconnect(websocket, test_id)
```

### Step 3：测试任务管理 (3 天)

```python
# task_manager.py
import asyncio
from typing import Dict, Callable
from concurrent.futures import ProcessPoolExecutor
import multiprocessing

class TaskManager:
    def __init__(self):
        self.running_tasks: Dict[str, dict] = {}
        self.task_processes: Dict[str, asyncio.Task] = {}

    async def start_test(self, test_id: str, config: dict):
        """启动测试任务"""
        # 创建测试记录
        self.running_tasks[test_id] = {
            'status': 'running',
            'config': config,
            'start_time': time.time(),
            'progress': 0
        }

        # 在后台运行测试
        task = asyncio.create_task(self._run_test_async(test_id, config))
        self.task_processes[test_id] = task

        return True

    async def _run_test_async(self, test_id: str, config: dict):
        """异步运行测试"""
        try:
            # 导入测试引擎
            from pwperf.runner import PerformanceRunner
            from pwperf.websocket_manager import manager

            # 创建测试实例
            runner = PerformanceRunner(
                url=config['url'],
                vusers=config['vusers'],
                duration=config['duration'],
                sampling_interval=config['sampling_interval']
            )

            # 运行测试
            result = runner.run()

            # 通知前端测试完成
            await manager.send_to_test(test_id, {
                'type': 'test_completed',
                'data': result
            })

        except Exception as e:
            await manager.send_to_test(test_id, {
                'type': 'error',
                'data': {'message': str(e)}
            })
        finally:
            self.running_tasks[test_id]['status'] = 'completed'
            self.task_processes.pop(test_id, None)

    def stop_test(self, test_id: str):
        """停止测试"""
        if test_id in self.task_processes:
            self.task_processes[test_id].cancel()
            self.running_tasks[test_id]['status'] = 'stopped'
            return True
        return False
```

### Step 4：前端实现 (5 天)

```typescript
// src/hooks/useWebSocket.ts
import { useEffect, useRef, useState } from 'react';

interface UseWebSocketOptions {
  onMessage?: (data: any) => void;
  onOpen?: () => void;
  onClose?: () => void;
  onError?: (error: any) => void;
}

export function useWebSocket(url: string, options: UseWebSocketOptions = {}) {
  const [status, setStatus] = useState<'connecting' | 'open' | 'closed'>('closed');
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    ws.current = new WebSocket(url);

    ws.current.onopen = () => {
      setStatus('open');
      options.onOpen?.();
    };

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      options.onMessage?.(data);
    };

    ws.current.onclose = () => {
      setStatus('closed');
      options.onClose?.();
    };

    ws.current.onerror = (error) => {
      options.onError?.(error);
    };

    return () => {
      ws.current?.close();
    };
  }, [url]);

  const sendMessage = (message: any) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(message));
    }
  };

  return { status, sendMessage };
}
```

```typescript
// src/components/RealtimeChart.tsx
import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface DataPoint {
  timestamp: number;
  fcp_p90: number;
  lcp_p90: number;
  tti_p90: number;
}

interface RealtimeChartProps {
  data: DataPoint[];
}

export function RealtimeChart({ data }: RealtimeChartProps) {
  return (
    <ResponsiveContainer width="100%" height={400}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis
          dataKey="timestamp"
          tickFormatter={(value) => `${Math.floor(value / 60)}:${(value % 60).toString().padStart(2, '0')}`}
        />
        <YAxis label={{ value: 'Time (ms)', angle: -90, position: 'insideLeft' }} />
        <Tooltip
          formatter={(value: number) => [`${value.toFixed(2)} ms`, '']}
          labelFormatter={(label) => `Time: ${label}s`}
        />
        <Legend />
        <Line type="monotone" dataKey="fcp_p90" stroke="#8884d8" name="FCP P90" dot={false} />
        <Line type="monotone" dataKey="lcp_p90" stroke="#82ca9d" name="LCP P90" dot={false} />
        <Line type="monotone" dataKey="tti_p90" stroke="#ff7300" name="TTI P90" dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}
```

### Step 5：集成测试 (2 天)

---

## ⚠️ 技术风险

### 高风险项

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| **实时数据延迟** | 影响用户体验 | 使用 WebSocket + 批量推送 |
| **浏览器内存泄漏** | 图表数据累积 | 数据点限制 + 虚拟滚动 |
| **并发连接过多** | 服务器性能问题 | 连接池 + 限制最大连接数 |

### 中风险项

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| **WebSocket 断线重连** | 数据丢失 | 自动重连机制 |
| **测试进程异常** | 任务卡死 | 进程监控 + 超时机制 |

---

## 💰 成本估算

### 开发成本

| 阶段 | 时间 | 人力 | 说明 |
|------|------|------|------|
| **设计阶段** | 1-2 天 | 1 人 | 架构设计 + API 设计 |
| **后端开发** | 7-10 天 | 1 人 | WebSocket + API + 任务管理 |
| **前端开发** | 8-12 天 | 1 人 | React 界面 + 图表 |
| **测试联调** | 3-5 天 | 1 人 | 端到端测试 |
| **总计** | **19-29 天** | **1 人** | **约 3-4 周** |

### 基础设施成本

| 项目 | 成本 | 说明 |
|------|------|------|
| **服务器** | $10-50/月 | 取决于并发数 |
| **数据库** | $0-20/月 | SQLite 免费，托管版付费 |
| **总计** | **$10-70/月** | **低运营成本** |

---

## ✅ 总结

### P2 Web 控制台功能 **技术可行**，建议实施。

**主要优势：**
- ✅ 技术栈成熟（FastAPI + React）
- ✅ 实时通信方案清晰（WebSocket）
- ✅ 开发周期合理（3-4 周）
- ✅ 维护成本低

**关键挑战：**
- ⚠️ 实时数据同步需要精细设计
- ⚠️ 前端图表性能优化
- ⚠️ 多任务并发管理

### 实施建议

1. **Phase 1 先上线** - 基础功能即可满足核心需求
2. **迭代优化** - 根据用户反馈持续改进
3. **监控指标** - 关注实时延迟和稳定性

---

**请确认是否开始实施 P2 Web 控制台功能？** 🚀
