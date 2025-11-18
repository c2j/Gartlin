"""TUI 渲染器"""
import time
import threading
import queue
import sys
import select
import json
from datetime import datetime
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
        url: str = "",
        vusers: int = 1,
        total_requests: Optional[int] = None,
        duration: Optional[int] = None,
        fps: int = 16,
        disable_color: bool = False
    ):
        """初始化渲染器

        Args:
            result_queue: 结果队列（线程安全的 queue.Queue）
            url: 测试 URL
            vusers: 虚拟用户数
            total_requests: 总请求数（固定次数模式）
            duration: 测试时长（持续时长模式）
            fps: 渲染帧率
            disable_color: 是否禁用颜色
        """
        self.result_queue = result_queue
        self.url = url
        self.vusers = vusers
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
        self.is_paused = False  # 暂停状态
        self.footer_message: Optional[str] = None  # 自定义 Footer 消息

        # 线程
        self.thread: Optional[threading.Thread] = None
        self.keyboard_thread: Optional[threading.Thread] = None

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

        # 启动键盘监听线程（仅在支持的平台上）
        if sys.stdin.isatty():
            self.keyboard_thread = threading.Thread(target=self._keyboard_listener, daemon=True)
            self.keyboard_thread.start()
            self.logger.info(f"键盘监听线程已启动: {self.keyboard_thread.name}")

    def stop(self) -> None:
        """停止渲染器"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
        if self.keyboard_thread:
            self.keyboard_thread.join(timeout=0.5)
    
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

                # 如果未暂停，消费队列中的结果
                if not self.is_paused:
                    consumed = self._consume_results()

                    # 每 10 帧记录一次日志
                    if frame_count % 10 == 0:
                        self.logger.debug(
                            f"Frame {frame_count}: consumed={consumed}, "
                            f"total_consumed={self.total_consumed}, "
                            f"queue_size={self.result_queue.qsize()}, "
                            f"success={self.total_success}, errors={self.total_errors}"
                        )

                # 更新布局（即使暂停也要更新，以显示暂停状态）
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

        # 6 面板布局
        layout.split_column(
            Layout(name="header", size=3),           # 1. Header
            Layout(name="stats", size=10),           # 2. Real-time Statistics
            Layout(name="charts", size=12),          # 3-4. Charts
            Layout(name="total", size=10),           # 5. Total Statistics
            Layout(name="footer", size=3)            # 6. Footer
        )

        # 图表区域：左右分栏
        layout["charts"].split_row(
            Layout(name="histogram", ratio=1),
            Layout(name="timeseries", ratio=1)
        )

        # 填充各个区域
        layout["header"].update(self._build_header())
        layout["stats"].update(self._build_stats_panel())
        layout["histogram"].update(self._build_histogram_panel())
        layout["timeseries"].update(self._build_timeseries_panel())
        layout["total"].update(self._build_total_stats_panel())
        layout["footer"].update(self._build_footer())

        return layout
    
    def _build_header(self) -> Panel:
        """构建 Header（测试信息）

        Returns:
            Header 面板
        """
        elapsed = int(time.time() - self.start_time)

        # 第一行：标题和 URL
        title_line = f"[bold]Pwperf Performance Test[/bold] - {self.url}"

        # 第二行：VUs, Duration, Elapsed, Remaining, Progress
        info_parts = []
        info_parts.append(f"VUs: {self.vusers}")

        if self.duration:
            remaining = max(0, self.duration - elapsed)
            progress_pct = min(100, (elapsed / self.duration) * 100)
            info_parts.append(f"Duration: {self.duration}s")
            info_parts.append(f"Elapsed: {elapsed}s")
            info_parts.append(f"Remaining: {remaining}s")
            info_parts.append(f"Progress: {progress_pct:.1f}%")
        elif self.total_requests:
            progress_pct = (self.completed_requests / self.total_requests * 100) if self.total_requests > 0 else 0
            info_parts.append(f"Requests: {self.completed_requests}/{self.total_requests}")
            info_parts.append(f"Elapsed: {elapsed}s")
            info_parts.append(f"Progress: {progress_pct:.1f}%")
        else:
            info_parts.append(f"Elapsed: {elapsed}s")

        info_line = " | ".join(info_parts)

        # 组合两行
        content = f"{title_line}\n{info_line}"
        text = Text.from_markup(content)

        return Panel(text, border_style="blue", style="on blue")
    
    def _build_stats_panel(self) -> Panel:
        """构建统计面板（参考 pwperf-js）

        Returns:
            统计面板
        """
        stats = self.aggregator.get_window_stats()

        # 7 列表格：Metric | P50 | P90 | P95 | Mean | Min | Max
        table = Table(show_header=True, box=box.SIMPLE, padding=(0, 1))
        table.add_column("Metric", style="cyan", no_wrap=True)
        table.add_column("P50", style="green", justify="right")
        table.add_column("P90", style="yellow", justify="right")
        table.add_column("P95", style="magenta", justify="right")
        table.add_column("Mean", style="blue", justify="right")
        table.add_column("Min", style="green", justify="right")
        table.add_column("Max", style="red", justify="right")

        # 如果没有数据
        if stats.requests == 0:
            table.add_row("No data yet...", "-", "-", "-", "-", "-", "-")
            return Panel(table, title="📊 Real-time Statistics (Last 10s)", border_style="cyan")

        # 5 个核心指标：Response Time, TTFB, FCP, LCP, TTI
        # Response Time (毫秒，2 位小数)
        table.add_row(
            "Response Time",
            f"{stats.median * 1000:.2f}",
            f"{stats.p90 * 1000:.2f}",
            f"{stats.p95 * 1000:.2f}",
            f"{stats.average * 1000:.2f}",
            f"{stats.fastest * 1000:.2f}",
            f"{stats.slowest * 1000:.2f}"
        )

        # TTFB (Server Response Time)
        if stats.ttfb_mean > 0:
            table.add_row(
                "TTFB",
                f"{stats.ttfb_p50 * 1000:.2f}",
                f"{stats.ttfb_p90 * 1000:.2f}",
                f"{stats.ttfb_p95 * 1000:.2f}",
                f"{stats.ttfb_mean * 1000:.2f}",
                f"{stats.ttfb_min * 1000:.2f}",
                f"{stats.ttfb_max * 1000:.2f}"
            )
        else:
            table.add_row("TTFB", "-", "-", "-", "-", "-", "-")

        # FCP
        if stats.fcp_mean > 0:
            table.add_row(
                "FCP",
                f"{stats.fcp_p50 * 1000:.2f}",
                f"{stats.fcp_p90 * 1000:.2f}",
                f"{stats.fcp_p95 * 1000:.2f}",
                f"{stats.fcp_mean * 1000:.2f}",
                f"{stats.fcp_min * 1000:.2f}",
                f"{stats.fcp_max * 1000:.2f}"
            )
        else:
            table.add_row("FCP", "-", "-", "-", "-", "-", "-")

        # LCP
        if stats.lcp_mean > 0:
            table.add_row(
                "LCP",
                f"{stats.lcp_p50 * 1000:.2f}",
                f"{stats.lcp_p90 * 1000:.2f}",
                f"{stats.lcp_p95 * 1000:.2f}",
                f"{stats.lcp_mean * 1000:.2f}",
                f"{stats.lcp_min * 1000:.2f}",
                f"{stats.lcp_max * 1000:.2f}"
            )
        else:
            table.add_row("LCP", "-", "-", "-", "-", "-", "-")

        # TTI
        if stats.tti_mean > 0:
            table.add_row(
                "TTI",
                f"{stats.tti_p50 * 1000:.2f}",
                f"{stats.tti_p90 * 1000:.2f}",
                f"{stats.tti_p95 * 1000:.2f}",
                f"{stats.tti_mean * 1000:.2f}",
                f"{stats.tti_min * 1000:.2f}",
                f"{stats.tti_max * 1000:.2f}"
            )
        else:
            table.add_row("TTI", "-", "-", "-", "-", "-", "-")

        timescale_label = self.aggregator.timescale.label
        return Panel(table, title=f"📊 Real-time Statistics (Last {timescale_label})", border_style="cyan")
    

    
    def _build_timeseries_panel(self) -> Panel:
        """构建时间序列面板（参考 pwperf-js）

        Returns:
            时间序列面板
        """
        timeseries = self.aggregator.get_timeseries_data()
        max_value = max(timeseries) if timeseries else 1

        # 创建表格来显示图表
        table = Table(show_header=False, box=None, padding=(0, 0))
        table.add_column("Content", style="yellow")

        # 简单的条形图（60 个数据点）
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

            # 添加说明：显示最大值
            info_text = f"Max: {max_value} req/s"
            table.add_row(Text(info_text, style="dim"))
        else:
            table.add_row("No data yet...")

        return Panel(
            table,
            title="📉 Requests per Second (Last 60s)",
            border_style="cyan"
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

        return Panel(
            table,
            title="Response Time Histogram (X: Time Range, Y: Request Count)",
            border_style="blue"
        )

    def _build_total_stats_panel(self) -> Panel:
        """构建总体统计面板（参考 pwperf-js）

        Returns:
            总体统计面板
        """
        total_stats = self.aggregator.get_total_stats()

        # 7 列表格：Metric | Total | Success | Failed | Min | Max | Avg
        table = Table(show_header=True, box=box.SIMPLE, padding=(0, 1))
        table.add_column("Metric", style="cyan", no_wrap=True)
        table.add_column("Total", style="white", justify="right")
        table.add_column("Success", style="green", justify="right")
        table.add_column("Failed", style="red", justify="right")
        table.add_column("Min", style="green", justify="right")
        table.add_column("Max", style="yellow", justify="right")
        table.add_column("Avg", style="blue", justify="right")

        # 第一行：Total Requests
        table.add_row(
            "Total Requests",
            str(self.total_consumed),
            str(self.total_success),
            str(self.total_errors),
            "-",
            "-",
            "-"
        )

        # Response Time
        if total_stats.response_time_avg > 0:
            table.add_row(
                "Response Time",
                str(self.total_consumed),
                "-",
                "-",
                f"{total_stats.response_time_min * 1000:.1f}ms",
                f"{total_stats.response_time_max * 1000:.1f}ms",
                f"{total_stats.response_time_avg * 1000:.1f}ms"
            )

        # TTFB (Server Response Time)
        if total_stats.server_response_avg > 0:
            table.add_row(
                "TTFB",
                "-",
                "-",
                "-",
                f"{total_stats.server_response_min * 1000:.1f}ms",
                f"{total_stats.server_response_max * 1000:.1f}ms",
                f"{total_stats.server_response_avg * 1000:.1f}ms"
            )

        # FCP
        if total_stats.fcp_avg > 0:
            table.add_row(
                "FCP",
                "-",
                "-",
                "-",
                f"{total_stats.fcp_min * 1000:.1f}ms",
                f"{total_stats.fcp_max * 1000:.1f}ms",
                f"{total_stats.fcp_avg * 1000:.1f}ms"
            )

        # LCP
        if total_stats.lcp_avg > 0:
            table.add_row(
                "LCP",
                "-",
                "-",
                "-",
                f"{total_stats.lcp_min * 1000:.1f}ms",
                f"{total_stats.lcp_max * 1000:.1f}ms",
                f"{total_stats.lcp_avg * 1000:.1f}ms"
            )

        # Finish Time (使用 Load 作为替代)
        if total_stats.load_avg > 0:
            table.add_row(
                "Finish Time",
                "-",
                "-",
                "-",
                f"{total_stats.load_min * 1000:.1f}ms",
                f"{total_stats.load_max * 1000:.1f}ms",
                f"{total_stats.load_avg * 1000:.1f}ms"
            )

        # 如果没有数据，显示提示
        if table.row_count == 0:
            table.add_row("No data yet...", "-", "-", "-", "-", "-", "-")

        return Panel(table, title="📊 Total Requests Statistics", border_style="cyan")

    def _build_footer(self) -> Panel:
        """构建 Footer（键盘快捷键，参考 pwperf-js）

        Returns:
            Footer 面板
        """
        # 如果有自定义消息，显示自定义消息
        if self.footer_message:
            text = Text.from_markup(self.footer_message)
        else:
            # 参考 pwperf-js: "💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot"
            if self.is_paused:
                footer_text = "⏸️  [bold yellow]PAUSED[/] - Press [bold cyan]'r'[/] to resume | [bold cyan]'q'[/] to quit"
            else:
                footer_text = "💡 Press [bold cyan]'q'[/] to quit | [bold cyan]'p'[/] to pause | [bold cyan]'r'[/] to resume | [bold cyan]'s'[/] to save snapshot"
            text = Text.from_markup(footer_text)

        return Panel(text, border_style="blue", style="on blue")

    def _keyboard_listener(self) -> None:
        """键盘监听线程（监听 p/r/s 键）"""
        import termios
        import tty

        # 保存原始终端设置
        old_settings = termios.tcgetattr(sys.stdin)

        try:
            # 设置终端为原始模式（非阻塞）
            tty.setcbreak(sys.stdin.fileno())

            while self.running:
                # 使用 select 检查是否有输入（超时 0.1 秒）
                if sys.platform != 'win32':
                    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
                    if rlist:
                        key = sys.stdin.read(1).lower()
                        self._handle_key(key)
                else:
                    # Windows 不支持 select，使用简单的阻塞读取
                    # 注意：这在 Windows 上可能不工作
                    time.sleep(0.1)
        except Exception as e:
            self.logger.error(f"键盘监听错误: {e}")
        finally:
            # 恢复终端设置
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

    def _handle_key(self, key: str) -> None:
        """处理键盘输入

        Args:
            key: 按键字符
        """
        if key == 'p':
            self.is_paused = True
            self.logger.info("⏸️  已暂停")
        elif key == 'r':
            self.is_paused = False
            self.footer_message = None
            self.logger.info("▶️  已恢复")
        elif key == 's':
            self._save_snapshot()
        elif key == 'q':
            self.logger.info("用户按下 'q'，退出...")
            self.running = False

    def _save_snapshot(self) -> None:
        """保存当前结果快照到 JSON 文件"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            filename = f"pwperf-snapshot-{timestamp}.json"

            # 收集所有结果
            all_results = []
            for result in self.aggregator.all_results:
                if isinstance(result, RequestResult):
                    all_results.append({
                        'timestamp': result.timestamp,
                        'worker_id': result.worker_id,
                        'success': result.success,
                        'status_code': result.status_code,
                        'response_time': result.response_time,
                        'fcp': result.fcp,
                        'lcp': result.lcp,
                        'tti': result.tti,
                        'dom_content_loaded': result.dom_content_loaded,
                        'load': result.load,
                        'data_bytes': result.data_bytes,
                        'server_response_time': result.server_response_time,
                        'network_time': result.network_time,
                        'finish_time': result.finish_time
                    })
                elif isinstance(result, ErrorResult):
                    all_results.append({
                        'timestamp': result.timestamp,
                        'worker_id': result.worker_id,
                        'error_type': result.error_type.value,
                        'error_message': result.error_message,
                        'response_time': result.response_time
                    })

            # 获取统计信息
            window_stats = self.aggregator.get_window_stats()
            total_stats = self.aggregator.get_total_stats()

            snapshot = {
                'timestamp': datetime.now().isoformat(),
                'config': {
                    'url': self.url,
                    'vusers': self.vusers,
                    'total_requests': self.total_requests,
                    'duration': self.duration
                },
                'results': all_results,
                'summary': {
                    'total_samples': len(all_results),
                    'total_success': self.total_success,
                    'total_errors': self.total_errors,
                    'success_rate': self.total_success / len(all_results) if all_results else 0,
                    'window_stats': {
                        'requests': window_stats.requests,
                        'success_count': window_stats.success_count,
                        'error_count': window_stats.error_count,
                        'success_rate': window_stats.success_rate,
                        'response_time': {
                            'fastest': window_stats.fastest,
                            'slowest': window_stats.slowest,
                            'average': window_stats.average,
                            'median': window_stats.median,
                            'p90': window_stats.p90,
                            'p95': window_stats.p95,
                            'p99': window_stats.p99
                        }
                    },
                    'total_stats': {
                        'response_time': {
                            'min': total_stats.response_time_min,
                            'max': total_stats.response_time_max,
                            'avg': total_stats.response_time_avg
                        }
                    }
                }
            }

            # 写入文件
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(snapshot, f, indent=2, ensure_ascii=False)

            self.footer_message = f"✅ Snapshot saved to [bold green]{filename}[/]"
            self.logger.info(f"✅ 快照已保存到 {filename}")

            # 3 秒后恢复默认 Footer
            def reset_footer():
                time.sleep(3)
                self.footer_message = None

            threading.Thread(target=reset_footer, daemon=True).start()

        except Exception as e:
            self.footer_message = f"❌ Failed to save snapshot: {str(e)}"
            self.logger.error(f"保存快照失败: {e}")

            # 3 秒后恢复默认 Footer
            def reset_footer():
                time.sleep(3)
                self.footer_message = None

            threading.Thread(target=reset_footer, daemon=True).start()
