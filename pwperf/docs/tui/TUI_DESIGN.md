# Pwperf TUI 实时状态显示功能详细设计

## 1. 概述

为 pwperf 命令行工具增加基于终端文本的实时 TUI（Terminal User Interface）功能，提供类似 k6、wrk2 等工具的实时性能监控体验。

### 1.1 设计目标

- **实时性**：16 FPS 刷新率，流畅展示测试进度和性能指标
- **信息丰富**：多维度展示性能数据（进度、统计、分布、趋势）
- **交互性**：支持时间尺度缩放、自动/手动切换、优雅退出
- **兼容性**：自动检测 TTY 环境，支持 `--no-tui` 降级到文本模式
- **美观性**：使用 Rich 库实现现代化终端 UI

### 1.2 技术栈选择

- **Rich**：Python 终端 UI 库，提供丰富的组件（进度条、表格、面板、实时刷新）
- **Kanal**（或 asyncio.Queue）：工作者与 TUI 之间的异步通道
- **Threading**：TUI 在独立线程运行，避免阻塞测试执行

---

## 2. 架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI Entry Point                        │
│                      (cli.py)                               │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ├─ 检测 TTY / --no-tui
                     │
         ┌───────────┴───────────┐
         │                       │
    ┌────▼─────┐          ┌─────▼──────┐
    │ TUI Mode │          │ Text Mode  │
    └────┬─────┘          └─────┬──────┘
         │                      │
         │                      │
    ┌────▼──────────────────────▼──────┐
    │     PerformanceRunner             │
    │  (启动 VUWorker 并发测试)         │
    └────┬──────────────────────────────┘
         │
         ├─ 创建 ResultChannel (asyncio.Queue)
         │
    ┌────▼──────────────────────────────┐
    │   VUWorker (多个并发)              │
    │   - 每次请求完成后发送结果到通道   │
    │   - 包含成功/失败/错误信息         │
    └────┬──────────────────────────────┘
         │
         │ 实时结果流
         ▼
    ┌────────────────────────────────────┐
    │   TUI Renderer (独立线程)          │
    │   - 从通道消费结果                 │
    │   - 更新统计数据                   │
    │   - 16 FPS 渲染界面                │
    │   - 处理键盘交互                   │
    └────────────────────────────────────┘
```

### 2.2 数据流设计

```
VUWorker 1 ──┐
VUWorker 2 ──┼──> ResultChannel ──> TUI Aggregator ──> TUI Renderer
VUWorker N ──┘         (Queue)         (统计计算)        (Rich Live)
```

**数据结构**：

```python
# 单次请求结果
@dataclass
class RequestResult:
    timestamp: int          # Unix 毫秒时间戳
    worker_id: int          # 工作者 ID
    success: bool           # 是否成功
    status_code: int | None # HTTP 状态码
    response_time: float    # 响应时间（毫秒）
    fcp: float | None       # First Contentful Paint
    lcp: float | None       # Largest Contentful Paint
    error: str | None       # 错误信息
    
# 错误结果
@dataclass
class ErrorResult:
    timestamp: int
    worker_id: int
    error_type: str         # 错误类别（Timeout, Connection, etc.）
    error_message: str
```

### 2.3 TUI 数据聚合器

```python
class TUIAggregator:
    """实时聚合测试结果，计算统计指标"""
    
    def __init__(self, timescale: str = "auto"):
        self.timescale = timescale  # "auto", "1ms", "10ms", "100ms", "1s", "10s"
        self.all_results: List[RequestResult] = []
        self.status_codes: Counter = Counter()
        self.errors: Counter = Counter()
        self.start_time: float = time.time()
        
    def add_result(self, result: RequestResult | ErrorResult):
        """添加单次请求结果"""
        
    def get_window_stats(self) -> WindowStats:
        """获取当前时间窗口的统计数据"""
        
    def get_histogram_data(self) -> List[Tuple[float, int]]:
        """获取响应时间直方图数据"""
        
    def get_timeseries_data(self) -> List[Tuple[float, int]]:
        """获取时间序列数据（32 个桶）"""
