# Pwperf TUI 实现方案

## 1. 核心类设计

### 1.1 数据模型

```python
# pwperf/tui/models.py

from dataclasses import dataclass
from typing import Optional
from enum import Enum

class ErrorType(Enum):
    """错误类型枚举"""
    TIMEOUT = "Timeout"
    CONNECTION = "Connection"
    DNS = "DNS"
    SSL = "SSL"
    HTTP = "HTTP"
    UNKNOWN = "Unknown"

@dataclass
class RequestResult:
    """单次请求结果"""
    timestamp: int              # Unix 毫秒时间戳
    worker_id: int              # 工作者 ID
    success: bool               # 是否成功
    status_code: Optional[int]  # HTTP 状态码
    response_time: float        # 响应时间（毫秒）
    fcp: Optional[float]        # First Contentful Paint (ms)
    lcp: Optional[float]        # Largest Contentful Paint (ms)
    tti: Optional[float]        # Time to Interactive (ms)
    data_bytes: int = 0         # 数据大小（字节）
    
@dataclass
class ErrorResult:
    """错误结果"""
    timestamp: int
    worker_id: int
    error_type: ErrorType
    error_message: str

@dataclass
class WindowStats:
    """时间窗口统计"""
    requests: int               # 请求数
    fastest: float              # 最快响应时间（秒）
    slowest: float              # 最慢响应时间（秒）
    average: float              # 平均响应时间（秒）
    median: float               # 中位数响应时间（秒）
    p90: float                  # P90 响应时间（秒）
    p95: float                  # P95 响应时间（秒）
    data_bytes: int             # 数据总量（字节）
    success_rate: float         # 成功率
    rps: float                  # Requests per second
```

### 1.2 数据聚合器

```python
# pwperf/tui/aggregator.py

from collections import Counter, deque
from typing import List, Tuple, Dict
import time
import statistics

class TimeScale(Enum):
    """时间尺度"""
    MS_1 = ("1ms", 0.001)
    MS_10 = ("10ms", 0.01)
    MS_100 = ("100ms", 0.1)
    S_1 = ("1s", 1.0)
    S_5 = ("5s", 5.0)
    S_10 = ("10s", 10.0)
    
    def __init__(self, label: str, seconds: float):
        self.label = label
        self.seconds = seconds

class TUIAggregator:
    """实时数据聚合器"""
    
    def __init__(self, timescale: TimeScale = TimeScale.S_1, auto_timescale: bool = True):
        self.timescale = timescale
        self.auto_timescale = auto_timescale
        
        # 全局数据
        self.all_results: deque = deque(maxlen=100000)  # 限制内存
        self.status_codes: Counter = Counter()
        self.errors: Counter = Counter()
        self.start_time: float = time.time()
        
        # 时间序列桶（32 个）
        self.timeseries_buckets: List[int] = [0] * 32
        self.bucket_timestamps: List[float] = [0] * 32
        
        # 响应时间直方图桶
        self.histogram_buckets = [
            (0, 50, 0),
            (50, 100, 0),
            (100, 200, 0),
            (200, 500, 0),
            (500, 1000, 0),
            (1000, float('inf'), 0)
        ]
    
    def add_result(self, result: RequestResult | ErrorResult):
        """添加单次请求结果"""
        self.all_results.append(result)
        
        if isinstance(result, RequestResult):
            if result.status_code:
                self.status_codes[result.status_code] += 1
            
            # 更新时间序列桶
            self._update_timeseries(result.timestamp)
            
            # 更新直方图桶
            if result.success:
                self._update_histogram(result.response_time)
        
        elif isinstance(result, ErrorResult):
            self.errors[result.error_type.value] += 1
    
    def get_window_stats(self) -> WindowStats:
        """获取当前时间窗口的统计数据"""
        now = time.time()
        window_start = now - self.timescale.seconds
        
        # 过滤窗口内的成功请求
        window_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult) 
            and r.success
            and r.timestamp / 1000 >= window_start
        ]
        
        if not window_results:
            return WindowStats(
                requests=0, fastest=0, slowest=0, average=0,
                median=0, p90=0, p95=0, data_bytes=0,
                success_rate=0, rps=0
            )
        
        response_times = [r.response_time / 1000 for r in window_results]  # 转换为秒
        
        return WindowStats(
            requests=len(window_results),
            fastest=min(response_times),
            slowest=max(response_times),
            average=statistics.mean(response_times),
            median=statistics.median(response_times),
            p90=statistics.quantiles(response_times, n=10)[8] if len(response_times) >= 10 else max(response_times),
            p95=statistics.quantiles(response_times, n=20)[18] if len(response_times) >= 20 else max(response_times),
            data_bytes=sum(r.data_bytes for r in window_results),
            success_rate=len(window_results) / len([r for r in self.all_results if r.timestamp / 1000 >= window_start]),
            rps=len(window_results) / self.timescale.seconds
        )
    
    def get_status_distribution(self) -> List[Tuple[int, int, float]]:
        """获取状态码分布（状态码, 数量, 百分比）"""
        total = sum(self.status_codes.values())
        if total == 0:
            return []
        
        return [
            (code, count, count / total * 100)
            for code, count in self.status_codes.most_common()
        ]
    
    def get_error_distribution(self) -> List[Tuple[str, int, float]]:
        """获取错误分布（错误类型, 数量, 百分比）"""
        total = sum(self.errors.values())
        if total == 0:
            return []
        
        return [
            (error_type, count, count / total * 100)
            for error_type, count in self.errors.most_common()
        ]
    
    def get_timeseries_data(self) -> List[int]:
        """获取时间序列数据（32 个桶）"""
        return self.timeseries_buckets.copy()
    
    def get_histogram_data(self) -> List[Tuple[str, int]]:
        """获取响应时间直方图数据"""
        result = []
        for low, high, count in self.histogram_buckets:
            if high == float('inf'):
                label = f"{low}ms+"
            else:
                label = f"{low}-{high}ms"
            result.append((label, count))
        return result
    
    def zoom_in(self):
        """放大时间尺度"""
        scales = list(TimeScale)
        current_idx = scales.index(self.timescale)
        if current_idx < len(scales) - 1:
            self.timescale = scales[current_idx + 1]
            self.auto_timescale = False
    
    def zoom_out(self):
        """缩小时间尺度"""
        scales = list(TimeScale)
        current_idx = scales.index(self.timescale)
        if current_idx > 0:
            self.timescale = scales[current_idx - 1]
            self.auto_timescale = False
    
    def toggle_auto_timescale(self):
        """切换自动/手动时间尺度"""
        self.auto_timescale = not self.auto_timescale
    
    def update_auto_timescale(self, elapsed: float, total_duration: float):
        """自动更新时间尺度"""
        if not self.auto_timescale:
            return
        
        if total_duration <= 10:
            self.timescale = TimeScale.MS_100
        elif total_duration <= 60:
            self.timescale = TimeScale.S_1
        elif total_duration <= 300:
            self.timescale = TimeScale.S_5
        else:
            self.timescale = TimeScale.S_10
    
    def _update_timeseries(self, timestamp: int):
        """更新时间序列桶"""
        now = time.time()
        bucket_duration = self.timescale.seconds / 32
        bucket_idx = int((timestamp / 1000 - (now - self.timescale.seconds)) / bucket_duration)
        
        if 0 <= bucket_idx < 32:
            self.timeseries_buckets[bucket_idx] += 1
    
    def _update_histogram(self, response_time: float):
        """更新响应时间直方图"""
        for i, (low, high, count) in enumerate(self.histogram_buckets):
            if low <= response_time < high:
                self.histogram_buckets[i] = (low, high, count + 1)
                break
```

