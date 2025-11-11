# Pwperf TUI 快速参考卡片

## 📁 文件结构

```
pwperf/
├── tui/
│   ├── __init__.py
│   ├── models.py          # 数据模型
│   ├── aggregator.py      # 数据聚合器
│   ├── renderer.py        # TUI 渲染器
│   └── utils.py           # 工具函数
├── cli.py                 # CLI 入口（修改）
├── runner.py              # 测试执行器（修改）
└── ...
```

---

## 🔑 核心类速查

### 1. RequestResult (models.py)

```python
@dataclass
class RequestResult:
    timestamp: int              # Unix 毫秒时间戳
    worker_id: int              # 工作者 ID
    success: bool               # 是否成功
    status_code: Optional[int]  # HTTP 状态码
    response_time: float        # 响应时间（毫秒）
    fcp: Optional[float]        # First Contentful Paint
    lcp: Optional[float]        # Largest Contentful Paint
    tti: Optional[float]        # Time to Interactive
    data_bytes: int = 0         # 数据大小
```

### 2. TUIAggregator (aggregator.py)

```python
class TUIAggregator:
    def add_result(result: RequestResult | ErrorResult)
    def get_window_stats() -> WindowStats
    def get_status_distribution() -> List[Tuple[int, int, float]]
    def get_error_distribution() -> List[Tuple[str, int, float]]
    def get_timeseries_data() -> List[int]
    def get_histogram_data() -> List[Tuple[str, int]]
    def zoom_in()
    def zoom_out()
    def toggle_auto_timescale()
```

### 3. TUIRenderer (renderer.py)

```python
class TUIRenderer:
    def run()                           # 主循环
    def _consume_results()              # 消费队列
    def _handle_input()                 # 键盘输入
    def _build_layout() -> Layout       # 构建布局
    def _build_header() -> Panel        # 进度条
    def _build_stats_panel() -> Panel   # 统计面板
    def _build_status_panel() -> Panel  # 状态码面板
    def _build_timeseries_panel() -> Panel  # 时间序列
    def _build_histogram_panel() -> Panel   # 直方图
    def _build_footer() -> Panel        # 控制栏
    def _print_summary()                # 最终摘要
```

---

## 🎨 Rich 组件速查

### Layout

```python
from rich.layout import Layout

layout = Layout()
layout.split_column(
    Layout(name="header", size=3),
    Layout(name="body"),
    Layout(name="footer", size=3)
)
layout["body"].split_row(
    Layout(name="left"),
    Layout(name="right")
)
```

### Panel

```python
from rich.panel import Panel
from rich.text import Text

text = Text()
text.append("Hello", style="bold green")
panel = Panel(text, title="Title", border_style="blue")
```

### Table

```python
from rich.table import Table

table = Table(show_header=True, header_style="bold magenta")
table.add_column("Name", style="cyan")
table.add_column("Value", justify="right")
table.add_row("Requests", "1,234")
```

### Live

```python
from rich.live import Live

with Live(layout, refresh_per_second=16, screen=True) as live:
    while running:
        live.update(build_layout())
        time.sleep(1/16)
```

---

## 🎯 时间尺度

```python
class TimeScale(Enum):
    MS_1 = ("1ms", 0.001)
    MS_10 = ("10ms", 0.01)
    MS_100 = ("100ms", 0.1)
    S_1 = ("1s", 1.0)
    S_5 = ("5s", 5.0)
    S_10 = ("10s", 10.0)
```

**自动选择规则**：
- duration ≤ 10s → 100ms
- duration ≤ 60s → 1s
- duration ≤ 300s → 5s
- duration > 300s → 10s

---

## 📊 直方图桶

```python
HISTOGRAM_BUCKETS = [
    (0, 50),      # 0-50ms (绿色)
    (50, 100),    # 50-100ms (绿色)
    (100, 200),   # 100-200ms (黄色)
    (200, 500),   # 200-500ms (黄色)
    (500, 1000),  # 500ms-1s (红色)
    (1000, inf)   # 1s+ (红色)
]
```

---

## 🎨 颜色方案

### 进度条

```python
if progress < 0.8:
    color = "green"
elif progress < 0.95:
    color = "yellow"
else:
    color = "red"
```

### 状态码

```python
def status_code_color(code: int) -> str:
    if 200 <= code < 300:
        return "green"
    elif 300 <= code < 400:
        return "blue"
    elif 400 <= code < 500:
        return "yellow"
    else:
        return "red"
```

### 响应时间

```python
def response_time_color(ms: float) -> str:
    if ms < 100:
        return "green"
    elif ms < 500:
        return "yellow"
    else:
        return "red"
```

---

## ⌨️ 键盘快捷键

| 按键 | 功能 | 实现 |
|------|------|------|
| `+` | 放大时间尺度 | `aggregator.zoom_in()` |
| `-` | 缩小时间尺度 | `aggregator.zoom_out()` |
| `a` | 切换自动/手动 | `aggregator.toggle_auto_timescale()` |
| `q` | 退出 | `self.running = False` |
| `Ctrl-C` | 强制退出 | `KeyboardInterrupt` |

---

## 🔧 CLI 参数

```python
@click.option('--no-tui', is_flag=True, help='禁用 TUI')
@click.option('--fps', type=int, default=16, help='TUI 刷新帧率')
@click.option('--disable-color', is_flag=True, help='禁用彩色输出')
```