```

---

## 3. TUI 界面布局设计

### 3.1 整体布局（终端尺寸：80x24 最小）

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Pwperf Performance Test - https://example.com                             │
│ Progress: ████████████████████░░░░░░░░░░░░░░░░░░░░░░░░ 60/120s (50%)     │
└────────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────┬──────────────────────────────────────┐
│ Recent Window Stats (timescale: 1s) │ Status Code Distribution             │
│                                      │                                      │
│ Requests:        1,234               │ 200 OK:          1,180 (95.6%)      │
│ Fastest:         45.2 ms             │ 404 Not Found:      32 (2.6%)       │
│ Slowest:        892.1 ms             │ 500 Error:          22 (1.8%)       │
│ Average:        156.3 ms             │                                      │
│ Data:           12.3 MB              │ Error Distribution                   │
│                                      │                                      │
│ Open Files:     45 / 1024            │ Timeout:            15 (1.2%)       │
│                                      │ Connection:          7 (0.6%)       │
└─────────────────────────────────────┴──────────────────────────────────────┘
┌────────────────────────────────────────────────────────────────────────────┐
│ Requests / past 1s (32 buckets)                                           │
│ ▁▂▃▅▆▇█▇▆▅▄▃▂▁▁▂▃▄▅▆▇█▇▆▅▄▃▂▁▁▂▃▄▅▆▇█                                      │
└────────────────────────────────────────────────────────────────────────────┘
┌────────────────────────────────────────────────────────────────────────────┐
│ Response Time Histogram (past 1s)                                         │
│ 0-50ms:    ████████████████████████████████ 320                           │
│ 50-100ms:  ██████████████████ 180                                         │
│ 100-200ms: ████████████ 120                                               │
│ 200-500ms: ██████ 60                                                      │
│ 500ms+:    ██ 20                                                          │
└────────────────────────────────────────────────────────────────────────────┘
┌────────────────────────────────────────────────────────────────────────────┐
│ Controls: [+/-] Zoom  [a] Auto/Manual  [q/Ctrl-C] Quit                    │
└────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 组件详细设计

#### 3.2.1 顶部进度条（Header Panel）

**固定次数模式**（`-n 1000`）：
```
Progress: ████████████████████░░░░░░░░░░░░ 600/1000 requests (60%)
```

**持续时长模式**（`-d 120`）：
```
Progress: ████████████████████░░░░░░░░░░░░ 60/120s (50%)
```

**实现**：
- 使用 `rich.progress.Progress` 或自定义 `Gauge`
- 颜色：绿色（正常）、黄色（>80%）、红色（>95%）

#### 3.2.2 中部左侧：最近时间窗统计（Recent Window Stats）

```python
class WindowStats:
    requests: int           # 窗口内请求数
    fastest: float          # 最快响应时间（秒）
    slowest: float          # 最慢响应时间（秒）
    average: float          # 平均响应时间（秒）
    data_bytes: int         # 数据总量（字节）
    open_files: int         # 当前打开文件数
    max_files: int          # 系统限制
```

**时间尺度（timescale）**：
- 自动模式：根据测试时长自动选择（1ms → 10ms → 100ms → 1s → 10s）
- 手动模式：用户通过 `+/-` 键调整
- 最小单位：毫秒（1ms）

**Unix 文件描述符监控**：
```python
import resource
soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
open_files = len(os.listdir('/proc/self/fd'))  # Linux
# macOS: 使用 psutil.Process().num_fds()
```

#### 3.2.3 中部右侧：状态码与错误分布

**状态码分布**：
- 按数量降序展示
- 显示百分比
- 颜色编码：2xx 绿色、3xx 蓝色、4xx 黄色、5xx 红色

**错误分布**：
- 错误类别：Timeout、Connection、DNS、SSL、Unknown
- 按数量降序展示

#### 3.2.4 底部左侧：请求时间序列（Requests / past {timescale}）

**32 个时间桶的条形图**：
```
▁▂▃▅▆▇█▇▆▅▄▃▂▁▁▂▃▄▅▆▇█▇▆▅▄▃▂▁▁▂▃▄▅▆▇█
```

**实现**：
- 使用 Unicode 块字符：`▁▂▃▄▅▆▇█`
- 滑动窗口：最近 `timescale` 时间内的数据
- 每个桶代表 `timescale / 32` 的时间段

#### 3.2.5 底部右侧：响应时间直方图

**分桶策略**：
```python
HISTOGRAM_BUCKETS = [
    (0, 50),      # 0-50ms
    (50, 100),    # 50-100ms
    (100, 200),   # 100-200ms
    (200, 500),   # 200-500ms
    (500, 1000),  # 500ms-1s
    (1000, float('inf'))  # 1s+
]
```

**可视化**：
- 水平条形图
- 显示数量和百分比
- 颜色：绿色（快）→ 黄色（中）→ 红色（慢）

---

## 4. 交互设计

### 4.1 键盘快捷键

| 按键 | 功能 | 说明 |
|------|------|------|
| `+` | 放大时间尺度 | 1ms → 10ms → 100ms → 1s → 10s |
| `-` | 缩小时间尺度 | 10s → 1s → 100ms → 10ms → 1ms |
| `a` | 切换自动/手动 | 自动模式根据测试时长调整尺度 |
| `q` | 退出 | 立即停止测试并打印最终摘要 |
| `Ctrl-C` | 强制退出 | 同 `q` |

### 4.2 自动时间尺度算法

```python
def auto_timescale(elapsed: float, duration: float) -> str:
    """根据已用时间和总时长自动选择时间尺度"""
    if duration <= 10:
        return "100ms"
    elif duration <= 60:
        return "1s"
    elif duration <= 300:
        return "5s"
    else:
        return "10s"
