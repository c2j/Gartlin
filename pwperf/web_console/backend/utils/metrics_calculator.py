"""
实时性能指标计算器
负责计算并发数、响应时间、TPS 等关键指标
"""

import time
from collections import deque
from typing import Dict, List, Optional
import statistics


class RealtimeMetricsCalculator:
    """实时性能指标计算器"""

    def __init__(self, window_size: int = 200):
        """
        Args:
            window_size: 滑动窗口大小（最近 N 个样本）
        """
        self.window_size = window_size
        self.samples = []  # 所有样本
        self.start_time = None

    def reset(self):
        """重置计算器"""
        self.samples = []
        self.start_time = None

    def add_sample(self, sample: dict):
        """
        添加新样本
        Args:
            sample: {
                'timestamp': float,
                'success': bool,
                'response_time': float,  # 响应时间 (ms)
                'worker_id': int,
                ...
            }
        """
        if self.start_time is None:
            self.start_time = sample.get('timestamp', time.time())

        self.samples.append(sample)

        # 保持窗口大小
        if len(self.samples) > self.window_size:
            self.samples.pop(0)

    def calculate_concurrent_metrics(self, config_vusers: int) -> Dict[str, any]:
        """计算并发数指标"""
        # 当前 VU 数 = 配置的 VU 数（在固定 VU 测试中）
        current_vu = config_vusers

        # 活跃连接数 = 最近 1 秒内的样本数
        now = time.time()
        one_second_ago = now - 1
        recent_samples = [
            s for s in self.samples
            if s.get('timestamp', 0) >= one_second_ago and s.get('success', False)
        ]
        active_connections = len(recent_samples)

        # 计算趋势（与之前 10 秒平均对比）
        ten_seconds_ago = now - 10
        prev_samples = [
            s for s in self.samples
            if one_second_ago <= s.get('timestamp', 0) < ten_seconds_ago and s.get('success', False)
        ]

        if len(prev_samples) >= 10:
            trend = 'stable'
        else:
            trend = 'up' if active_connections > len(prev_samples) * 0.8 else 'down'

        return {
            'currentVU': current_vu,
            'activeConnections': active_connections,
            'maxVU': current_vu,
            'trend': trend
        }

    def calculate_response_time_metrics(self) -> Dict[str, float]:
        """计算响应时间指标"""
        # 提取有效样本
        valid_samples = [
            s.get('response_time', 0)
            for s in self.samples
            if s.get('success', False) and s.get('response_time', 0) > 0
        ]

        if not valid_samples:
            return {
                'p50': 0.0,
                'p90': 0.0,
                'p95': 0.0,
                'p99': 0.0,
                'avg': 0.0,
                'min': 0.0,
                'max': 0.0,
                'trend': 'stable'
            }

        # 排序用于计算百分位数
        sorted_times = sorted(valid_samples)
        n = len(sorted_times)

        # 计算百分位数
        def percentile(data: List[float], p: float) -> float:
            """计算百分位数"""
            index = int(p * len(data))
            if index >= len(data):
                index = len(data) - 1
            return data[index]

        p50_val = percentile(sorted_times, 0.50)
        p90_val = percentile(sorted_times, 0.90)
        p95_val = percentile(sorted_times, 0.95)
        p99_val = percentile(sorted_times, 0.99)

        # 计算趋势
        recent_times = valid_samples[-20:] if len(valid_samples) >= 20 else valid_times
        if len(valid_samples) >= 40:
            prev_avg = statistics.mean(valid_samples[-40:-20])
            curr_avg = statistics.mean(recent_times)
            diff_pct = (curr_avg - prev_avg) / prev_avg * 100 if prev_avg > 0 else 0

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
            'avg': statistics.mean(valid_samples),
            'min': min(valid_samples),
            'max': max(valid_samples),
            'trend': trend
        }

    def calculate_tps_metrics(self) -> Dict[str, float]:
        """计算 TPS (Transactions Per Second) 指标"""
        if not self.samples or not self.start_time:
            return {
                'current': 0.0,
                'avg': 0.0,
                'peak': 0.0,
                'trend': 'stable'
            }

        now = time.time()
        elapsed_seconds = now - self.start_time

        if elapsed_seconds <= 0:
            return {
                'current': 0.0,
                'avg': 0.0,
                'peak': 0.0,
                'trend': 'stable'
            }

        # 总样本数
        total_samples = len([s for s in self.samples if s.get('success', False)])

        # 平均 TPS
        avg_tps = total_samples / elapsed_seconds

        # 当前 TPS = 最近 1 秒内的样本数
        one_second_ago = now - 1
        current_samples = len([
            s for s in self.samples
            if s.get('timestamp', 0) >= one_second_ago and s.get('success', False)
        ])
        current_tps = current_samples  # 1 秒内的样本数就是 TPS

        # 峰值 TPS（简化：取平均 TPS 和当前 TPS 的最大值）
        peak_tps = max(current_tps, avg_tps)

        # 计算趋势
        ten_seconds_ago = now - 10
        ten_second_samples = len([
            s for s in self.samples
            if ten_seconds_ago <= s.get('timestamp', 0) < one_second_ago and s.get('success', False)
        ])
        prev_tps = ten_second_samples / 10  # 10 秒的平均 TPS

        if prev_tps > 0:
            diff_pct = (current_tps - prev_tps) / prev_tps * 100
            if diff_pct > 5:
                trend = 'up'
            elif diff_pct < -5:
                trend = 'down'
            else:
                trend = 'stable'
        else:
            trend = 'up' if current_tps > 0 else 'stable'

        return {
            'current': current_tps,
            'avg': avg_tps,
            'peak': peak_tps,
            'trend': trend
        }

    def get_realtime_data(self, test_id: str, config: Dict[str, any]) -> Dict[str, any]:
        """获取所有实时数据"""
        if not self.samples:
            elapsed = 0
        else:
            elapsed = self.samples[-1].get('timestamp', time.time()) - self.start_time

        return {
            'testId': test_id,
            'timestamp': time.time(),
            'elapsed': elapsed,
            'total': config.get('duration', 0),
            'concurrentMetrics': self.calculate_concurrent_metrics(config.get('vusers', 0)),
            'responseTimeMetrics': self.calculate_response_time_metrics(),
            'tpsMetrics': self.calculate_tps_metrics()
        }
