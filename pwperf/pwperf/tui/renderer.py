"""TUI 渲染器"""
import time
import threading
import queue
from typing import Optional, Union
from collections import deque

from rich.console import Console
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.table import Table
from rich.text import Text
from rich import box

from .models import RequestResult, ErrorResult
from .aggregator import TUIAggregator, TimeScale
from .logger import get_logger


class TUIRenderer:
    """TUI 渲染器"""

    def __init__(
        self,
        result_queue: queue.Queue,
        total_requests: Optional[int] = None,
        duration: Optional[int] = None,
        fps: int = 16,
        disable_color: bool = False
    ):
        """初始化渲染器

        Args:
            result_queue: 结果队列（线程安全的 queue.Queue）
            total_requests: 总请求数（固定次数模式）
            duration: 测试时长（持续时长模式）
            fps: 渲染帧率
            disable_color: 是否禁用颜色
        """
        self.result_queue = result_queue
        self.total_requests = total_requests
        self.duration = duration
        self.fps = fps
        self.disable_color = disable_color
        
        # 聚合器
        self.aggregator = TUIAggregator()

        # 控制台
        self.console = Console(color_system=None if disable_color else "auto")

        # 运行状态
        self.running = False
        self.start_time = time.time()
        self.completed_requests = 0

        # 线程
        self.thread: Optional[threading.Thread] = None

        # 日志
        self.logger = get_logger(enable=True)
        self.logger.info("=" * 60)
        self.logger.info("TUIRenderer 初始化")
        self.logger.info(f"  total_requests: {total_requests}")
        self.logger.info(f"  duration: {duration}")
        self.logger.info(f"  fps: {fps}")
        self.logger.info(f"  queue: {result_queue}")
        self.logger.info(f"  queue.qsize(): {result_queue.qsize()}")
        self.logger.info("=" * 60)

        # 统计计数器
        self.total_consumed = 0
        self.total_success = 0
        self.total_errors = 0
    
    def start(self) -> None:
        """启动渲染器（在独立线程中）"""
        self.logger.info("TUIRenderer.start() 被调用")
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        self.logger.info(f"TUI 渲染线程已启动: {self.thread.name}")
    
    def stop(self) -> None:
        """停止渲染器"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
    
    def _run(self) -> None:
        """运行渲染循环"""
        self.logger.info("TUI 渲染循环开始")
        frame_duration = 1.0 / self.fps
        frame_count = 0

        with Live(
            self._build_layout(),
            console=self.console,
            refresh_per_second=self.fps,
            screen=True
        ) as live:
            while self.running:
                frame_start = time.time()
                frame_count += 1

                # 消费队列中的结果
                consumed = self._consume_results()

                # 每 10 帧记录一次日志
                if frame_count % 10 == 0:
                    self.logger.debug(
                        f"Frame {frame_count}: consumed={consumed}, "
                        f"total_consumed={self.total_consumed}, "
                        f"queue_size={self.result_queue.qsize()}, "
                        f"success={self.total_success}, errors={self.total_errors}"
                    )

                # 更新布局
                live.update(self._build_layout())

                # 控制帧率
                elapsed = time.time() - frame_start
                sleep_time = max(0, frame_duration - elapsed)
                time.sleep(sleep_time)

        self.logger.info(f"TUI 渲染循环结束: total_frames={frame_count}, total_consumed={self.total_consumed}")
    
    def _consume_results(self, max_batch: int = 1000) -> int:
        """从队列中消费结果

        Args:
            max_batch: 每帧最多消费的结果数

        Returns:
            本次消费的结果数
        """
        consumed = 0
        while consumed < max_batch:
            try:
                # 非阻塞获取
                result = self.result_queue.get_nowait()

                # 记录详细日志（仅前 5 个结果）
                if self.total_consumed < 5:
                    self.logger.info(f"消费结果 #{self.total_consumed + 1}: {result}")

                # 添加到聚合器
                self.aggregator.add_result(result)
                self.completed_requests += 1
                consumed += 1
                self.total_consumed += 1

                # 统计成功/失败
                if isinstance(result, RequestResult) and result.success:
                    self.total_success += 1
                elif isinstance(result, ErrorResult):
                    self.total_errors += 1

            except queue.Empty:
                # 队列为空
                break
            except Exception as e:
                self.logger.exception(f"消费结果时出错: {e}")
                break

        return consumed
    
    def _build_layout(self) -> Layout:
        """构建布局
        
        Returns:
            Rich Layout 对象
        """
        layout = Layout()
        
        # 顶部：进度条
        layout.split_column(
            Layout(name="progress", size=3),
            Layout(name="main"),
            Layout(name="bottom", size=12)
        )
        
        # 中部：左右分栏
        layout["main"].split_row(
            Layout(name="stats", ratio=1),
            Layout(name="status", ratio=1)
        )
        
        # 底部：左右分栏
        layout["bottom"].split_row(
            Layout(name="timeseries", ratio=1),
            Layout(name="histogram", ratio=1)
        )
        
        # 填充各个区域
        layout["progress"].update(self._build_progress())
        layout["stats"].update(self._build_stats_panel())
        layout["status"].update(self._build_status_panel())
        layout["timeseries"].update(self._build_timeseries_panel())
        layout["histogram"].update(self._build_histogram_panel())
        
        return layout
    
    def _build_progress(self) -> Panel:
        """构建进度条
        
        Returns:
            进度条面板
        """
        elapsed = time.time() - self.start_time
        
        if self.total_requests:
            # 固定次数模式
            progress = Progress(
                TextColumn("[bold blue]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TextColumn("({task.completed}/{task.total})"),
                TimeRemainingColumn(),
            )
            task = progress.add_task(
                "Progress",
                total=self.total_requests,
                completed=self.completed_requests
            )
            return Panel(progress, title="Progress", border_style="blue")
        
        elif self.duration:
            # 持续时长模式
            progress = Progress(
                TextColumn("[bold blue]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TextColumn("({task.completed:.0f}s/{task.total}s)"),
            )
            task = progress.add_task(
                "Duration",
                total=self.duration,
                completed=min(elapsed, self.duration)
            )
            return Panel(progress, title="Progress", border_style="blue")
        
        else:
            # 无限模式
            text = Text(f"Running... {elapsed:.1f}s", style="bold blue")
            return Panel(text, title="Progress", border_style="blue")
    
    def _build_stats_panel(self) -> Panel:
        """构建统计面板
        
        Returns:
            统计面板
        """
        stats = self.aggregator.get_window_stats()
        
        table = Table(show_header=False, box=box.SIMPLE, padding=(0, 1))
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        # 时间窗口
        timescale_label = self.aggregator.timescale.label
        auto_indicator = " [AUTO]" if self.aggregator.auto_timescale else ""
        table.add_row("Window", f"{timescale_label}{auto_indicator}")
        
        # 请求数
        table.add_row("Requests", f"{stats.requests}")
        table.add_row("Success", f"{stats.success_count} ({stats.success_rate:.1%})")
        table.add_row("Errors", f"{stats.error_count}")
        
        # 响应时间
        table.add_row("Fastest", f"{stats.fastest:.3f}s")
        table.add_row("Slowest", f"{stats.slowest:.3f}s")
        table.add_row("Average", f"{stats.average:.3f}s")
        table.add_row("Median", f"{stats.median:.3f}s")
        table.add_row("P90", f"{stats.p90:.3f}s")
        table.add_row("P95", f"{stats.p95:.3f}s")
        table.add_row("P99", f"{stats.p99:.3f}s")
        
        # RPS 和数据量
        table.add_row("RPS", f"{stats.rps:.2f}")
        data_mb = stats.total_bytes / 1024 / 1024
        table.add_row("Data", f"{data_mb:.2f} MB")
        
        # 其他指标
        if stats.fcp_avg > 0:
            table.add_row("FCP", f"{stats.fcp_avg:.3f}s")
        if stats.lcp_avg > 0:
            table.add_row("LCP", f"{stats.lcp_avg:.3f}s")
        if stats.tti_avg > 0:
            table.add_row("TTI", f"{stats.tti_avg:.3f}s")
        
        return Panel(table, title=f"Stats (past {timescale_label})", border_style="cyan")
    
    def _build_status_panel(self) -> Panel:
        """构建状态码和错误分布面板

        Returns:
            状态码和错误分布面板
        """
        # 状态码分布
        status_dist = self.aggregator.get_status_distribution()

        status_table = Table(show_header=True, box=box.SIMPLE, padding=(0, 1))
        status_table.add_column("Code", style="yellow")
        status_table.add_column("Count", style="green", justify="right")
        status_table.add_column("%", style="blue", justify="right")

        for code, count, pct in status_dist[:5]:  # 只显示前 5 个
            status_table.add_row(str(code), str(count), f"{pct:.1%}")
        
        # 错误分布
        error_dist = self.aggregator.get_error_distribution()
        error_table = Table(show_header=True, box=box.SIMPLE, padding=(0, 1))
        error_table.add_column("Error", style="red")
        error_table.add_column("Count", style="green")
        error_table.add_column("%", style="blue")
        
        for error_type, count, pct in error_dist[:5]:  # 只显示前 5 个
            error_table.add_row(error_type, str(count), f"{pct:.1%}")
        
        # 组合两个表格
        combined = Table.grid(padding=(0, 0))
        combined.add_row(Panel(status_table, title="Status Codes", border_style="yellow"))
        combined.add_row(Panel(error_table, title="Errors", border_style="red"))
        
        return Panel(combined, title="Distribution", border_style="magenta")
    
    def _build_timeseries_panel(self) -> Panel:
        """构建时间序列面板

        Returns:
            时间序列面板
        """
        timeseries = self.aggregator.get_timeseries_data()
        max_value = max(timeseries) if timeseries else 1

        # 创建表格来显示图表
        table = Table(show_header=False, box=None, padding=(0, 0))
        table.add_column("Content", style="green")

        # 简单的条形图
        bars = []
        for value in timeseries:
            if max_value > 0:
                bar_height = int((value / max_value) * 8)  # 8 个高度级别
            else:
                bar_height = 0

            # Unicode 条形字符
            bar_chars = [" ", "▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
            bars.append(bar_chars[bar_height])

        # 添加图表
        if bars:
            bar_text = "".join(bars)
            table.add_row(bar_text)

            # 添加说明：显示最大值和数据点数
            info_text = f"Max: {max_value} req/s  |  {len(timeseries)} data points"
            table.add_row(Text(info_text, style="dim"))
        else:
            table.add_row("No data yet...")

        timescale_label = self.aggregator.timescale.label
        return Panel(
            table,
            title=f"Requests / past {timescale_label}",
            border_style="green"
        )
    
    def _build_histogram_panel(self) -> Panel:
        """构建响应时间直方图面板

        Returns:
            响应时间直方图面板
        """
        histogram = self.aggregator.get_histogram_data()

        if not histogram:
            # 没有数据时显示提示
            empty_table = Table(show_header=False, box=None, padding=(0, 0))
            empty_table.add_column("Content")
            empty_table.add_row("No data yet...")
            return Panel(empty_table, title="Response Time Histogram", border_style="blue")

        max_value = max(count for _, count in histogram)
        total_count = sum(count for _, count in histogram)

        table = Table(show_header=True, box=box.SIMPLE, padding=(0, 1))
        table.add_column("Range", style="cyan")
        table.add_column("Bar", style="green", no_wrap=True)
        table.add_column("Count", style="yellow", justify="right")
        table.add_column("%", style="blue", justify="right")

        for label, count in histogram:
            if max_value > 0:
                bar_width = int((count / max_value) * 15)  # 15 个字符宽度
            else:
                bar_width = 0

            bar = "█" * bar_width
            pct = (count / total_count * 100) if total_count > 0 else 0
            table.add_row(label, bar, str(count), f"{pct:.1f}")

        return Panel(table, title="Response Time Histogram", border_style="blue")