```

---

## 5. 配置与开关

### 5.1 CLI 参数

```python
@click.option('--no-tui', is_flag=True, help='禁用 TUI，使用文本模式')
@click.option('--fps', type=int, default=16, help='TUI 刷新帧率（默认 16）')
@click.option('--disable-color', is_flag=True, help='禁用彩色输出')
@click.option('--time-unit', type=click.Choice(['ms', 's']), default='ms', help='时间单位')
@click.option('--debug', is_flag=True, help='调试模式（自动禁用 TUI）')
```

### 5.2 自动禁用 TUI 的条件

```python
def should_enable_tui(args) -> bool:
    """判断是否启用 TUI"""
    if args.no_tui:
        return False
    if args.debug:
        return False
    if not sys.stdout.isatty():
        return False
    if os.getenv('CI') == 'true':  # CI 环境
        return False
    return True
```

---

## 6. 实现细节

### 6.1 TUI 渲染器（TUIRenderer）

```python
from rich.console import Console
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn
from rich.table import Table
import threading
import queue

class TUIRenderer:
    """TUI 实时渲染器"""
    
    def __init__(self, result_queue: queue.Queue, config: dict):
        self.queue = result_queue
        self.config = config
        self.aggregator = TUIAggregator()
        self.console = Console()
        self.running = True
        self.fps = config.get('fps', 16)
        
    def run(self):
        """在独立线程中运行 TUI"""
        with Live(self._build_layout(), console=self.console, 
                  refresh_per_second=self.fps, screen=True) as live:
            while self.running:
                # 1. 从队列消费结果
                self._consume_results()
                
                # 2. 更新布局
                live.update(self._build_layout())
                
                # 3. 处理键盘输入（非阻塞）
                self._handle_input()
                
                # 4. 检查是否完成
                if self._is_test_complete():
                    break
                    
                time.sleep(1 / self.fps)
        
        # 打印最终摘要
        self._print_summary()
    
    def _consume_results(self):
        """从队列消费所有可用结果"""
        while not self.queue.empty():
            try:
                result = self.queue.get_nowait()
                self.aggregator.add_result(result)
            except queue.Empty:
                break
    
    def _build_layout(self) -> Layout:
        """构建 TUI 布局"""
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3)
        )
        
        layout["header"].update(self._build_header())
        layout["body"].split_row(
            Layout(name="left"),
            Layout(name="right")
        )
        layout["body"]["left"].split_column(
            Layout(name="stats", size=10),
            Layout(name="timeseries")
        )
        layout["body"]["right"].split_column(
            Layout(name="status", size=10),
            Layout(name="histogram")
        )
        
        layout["body"]["left"]["stats"].update(self._build_stats_panel())
        layout["body"]["left"]["timeseries"].update(self._build_timeseries_panel())
        layout["body"]["right"]["status"].update(self._build_status_panel())
        layout["body"]["right"]["histogram"].update(self._build_histogram_panel())
        layout["footer"].update(self._build_footer())
        
        return layout
