# Pwperf V2.0 TUI 与 Web Console 设计

## 📋 文档信息

- **版本**: V2.0
- **日期**: 2025-11-12
- **状态**: 设计中

---

## 1. TUI 设计 (Blessed)

### 1.1 技术选型

#### 1.1.1 为什么选择 Blessed？

| 特性 | Blessed | Ink (React) | Blessed-contrib |
|------|---------|-------------|-----------------|
| **成熟度** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **性能** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **组件丰富度** | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **图表支持** | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **学习曲线** | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |

**选择 Blessed + Blessed-contrib**:
- ✅ 成熟稳定，被广泛使用（htop、vtop 等）
- ✅ 性能优秀，适合实时更新
- ✅ blessed-contrib 提供丰富的图表组件
- ✅ 完整的布局系统

### 1.2 界面布局

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Pwperf Performance Test - http://localhost:8002/A2/1/1                     │
│ VUs: 2 | Duration: 60s | Elapsed: 23s | Remaining: 37s                     │
└─────────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────────┐
│ 📊 Real-time Statistics (Last 10s)                                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ Metric                    P50      P90      P95      Mean     Min     Max  │
│ response_time          554.37  2282.19  2316.55  1174.20  539.69  2350.97 │
│ finish_time             28.70    30.45    31.22    29.15   27.10    32.50 │
│ server_response_time    20.50    22.30    23.10    21.20   19.80    24.00 │
│ fcp                    450.20   520.30   540.10   480.50  420.10   560.20 │
│ lcp                   1200.50  1450.80  1520.30  1280.40 1100.20  1600.50 │
└─────────────────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────┬──────────────────────────────────────────┐
│ 📈 Response Time Distribution    │ 📉 Time Series (Last 60s)                │
│                                  │                                          │
│ 500-600ms   ████████████ 62%    │ 6 req/s ┤                                │
│ 600-800ms   ██ 10%              │         │     ▄▄                          │
│ 800-1000ms  ██ 10%              │ 4 req/s ┤    ████  ▄▄                    │
│ 2000-2200ms ███ 15%             │         │   ██████████                    │
│ 2200-2400ms ██ 8%               │ 2 req/s ┤  ████████████▄▄                │
│                                  │         │ ██████████████████             │
│ Total: 21 samples                │ 0 req/s └────────────────────────────────│
│                                  │         0s    20s    40s    60s          │
└──────────────────────────────────┴──────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────────┐
│ 📋 Recent Requests (Last 5)                                                │
├─────────────────────────────────────────────────────────────────────────────┤
│ Time      Worker  Status  Response  Finish   TTFB    FCP      LCP          │
│ 12:30:45  #1      200     545.2ms   28.5ms   20.1ms  450.2ms  1200.5ms     │
│ 12:30:43  #2      200     2282.1ms  30.2ms   21.5ms  520.3ms  1450.8ms     │
│ 12:30:41  #1      200     554.3ms   29.1ms   20.8ms  480.5ms  1280.4ms     │
│ 12:30:39  #2      200     548.6ms   28.9ms   21.2ms  460.1ms  1220.3ms     │
│ 12:30:37  #1      200     2316.5ms  31.5ms   22.3ms  540.1ms  1520.3ms     │
└─────────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────────┐
│ 💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot│
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.3 核心实现

#### 1.3.1 TUI 渲染器 (tui/renderer.ts)