### 1.3 TUI 渲染器

```python
# pwperf/tui/renderer.py

from rich.console import Console
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.table import Table
from rich.text import Text
import threading
import queue
import time
import sys
import select

class TUIRenderer:
    """TUI 实时渲染器"""
    
    def __init__(self, 
                 result_queue: queue.Queue,
                 total_duration: int,
                 target_url: str,
                 fps: int = 16,
                 disable_color: bool = False):
        self.queue = result_queue
        self.total_duration = total_duration
        self.target_url = target_url
        self.fps = fps
        self.console = Console(color_system=None if disable_color else "auto")
        
        self.aggregator = TUIAggregator()
        self.running = True
        self.start_time = time.time()
        
    def run(self):
        """在主线程中运行 TUI"""
        try:
            with Live(
                self._build_layout(),
                console=self.console,
                refresh_per_second=self.fps,
                screen=True
            ) as live:
                while self.running:
                    # 1. 消费结果
                    self._consume_results()
                    
                    # 2. 更新自动时间尺度
                    elapsed = time.time() - self.start_time
                    self.aggregator.update_auto_timescale(elapsed, self.total_duration)
                    
                    # 3. 更新布局
                    live.update(self._build_layout())
                    
                    # 4. 处理键盘输入（非阻塞）
                    self._handle_input()
                    
                    # 5. 检查是否完成
                    if elapsed >= self.total_duration:
                        break
                    
                    time.sleep(1 / self.fps)
        
        except KeyboardInterrupt:
            pass
        finally:
            self.running = False
            self._print_summary()
    
    def _consume_results(self):
        """从队列消费所有可用结果"""
        consumed = 0
        while not self.queue.empty() and consumed < 1000:  # 限制单次消费数量
            try:
                result = self.queue.get_nowait()
                self.aggregator.add_result(result)
                consumed += 1
            except queue.Empty:
                break
    
    def _handle_input(self):
        """处理键盘输入（非阻塞）"""
        # 仅在 Unix 系统上支持
        if sys.platform == 'win32':
            return
        
        # 非阻塞检查是否有输入
        if select.select([sys.stdin], [], [], 0)[0]:
            key = sys.stdin.read(1)
            
            if key == '+':
                self.aggregator.zoom_in()
            elif key == '-':
                self.aggregator.zoom_out()
            elif key == 'a':
                self.aggregator.toggle_auto_timescale()
            elif key == 'q':
                self.running = False
    
    def _build_layout(self) -> Layout:
        """构建 TUI 布局"""
        layout = Layout()
        
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3)
        )
        
        # Header
        layout["header"].update(self._build_header())
        
        # Body
        layout["body"].split_row(
            Layout(name="left"),
            Layout(name="right")
        )
        
        layout["body"]["left"].split_column(
            Layout(name="stats", size=12),
            Layout(name="timeseries")
        )
        
        layout["body"]["right"].split_column(
            Layout(name="status", size=12),
            Layout(name="histogram")
        )
        
        layout["body"]["left"]["stats"].update(self._build_stats_panel())
        layout["body"]["left"]["timeseries"].update(self._build_timeseries_panel())
        layout["body"]["right"]["status"].update(self._build_status_panel())
        layout["body"]["right"]["histogram"].update(self._build_histogram_panel())
        
        # Footer
        layout["footer"].update(self._build_footer())
        
        return layout
    
    def _build_header(self) -> Panel:
        """构建顶部进度条"""
        elapsed = time.time() - self.start_time
        progress = min(elapsed / self.total_duration, 1.0)
        
        # 进度条
        bar_width = 40
        filled = int(bar_width * progress)
        bar = "█" * filled + "░" * (bar_width - filled)
        
        # 颜色
        if progress < 0.8:
            color = "green"
        elif progress < 0.95:
            color = "yellow"
        else:
            color = "red"
        
        text = Text()
        text.append(f"Pwperf - {self.target_url}\n", style="bold")
        text.append(f"Progress: ", style="white")
        text.append(bar, style=color)
        text.append(f" {elapsed:.0f}/{self.total_duration}s ({progress*100:.0f}%)", style="white")
        
        return Panel(text, border_style="blue")
    
    # ... 其他 _build_* 方法见下一部分
```

