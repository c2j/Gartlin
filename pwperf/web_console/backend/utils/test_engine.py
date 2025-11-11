"""
测试引擎模拟器
用于生成模拟的性能测试数据
"""

import random
import asyncio
from typing import Dict, List
from datetime import datetime
import time


class TestEngineSimulator:
    """测试引擎模拟器"""

    def __init__(self, test_id: str, config: dict):
        self.test_id = test_id
        self.config = config
        self.is_running = False
        self.start_time = None
        self.current_vusers = 0
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.response_times = []
        self.current_concurrent = 0
        self.target_vusers = config.get('vusers', 10)
        self.duration = config.get('duration', 60)
        self.ramp_up_time = config.get('ramp_up_time', 10)

    async def start(self):
        """启动测试"""
        self.is_running = True
        self.start_time = time.time()
        self.current_vusers = 0

        # 渐进式增加并发用户
        if self.ramp_up_time > 0:
            ramp_up_steps = 10
            step_duration = self.ramp_up_time / ramp_up_steps
            for i in range(ramp_up_steps + 1):
                if not self.is_running:
                    break
                self.current_vusers = int((self.target_vusers * i) / ramp_up_steps)
                await asyncio.sleep(step_duration)

        # 维持目标并发
        self.current_vusers = self.target_vusers

        # 运行测试直到完成
        elapsed = 0
        sampling_interval = self.config.get('sampling_interval', 2)

        while self.is_running and elapsed < self.duration:
            await self._generate_sample()
            elapsed = time.time() - self.start_time
            await asyncio.sleep(sampling_interval)

        self.is_running = False

    async def _generate_sample(self):
        """生成一个测试样本"""
        elapsed = time.time() - self.start_time

        # 模拟响应时间（基于并发数的负载）
        base_response_time = 100  # 基础响应时间 100ms
        load_factor = self.current_vusers / self.target_vusers if self.target_vusers > 0 else 1

        # 添加随机波动
        response_time = base_response_time * load_factor * random.uniform(0.8, 2.0)

        # 模拟错误率（在低负载时错误率低，高负载时错误率上升）
        error_rate = min(0.05 + (load_factor - 1) * 0.1, 0.3)  # 最高 30% 错误率
        is_error = random.random() < error_rate

        if not is_error:
            response_time *= random.uniform(0.5, 1.5)
            self.successful_requests += 1
        else:
            response_time *= random.uniform(1.5, 3.0)
            self.failed_requests += 1

        self.response_times.append(response_time)
        self.total_requests += 1

        # 保持最近的响应时间列表
        if len(self.response_times) > 1000:
            self.response_times = self.response_times[-500:]

    def get_current_metrics(self) -> dict:
        """获取当前指标"""
        if not self.start_time:
            return {
                'elapsed': 0,
                'current_vusers': 0,
                'total_requests': 0,
                'successful_requests': 0,
                'failed_requests': 0,
                'success_rate': 0,
                'avg_response_time': 0,
                'min_response_time': 0,
                'max_response_time': 0,
                'p50_response_time': 0,
                'p90_response_time': 0,
                'p95_response_time': 0,
                'p99_response_time': 0,
                'tps': 0,
                'errors_per_sec': 0
            }

        elapsed = time.time() - self.start_time
        current_vusers = self.current_vusers

        # 计算成功率
        success_rate = 0
        if self.total_requests > 0:
            success_rate = (self.successful_requests / self.total_requests) * 100

        # 计算响应时间统计
        if self.response_times:
            sorted_times = sorted(self.response_times)
            avg_response_time = sum(self.response_times) / len(self.response_times)
            min_response_time = min(self.response_times)
            max_response_time = max(self.response_times)

            # 计算百分位数
            p50_response_time = self._calculate_percentile(sorted_times, 50)
            p90_response_time = self._calculate_percentile(sorted_times, 90)
            p95_response_time = self._calculate_percentile(sorted_times, 95)
            p99_response_time = self._calculate_percentile(sorted_times, 99)
        else:
            avg_response_time = min_response_time = max_response_time = 0
            p50_response_time = p90_response_time = p95_response_time = p99_response_time = 0

        # 计算 TPS（每秒事务数）
        tps = self.successful_requests / elapsed if elapsed > 0 else 0

        # 计算错误率
        errors_per_sec = self.failed_requests / elapsed if elapsed > 0 else 0

        return {
            'elapsed': elapsed,
            'current_vusers': current_vusers,
            'total_requests': self.total_requests,
            'successful_requests': self.successful_requests,
            'failed_requests': self.failed_requests,
            'success_rate': success_rate,
            'avg_response_time': avg_response_time,
            'min_response_time': min_response_time,
            'max_response_time': max_response_time,
            'p50_response_time': p50_response_time,
            'p90_response_time': p90_response_time,
            'p95_response_time': p95_response_time,
            'p99_response_time': p99_response_time,
            'tps': tps,
            'errors_per_sec': errors_per_sec
        }

    @staticmethod
    def _calculate_percentile(sorted_data: List[float], percentile: float) -> float:
        """计算百分位数"""
        if not sorted_data:
            return 0

        index = (percentile / 100) * (len(sorted_data) - 1)
        lower = int(index)
        upper = min(lower + 1, len(sorted_data) - 1)
        weight = index - lower

        if upper == lower:
            return sorted_data[lower]

        return sorted_data[lower] * (1 - weight) + sorted_data[upper] * weight

    def stop(self):
        """停止测试"""
        self.is_running = False