```typescript
import blessed from 'blessed';
import contrib from 'blessed-contrib';
import { PerformanceRunner } from '../core/runner';
import { RequestResult } from '../types/result';

export class TUIRenderer {
    private screen: blessed.Widgets.Screen;
    private grid: any;
    private runner: PerformanceRunner;
    
    // 组件
    private headerBox: blessed.Widgets.BoxElement;
    private statsTable: contrib.Widgets.TableElement;
    private histogramBar: contrib.Widgets.BarElement;
    private timeseriesLine: contrib.Widgets.LineElement;
    private requestsTable: contrib.Widgets.TableElement;
    private footerBox: blessed.Widgets.BoxElement;
    
    // 数据
    private results: RequestResult[] = [];
    private timeWindow: number = 10000; // 10 秒
    
    constructor(runner: PerformanceRunner) {
        this.runner = runner;
        this.screen = blessed.screen({
            smartCSR: true,
            title: 'Pwperf Performance Test'
        });
        
        this.setupLayout();
        this.setupEventListeners();
    }
    
    private setupLayout() {
        // 使用 blessed-contrib 的 grid 布局
        this.grid = new contrib.grid({
            rows: 12,
            cols: 12,
            screen: this.screen
        });
        
        // 1. Header (1 行)
        this.headerBox = this.grid.set(0, 0, 1, 12, blessed.box, {
            content: 'Loading...',
            tags: true,
            style: {
                fg: 'white',
                bg: 'blue',
                bold: true
            }
        });
        
        // 2. Stats Table (3 行)
        this.statsTable = this.grid.set(1, 0, 3, 12, contrib.table, {
            keys: true,
            fg: 'white',
            selectedFg: 'white',
            selectedBg: 'blue',
            interactive: false,
            label: '📊 Real-time Statistics (Last 10s)',
            width: '100%',
            height: '100%',
            border: { type: 'line', fg: 'cyan' },
            columnSpacing: 2,
            columnWidth: [25, 9, 9, 9, 9, 9, 9]
        });
        
        // 3. Histogram (4 行, 左半边)
        this.histogramBar = this.grid.set(4, 0, 4, 6, contrib.bar, {
            label: '📈 Response Time Distribution',
            barWidth: 4,
            barSpacing: 6,
            xOffset: 0,
            maxHeight: 9,
            border: { type: 'line', fg: 'cyan' }
        });
        
        // 4. Time Series (4 行, 右半边)
        this.timeseriesLine = this.grid.set(4, 6, 4, 6, contrib.line, {
            label: '📉 Time Series (Last 60s)',
            showNthLabel: 5,
            style: {
                line: 'yellow',
                text: 'green',
                baseline: 'black'
            },
            xLabelPadding: 3,
            xPadding: 5,
            border: { type: 'line', fg: 'cyan' }
        });
        
        // 5. Recent Requests Table (3 行)
        this.requestsTable = this.grid.set(8, 0, 3, 12, contrib.table, {
            keys: true,
            fg: 'white',
            selectedFg: 'white',
            selectedBg: 'blue',
            interactive: false,
            label: '📋 Recent Requests (Last 5)',
            width: '100%',
            height: '100%',
            border: { type: 'line', fg: 'cyan' },
            columnSpacing: 2,
            columnWidth: [10, 8, 8, 10, 9, 8, 9, 10]
        });
        
        // 6. Footer (1 行)
        this.footerBox = this.grid.set(11, 0, 1, 12, blessed.box, {
            content: "💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot",
            tags: true,
            style: {
                fg: 'white',
                bg: 'blue'
            }
        });
    }
    
    private setupEventListeners() {
        // 监听 Runner 事件
        this.runner.on('start', (data) => {
            this.updateHeader(data.config);
        });
        
        this.runner.on('result', (result: RequestResult) => {
            this.results.push(result);
            this.render();
        });
        
        // 键盘事件
        this.screen.key(['q', 'C-c'], () => {
            process.exit(0);
        });
        
        this.screen.key(['p'], () => {
            // 暂停测试
        });
        
        this.screen.key(['r'], () => {
            // 恢复测试
        });
        
        this.screen.key(['s'], () => {
            // 保存快照
        });
    }
    
    start() {
        this.screen.render();
        
        // 16 FPS 刷新
        setInterval(() => {
            this.render();
        }, 1000 / 16);
    }
    
    stop() {
        this.screen.destroy();
    }
    
    private render() {
        this.updateStats();
        this.updateHistogram();
        this.updateTimeSeries();
        this.updateRecentRequests();
        this.screen.render();
    }
    
    private updateHeader(config: any) {
        const elapsed = Math.floor((Date.now() - this.runner.startTime) / 1000);
        const remaining = config.duration - elapsed;
        
        this.headerBox.setContent(
            `{bold}Pwperf Performance Test{/bold} - ${config.url}\n` +
            `VUs: ${config.vusers} | Duration: ${config.duration}s | ` +
            `Elapsed: ${elapsed}s | Remaining: ${remaining}s`
        );
    }
    
    private updateStats() {
        // 过滤最近 10 秒的数据
        const now = Date.now();
        const recentResults = this.results.filter(
            r => now - r.timestamp <= this.timeWindow
        );
        
        if (recentResults.length === 0) return;
        
        // 计算统计值
        const stats = this.calculateStats(recentResults);
        
        // 更新表格
        const data = [
            ['Metric', 'P50', 'P90', 'P95', 'Mean', 'Min', 'Max'],
            ...Object.entries(stats).map(([metric, values]) => [
                metric,
                values.p50.toFixed(2),
                values.p90.toFixed(2),
                values.p95.toFixed(2),
                values.mean.toFixed(2),
                values.min.toFixed(2),
                values.max.toFixed(2)
            ])
        ];
        
        this.statsTable.setData(data);
    }
    
    private updateHistogram() {
        // 计算响应时间分布
        const distribution = this.calculateDistribution(
            this.results.map(r => r.responseTime)
        );
        
        this.histogramBar.setData({
            titles: distribution.labels,
            data: distribution.values
        });
    }
    
    private updateTimeSeries() {
        // 计算每秒请求数
        const timeSeries = this.calculateTimeSeries();
        
        this.timeseriesLine.setData([{
            title: 'req/s',
            x: timeSeries.x,
            y: timeSeries.y,
            style: { line: 'yellow' }
        }]);
    }
    
    private updateRecentRequests() {
        // 显示最近 5 个请求
        const recent = this.results.slice(-5).reverse();
        
        const data = [
            ['Time', 'Worker', 'Status', 'Response', 'Finish', 'TTFB', 'FCP', 'LCP'],
            ...recent.map(r => [
                new Date(r.timestamp).toLocaleTimeString(),
                `#${r.workerId}`,
                r.statusCode?.toString() || 'N/A',
                `${r.responseTime.toFixed(1)}ms`,
                `${r.finishTime?.toFixed(1)}ms` || 'N/A',
                `${r.serverResponseTime?.toFixed(1)}ms` || 'N/A',
                `${r.fcp?.toFixed(1)}ms` || 'N/A',
                `${r.lcp?.toFixed(1)}ms` || 'N/A'
            ])
        ];
        
        this.requestsTable.setData(data);
    }
    
    private calculateStats(results: RequestResult[]) {
        // 使用 simple-statistics 计算
        // ...
    }
    
    private calculateDistribution(values: number[]) {
        // 计算分布
        // ...
    }
    
    private calculateTimeSeries() {
        // 计算时间序列
        // ...
    }
}
```

---

## 2. Web Console 设计

### 2.1 技术栈

| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| **后端** | Fastify | >= 4.0 | HTTP 服务器 |
| **实时通信** | Socket.IO | >= 4.0 | WebSocket |
| **数据库** | SQLite | >= 5.0 | 测试历史 |
| **ORM** | TypeORM | >= 0.3 | 数据访问 |
| **前端** | React | >= 18.0 | UI 框架 |
| **图表** | Recharts | >= 2.0 | 数据可视化 |
| **UI 组件** | Ant Design | >= 5.0 | UI 组件库 |

### 2.2 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                     Browser (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Dashboard    │  │ Test History │  │ Real-time    │     │
│  │ Page         │  │ Page         │  │ Monitor      │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└────────────┬────────────────────────────────┬──────────────┘
             │ HTTP (REST API)                │ WebSocket
             │                                │
┌────────────▼────────────────────────────────▼──────────────┐
│                   Fastify Server                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ REST API     │  │ WebSocket    │  │ Test Runner  │     │
│  │ Routes       │  │ Handler      │  │ Manager      │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└────────────┬────────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────────┐
│                   SQLite Database                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ tests        │  │ samples      │  │ metrics      │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 数据库设计

```sql
-- 测试表
CREATE TABLE tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL,
    vusers INTEGER NOT NULL,
    duration INTEGER NOT NULL,
    start_time INTEGER NOT NULL,
    end_time INTEGER,
    status TEXT NOT NULL,  -- running, completed, failed
    config TEXT NOT NULL,  -- JSON
    created_at INTEGER NOT NULL
);