---

## 2. 文件结构

```
pwperf/
├── pwperf/
│   ├── tui/
│   │   ├── __init__.py
│   │   ├── models.py          # 数据模型
│   │   ├── aggregator.py      # 数据聚合器
│   │   ├── renderer.py        # TUI 渲染器
│   │   └── utils.py           # 工具函数（文件描述符监控等）
│   ├── cli.py                 # 修改：添加 TUI 相关参数
│   ├── runner.py              # 修改：集成 TUI
│   └── ...
```

---

## 3. 集成步骤

### 3.1 修改 cli.py

```python
# pwperf/cli.py

@click.option('--no-tui', is_flag=True, help='禁用 TUI，使用文本模式')
@click.option('--fps', type=int, default=16, help='TUI 刷新帧率')
@click.option('--disable-color', is_flag=True, help='禁用彩色输出')
def cli(..., no_tui, fps, disable_color):
    # 判断是否启用 TUI
    enable_tui = (
        not no_tui 
        and not debug 
        and sys.stdout.isatty() 
        and os.getenv('CI') != 'true'
    )
    
    runner = PerformanceRunner(
        ...,
        enable_tui=enable_tui,
        tui_fps=fps,
        tui_disable_color=disable_color
    )
```

### 3.2 修改 runner.py

```python
# pwperf/runner.py

class PerformanceRunner:
    def __init__(self, ..., enable_tui=True, tui_fps=16, tui_disable_color=False):
        self.enable_tui = enable_tui
        self.result_queue = queue.Queue() if enable_tui else None
        self.tui_config = {
            'fps': tui_fps,
            'disable_color': tui_disable_color
        }
    
    def run(self):
        if self.enable_tui:
            return self._run_with_tui()
        else:
            return self._run_without_tui()
    
    def _run_with_tui(self):
        from .tui.renderer import TUIRenderer
        
        # 启动 TUI 渲染器（在独立线程）
        tui = TUIRenderer(
            result_queue=self.result_queue,
            total_duration=self.duration,
            target_url=self.url,
            **self.tui_config
        )
        
        tui_thread = threading.Thread(target=tui.run, daemon=False)
        tui_thread.start()
        
        # 运行测试
        all_samples = asyncio.run(self._run_all_vusers_with_queue())
        
        # 等待 TUI 完成
        tui.running = False
        tui_thread.join(timeout=5)
        
        return StatsCalculator.calculate(all_samples)
```

---

## 4. 下一步行动

1. **创建 `pwperf/tui/` 目录结构**
2. **实现 `models.py`**
3. **实现 `aggregator.py`**
4. **实现 `renderer.py`**（分多个部分）
5. **修改 `runner.py` 和 `cli.py`**
6. **添加单元测试**
7. **手动测试与调优**