---

## 🚦 TTY 检测

```python
def should_enable_tui(args) -> bool:
    if args.no_tui:
        return False
    if args.debug:
        return False
    if not sys.stdout.isatty():
        return False
    if os.getenv('CI') == 'true':
        return False
    return True
```

---

## 📡 队列通信

### 创建队列

```python
# runner.py
self.result_queue = asyncio.Queue(maxsize=10000)
```

### 发送结果

```python
# VUWorker
result = RequestResult(
    timestamp=int(time.time() * 1000),
    worker_id=self.worker_id,
    success=True,
    status_code=200,
    response_time=metrics['response_time'],
    fcp=metrics.get('fcp'),
    lcp=metrics.get('lcp'),
    tti=metrics.get('tti'),
    data_bytes=0
)
await self.result_queue.put(result)
```

### 消费结果

```python
# TUIRenderer
def _consume_results(self):
    consumed = 0
    while not self.queue.empty() and consumed < 1000:
        try:
            result = self.queue.get_nowait()
            self.aggregator.add_result(result)
            consumed += 1
        except queue.Empty:
            break
```

---

## 📈 统计计算

### 时间窗口过滤

```python
now = time.time()
window_start = now - self.timescale.seconds
window_results = [
    r for r in self.all_results
    if isinstance(r, RequestResult) 
    and r.success
    and r.timestamp / 1000 >= window_start
]
```

### 百分位数计算

```python
import statistics

response_times = [r.response_time / 1000 for r in window_results]
p90 = statistics.quantiles(response_times, n=10)[8]
p95 = statistics.quantiles(response_times, n=20)[18]
```

---

## 🎭 Unicode 字符

### 块字符（进度条）

```
█ ▓ ▒ ░
```

### 条形图字符

```
▁ ▂ ▃ ▄ ▅ ▆ ▇ █
```

### 加载指示器

```
⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏
```

---

## 🧪 测试命令

### 启用 TUI

```bash
pwperf run -u 10 -d 60 --url https://example.com
```

### 禁用 TUI

```bash
pwperf run -u 10 -d 60 --url https://example.com --no-tui
```

### 调试模式

```bash
pwperf run -u 10 -d 60 --url https://example.com --debug
```

### 管道输出

```bash
pwperf run -u 10 -d 60 --url https://example.com | tee output.log
```

### 自定义帧率

```bash
pwperf run -u 10 -d 60 --url https://example.com --fps 30
```

---

## 🐛 调试技巧

### 打印调试信息

```python
import sys
print(f"DEBUG: {message}", file=sys.stderr)
```

### 禁用 TUI 测试

```bash
pwperf run ... --no-tui --debug
```

### 查看队列状态

```python
print(f"Queue size: {self.queue.qsize()}")
```

### 测试单个组件

```python
# 测试聚合器
aggregator = TUIAggregator()
result = RequestResult(...)
aggregator.add_result(result)
stats = aggregator.get_window_stats()
print(stats)
```

---

## 📊 性能优化

### 限制队列大小

```python
result_queue = asyncio.Queue(maxsize=10000)
```

### 限制历史数据

```python
self.all_results = deque(maxlen=100000)
```

### 限制单次消费

```python
consumed = 0
while not self.queue.empty() and consumed < 1000:
    # ...
    consumed += 1
```

### 优化渲染频率

```python
refresh_per_second=16  # 16 FPS
```

---

## 🔗 常用导入

```python
# Rich
from rich.console import Console
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.progress import Progress, BarColumn, TextColumn

# 标准库
import asyncio
import threading
import queue
import time
import sys
import os
import select
from collections import Counter, deque
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from enum import Enum
import statistics
```

---

## 📝 代码模板

### 创建 Panel

```python
def _build_stats_panel(self) -> Panel:
    stats = self.aggregator.get_window_stats()
    
    table = Table(show_header=False, box=None)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", justify="right", style="white")
    
    table.add_row("Requests:", f"{stats.requests:,}")
    table.add_row("Average:", f"{stats.average*1000:.1f} ms")
    table.add_row("P90:", f"{stats.p90*1000:.1f} ms")
    
    return Panel(
        table,
        title=f"Stats ({self.aggregator.timescale.label})",
        border_style="green"
    )
```

### 创建条形图

```python
def _build_histogram_panel(self) -> Panel:
    data = self.aggregator.get_histogram_data()
    
    table = Table(show_header=False, box=None)
    table.add_column("Range", style="cyan")
    table.add_column("Bar", style="green")
    table.add_column("Count", justify="right")
    
    max_count = max(count for _, count in data) if data else 1
    
    for label, count in data:
        bar_length = int(40 * count / max_count)
        bar = "█" * bar_length
        table.add_row(label, bar, str(count))
    
    return Panel(table, title="Histogram", border_style="blue")
```

---

## 🎯 关键指标

- **目标帧率**：16 FPS
- **队列大小**：10,000
- **历史数据**：100,000 条
- **时间序列桶**：32 个
- **直方图桶**：6 个
- **性能影响**：< 5%

---

## 📚 参考链接

- **Rich 文档**：https://rich.readthedocs.io/
- **设计文档**：`TUI_DESIGN.md`
- **实施计划**：`TUI_IMPLEMENTATION_PLAN.md`
- **检查清单**：`TUI_CHECKLIST.md`