-- 样本表
CREATE TABLE samples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id INTEGER NOT NULL,
    timestamp INTEGER NOT NULL,
    worker_id INTEGER NOT NULL,
    success BOOLEAN NOT NULL,
    status_code INTEGER,
    response_time REAL NOT NULL,
    finish_time REAL,
    server_response_time REAL,
    network_time REAL,
    dom_content_loaded REAL,
    load_time REAL,
    fcp REAL,
    lcp REAL,
    tti REAL,
    FOREIGN KEY (test_id) REFERENCES tests(id)
);

-- 指标统计表
CREATE TABLE metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id INTEGER NOT NULL,
    metric_name TEXT NOT NULL,
    mean REAL,
    median REAL,
    p50 REAL,
    p90 REAL,
    p95 REAL,
    p99 REAL,
    min REAL,
    max REAL,
    std REAL,
    FOREIGN KEY (test_id) REFERENCES tests(id)
);
```

### 2.4 REST API 设计

#### 2.4.1 测试管理

```typescript
// POST /api/tests - 创建新测试
{
    "url": "https://example.com",
    "vusers": 10,
    "duration": 60,
    "samplingInterval": 2
}

// GET /api/tests - 获取测试列表
// GET /api/tests/:id - 获取测试详情
// DELETE /api/tests/:id - 删除测试
// POST /api/tests/:id/stop - 停止测试
```

#### 2.4.2 测试结果

```typescript
// GET /api/tests/:id/samples - 获取样本数据
// GET /api/tests/:id/metrics - 获取指标统计
// GET /api/tests/:id/report - 获取报告
```

### 2.5 WebSocket 协议

```typescript
// 客户端 → 服务端
{
    "type": "subscribe",
    "testId": 123
}