```

### 6.2 与 PerformanceRunner 集成

```python
# runner.py 修改

class PerformanceRunner:
    def __init__(self, ..., enable_tui: bool = True):
        self.enable_tui = enable_tui
        self.result_queue = queue.Queue() if enable_tui else None
        
    def run(self) -> Dict[str, Any]:
        if self.enable_tui:
            return self._run_with_tui()
        else:
            return self._run_without_tui()
    
    def _run_with_tui(self):
        # 启动 TUI 渲染线程
        tui = TUIRenderer(self.result_queue, self.config)
        tui_thread = threading.Thread(target=tui.run, daemon=True)
        tui_thread.start()
        
        # 运行测试（VUWorker 将结果发送到队列）
        all_samples = asyncio.run(self._run_all_vusers())
        
        # 等待 TUI 线程完成
        tui.running = False
        tui_thread.join(timeout=5)
        
        return StatsCalculator.calculate(all_samples)
```

### 6.3 VUWorker 修改

```python
class VUWorker:
    def __init__(self, ..., result_queue: queue.Queue = None):
        self.result_queue = result_queue
        
    async def _sampling_loop(self, page: Page, duration: int):
        # ... 采样逻辑 ...
        
        # 发送结果到队列
        if self.result_queue:
            result = RequestResult(
                timestamp=int(time.time() * 1000),
                worker_id=self.worker_id,
                success=metrics['success'],
                status_code=200,  # 从 metrics 提取
                response_time=metrics['response_time'],
                fcp=metrics.get('fcp'),
                lcp=metrics.get('lcp'),
                error=metrics.get('error')
            )
            self.result_queue.put(result)
```

---

## 7. 依赖库

### 7.1 新增依赖

```txt
# requirements.txt
rich>=13.0.0,<14.0.0      # TUI 库
```

### 7.2 可选依赖（Unix 文件监控）

```txt
psutil>=5.9.0,<6.0.0      # 跨平台进程监控
```

---

## 8. 测试计划

### 8.1 单元测试

- `test_tui_aggregator.py`：测试数据聚合逻辑
- `test_timescale.py`：测试时间尺度自动选择
- `test_histogram.py`：测试直方图分桶

### 8.2 集成测试

- `test_tui_integration.py`：测试 TUI 与 Runner 集成
- `test_tty_detection.py`：测试 TTY 检测逻辑

### 8.3 手动测试

```bash
# 启用 TUI
pwperf run -u 10 -d 60 --url https://example.com

# 禁用 TUI
pwperf run -u 10 -d 60 --url https://example.com --no-tui

# 调试模式（自动禁用 TUI）
pwperf run -u 10 -d 60 --url https://example.com --debug

# 管道输出（自动禁用 TUI）
pwperf run -u 10 -d 60 --url https://example.com | tee output.log
```

---

## 9. 实施路线图

### Phase 1: 基础架构（1-2 天）
- [ ] 添加 Rich 依赖
- [ ] 实现 `TUIAggregator` 数据聚合器
- [ ] 实现 `ResultChannel` 队列通信
- [ ] 修改 `VUWorker` 支持结果上报

### Phase 2: TUI 渲染（2-3 天）
- [ ] 实现 `TUIRenderer` 基础框架
- [ ] 实现顶部进度条
- [ ] 实现统计面板
- [ ] 实现状态码/错误分布面板

### Phase 3: 可视化（1-2 天）
- [ ] 实现时间序列条形图
- [ ] 实现响应时间直方图
- [ ] 实现颜色编码

### Phase 4: 交互（1 天）
- [ ] 实现键盘快捷键
- [ ] 实现时间尺度缩放
- [ ] 实现自动/手动切换

### Phase 5: 集成与测试（1-2 天）
- [ ] 集成到 CLI
- [ ] TTY 检测与降级
- [ ] 单元测试
- [ ] 集成测试
- [ ] 文档更新

**总计：6-10 天**

---

## 10. 参考资料

- [Rich 官方文档](https://rich.readthedocs.io/)
- [k6 TUI 设计](https://k6.io/docs/)
- [wrk2 输出格式](https://github.com/giltene/wrk2)
- [Ratatui (Rust TUI)](https://ratatui.rs/)

