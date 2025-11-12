"""TUI 数据聚合器"""
import time
import statistics
from collections import Counter, deque
from typing import List, Dict, Tuple, Union, Optional
from enum import Enum

from .models import RequestResult, ErrorResult, WindowStats, ErrorType


class TimeScale(Enum):
    """时间尺度枚举"""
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
    """TUI 数据聚合器"""
    
    # 时间尺度列表（从小到大）
    TIMESCALES = [
        TimeScale.MS_1,
        TimeScale.MS_10,
        TimeScale.MS_100,
        TimeScale.S_1,
        TimeScale.S_5,
        TimeScale.S_10,
    ]
    
    def __init__(self, timescale: TimeScale = TimeScale.S_10, auto_timescale: bool = True):
        """初始化聚合器

        Args:
            timescale: 初始时间尺度（默认 10 秒）
            auto_timescale: 是否自动调整时间尺度
        """
        self.timescale = timescale
        self.auto_timescale = auto_timescale
        
        # 存储所有结果（限制大小避免内存泄漏）
        self.all_results: deque = deque(maxlen=100000)
        
        # 状态码分布（全局累计）
        self.status_codes: Counter = Counter()
        
        # 错误分布（全局累计）
        self.errors: Counter = Counter()
        
        # 时间序列数据（32 个桶）
        self.timeseries_buckets: List[int] = [0] * 32
        
        # 响应时间直方图桶（6 个桶）
        self.histogram_buckets: List[int] = [0] * 6
        
        # 测试开始时间
        self.start_time = time.time()
    
    def add_result(self, result: Union[RequestResult, ErrorResult]) -> None:
        """添加一个结果
        
        Args:
            result: 请求结果或错误结果
        """
        self.all_results.append(result)
        
        if isinstance(result, RequestResult):
            # 更新状态码分布
            if result.status_code:
                self.status_codes[result.status_code] += 1
            
            # 更新时间序列
            self._update_timeseries(result)
            
            # 更新直方图
            if result.success:
                self._update_histogram(result)
        
        elif isinstance(result, ErrorResult):
            # 更新错误分布
            self.errors[result.error_type.value] += 1
    
    def get_window_stats(self) -> WindowStats:
        """获取时间窗口统计

        Returns:
            时间窗口统计数据
        """
        # 使用最新结果的时间戳作为 "now"，而不是 Python 的当前时间
        # 这样可以避免 JavaScript 和 Python 时钟不同步的问题
        if self.all_results:
            # 找到最新的时间戳（毫秒）
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000  # 转换为秒
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        # 过滤时间窗口内的结果
        window_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult)
            and r.timestamp / 1000 >= window_start
        ]
        
        if not window_results:
            return WindowStats(
                requests=0, success_count=0, error_count=0, success_rate=0.0,
                fastest=0.0, slowest=0.0, average=0.0, median=0.0,
                p90=0.0, p95=0.0, p99=0.0,
                total_bytes=0, rps=0.0
            )
        
        # 统计成功和失败
        success_results = [r for r in window_results if r.success]
        error_results = [r for r in window_results if not r.success]
        
        total_count = len(window_results)
        success_count = len(success_results)
        error_count = len(error_results)
        success_rate = success_count / total_count if total_count > 0 else 0.0
        
        # 响应时间统计（转换为秒）
        if success_results:
            response_times = [r.response_time / 1000 for r in success_results]
            fastest = min(response_times)
            slowest = max(response_times)
            average = statistics.mean(response_times)
            median = statistics.median(response_times)
            
            # 计算百分位数
            sorted_times = sorted(response_times)
            p90 = sorted_times[int(len(sorted_times) * 0.9)] if len(sorted_times) > 1 else sorted_times[0]
            p95 = sorted_times[int(len(sorted_times) * 0.95)] if len(sorted_times) > 1 else sorted_times[0]
            p99 = sorted_times[int(len(sorted_times) * 0.99)] if len(sorted_times) > 1 else sorted_times[0]
        else:
            fastest = slowest = average = median = p90 = p95 = p99 = 0.0
        
        # 数据量统计
        total_bytes = sum(r.data_bytes for r in window_results)
        
        # RPS 计算
        window_duration = self.timescale.seconds
        rps = total_count / window_duration if window_duration > 0 else 0.0
        
        # 其他指标平均值（转换为秒）
        fcp_values = [r.fcp / 1000 for r in success_results if r.fcp and r.fcp > 0]
        lcp_values = [r.lcp / 1000 for r in success_results if r.lcp and r.lcp > 0]
        tti_values = [r.tti / 1000 for r in success_results if r.tti and r.tti > 0]
        
        fcp_avg = statistics.mean(fcp_values) if fcp_values else 0.0
        lcp_avg = statistics.mean(lcp_values) if lcp_values else 0.0
        tti_avg = statistics.mean(tti_values) if tti_values else 0.0
        
        return WindowStats(
            requests=total_count,
            success_count=success_count,
            error_count=error_count,
            success_rate=success_rate,
            fastest=fastest,
            slowest=slowest,
            average=average,
            median=median,
            p90=p90,
            p95=p95,
            p99=p99,
            total_bytes=total_bytes,
            rps=rps,
            fcp_avg=fcp_avg,
            lcp_avg=lcp_avg,
            tti_avg=tti_avg
        )
    
    def get_status_distribution(self) -> List[Tuple[int, int, float]]:
        """获取状态码分布（降序）- 基于时间窗口

        Returns:
            [(状态码, 数量, 百分比), ...]
        """
        # 使用最新结果的时间戳作为 "now"
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        # 过滤时间窗口内的结果
        window_results = [
            r for r in self.all_results
            if isinstance(r, RequestResult)
            and r.timestamp / 1000 >= window_start
            and r.status_code is not None  # 修复：允许 status_code=0
        ]

        if not window_results:
            return []

        # 统计状态码
        status_counter = Counter(r.status_code for r in window_results)
        total = sum(status_counter.values())

        result = [
            (code, count, count / total)
            for code, count in status_counter.most_common()
        ]
        return result
    
    def get_error_distribution(self) -> List[Tuple[str, int, float]]:
        """获取错误分布（降序）- 基于时间窗口

        Returns:
            [(错误类型, 数量, 百分比), ...]
        """
        # 使用最新结果的时间戳作为 "now"
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        # 过滤时间窗口内的错误结果
        window_errors = [
            r for r in self.all_results
            if isinstance(r, ErrorResult)
            and r.timestamp / 1000 >= window_start
        ]

        if not window_errors:
            return []

        # 统计错误类型
        error_counter = Counter(r.error_type.value for r in window_errors)
        total = sum(error_counter.values())

        result = [
            (error_type, count, count / total)
            for error_type, count in error_counter.most_common()
        ]
        return result
    
    def get_timeseries_data(self) -> List[int]:
        """获取时间序列数据（32 个桶）
        
        Returns:
            32 个桶的请求数列表
        """
        return self.timeseries_buckets.copy()
    
    def get_histogram_data(self) -> List[Tuple[str, int]]:
        """获取响应时间直方图数据
        
        Returns:
            [(时间范围, 数量), ...]
        """
        labels = [
            "0-50ms",
            "50-100ms",
            "100-200ms",
            "200-500ms",
            "500ms-1s",
            "1s+"
        ]
        return list(zip(labels, self.histogram_buckets))
    
    def zoom_in(self) -> bool:
        """缩小时间尺度（放大）
        
        Returns:
            是否成功缩放
        """
        current_idx = self.TIMESCALES.index(self.timescale)
        if current_idx > 0:
            self.timescale = self.TIMESCALES[current_idx - 1]
            self.auto_timescale = False  # 手动调整后禁用自动模式
            return True
        return False
    
    def zoom_out(self) -> bool:
        """放大时间尺度（缩小）
        
        Returns:
            是否成功缩放
        """
        current_idx = self.TIMESCALES.index(self.timescale)
        if current_idx < len(self.TIMESCALES) - 1:
            self.timescale = self.TIMESCALES[current_idx + 1]
            self.auto_timescale = False  # 手动调整后禁用自动模式
            return True
        return False
    
    def toggle_auto_timescale(self) -> bool:
        """切换自动/手动时间尺度
        
        Returns:
            切换后的自动模式状态
        """
        self.auto_timescale = not self.auto_timescale
        return self.auto_timescale
    
    def update_auto_timescale(self, total_duration: int) -> None:
        """根据测试总时长自动更新时间尺度

        Args:
            total_duration: 测试总时长（秒）
        """
        if not self.auto_timescale:
            return

        # 调整策略：使用更大的时间窗口以显示更多数据
        # 时间窗口约为总时长的 1/3 到 1/2
        if total_duration <= 15:
            # 短测试：显示最近 5 秒
            self.timescale = TimeScale.S_5
        elif total_duration <= 60:
            # 中等测试：显示最近 10 秒
            self.timescale = TimeScale.S_10
        elif total_duration <= 300:
            # 长测试：显示最近 10 秒
            self.timescale = TimeScale.S_10
        else:
            # 超长测试：显示最近 10 秒
            self.timescale = TimeScale.S_10
    
    def _update_timeseries(self, result: RequestResult) -> None:
        """更新时间序列桶

        Args:
            result: 请求结果
        """
        # 使用最新结果的时间戳作为 "now"，而不是 Python 的当前时间
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds
        result_time = result.timestamp / 1000

        if result_time >= window_start:
            # 计算桶索引
            bucket_duration = self.timescale.seconds / 32
            bucket_idx = int((result_time - window_start) / bucket_duration)
            bucket_idx = min(bucket_idx, 31)  # 确保不超出范围

            # 重新计算所有桶（简化实现）
            self.timeseries_buckets = [0] * 32
            for r in self.all_results:
                if isinstance(r, RequestResult):
                    r_time = r.timestamp / 1000
                    if r_time >= window_start:
                        idx = int((r_time - window_start) / bucket_duration)
                        idx = min(idx, 31)
                        self.timeseries_buckets[idx] += 1
    
    def _update_histogram(self, result: RequestResult) -> None:
        """更新响应时间直方图桶

        Args:
            result: 请求结果
        """
        response_time = result.response_time

        # 确定桶索引
        if response_time < 50:
            bucket_idx = 0
        elif response_time < 100:
            bucket_idx = 1
        elif response_time < 200:
            bucket_idx = 2
        elif response_time < 500:
            bucket_idx = 3
        elif response_time < 1000:
            bucket_idx = 4
        else:
            bucket_idx = 5

        # 重新计算所有桶（简化实现）
        # 使用最新结果的时间戳作为 "now"，而不是 Python 的当前时间
        if self.all_results:
            latest_timestamp_ms = max(
                r.timestamp for r in self.all_results
                if isinstance(r, RequestResult)
            )
            now = latest_timestamp_ms / 1000
        else:
            now = time.time()

        window_start = now - self.timescale.seconds

        self.histogram_buckets = [0] * 6
        for r in self.all_results:
            if isinstance(r, RequestResult) and r.success:
                r_time = r.timestamp / 1000
                if r_time >= window_start:
                    rt = r.response_time
                    if rt < 50:
                        idx = 0
                    elif rt < 100:
                        idx = 1
                    elif rt < 200:
                        idx = 2
                    elif rt < 500:
                        idx = 3
                    elif rt < 1000:
                        idx = 4
                    else:
                        idx = 5
                    self.histogram_buckets[idx] += 1