// 服务端 → 客户端（实时样本）
{
    "type": "sample",
    "testId": 123,
    "data": {
        "timestamp": 1699876543210,
        "workerId": 1,
        "responseTime": 545.2,
        // ...
    }
}

// 服务端 → 客户端（统计更新）
{
    "type": "stats",
    "testId": 123,
    "data": {
        "response_time": {
            "p50": 554.37,
            "p90": 2282.19,
            // ...
        }
    }
}

// 服务端 → 客户端（测试完成）
{
    "type": "complete",
    "testId": 123,
    "data": {
        "totalSamples": 300,
        "successRate": 0.98
    }
}
```

---

## 3. 实现要点

### 3.1 TUI 性能优化

```typescript
// 1. 使用节流避免过度渲染
private throttledRender = throttle(() => {
    this.render();
}, 1000 / 16);  // 16 FPS

// 2. 只更新变化的组件
private render() {
    if (this.statsChanged) {
        this.updateStats();
        this.statsChanged = false;
    }
    // ...
}

// 3. 限制数据量
private results: RequestResult[] = [];
private maxResults = 1000;

addResult(result: RequestResult) {
    this.results.push(result);
    if (this.results.length > this.maxResults) {
        this.results.shift();
    }
}
```

### 3.2 Web Console 实时推送

```typescript
// 服务端
export class TestRunnerManager {
    private runners: Map<number, PerformanceRunner> = new Map();
    private io: Server;
    
    async startTest(config: TestConfig): Promise<number> {
        const testId = await this.createTestRecord(config);
        const runner = new PerformanceRunner(config);
        
        // 监听结果并推送
        runner.on('result', (result) => {
            this.io.to(`test-${testId}`).emit('sample', {
                type: 'sample',
                testId,
                data: result
            });
            
            // 保存到数据库
            this.saveSample(testId, result);
        });
        
        this.runners.set(testId, runner);
        runner.run();
        
        return testId;
    }
}
```

---

**文档版本**: V2.0  
**最后更新**: 2025-11-12

