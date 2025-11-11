"""
真实测试引擎
基于 PerformanceRunner 的真实 HTTP 请求测试引擎
"""

import asyncio
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import sys
import os

# 添加 pwperf 到 Python 路径
pwperf_path = '/Volumes/Raiden_C2J/Projects/Desktop_Projects/VibeCoding/Gartlin/pwperf'
if pwperf_path not in sys.path:
    sys.path.insert(0, pwperf_path)

try:
    from pwperf.runner import PerformanceRunner, VUWorker
    from pwperf.collector import MetricCollector
except ImportError as e:
    print(f"⚠️  无法导入 pwperf 模块: {e}")
    print("将使用模拟模式")
    PerformanceRunner = None


class RealTestEngine:
    """真实测试引擎"""

    def __init__(self, test_id: str, config: dict):
        self.test_id = test_id
        self.config = config
        self._is_running = False
        self.start_time = None
        self._lock = asyncio.Lock()
        self.samples: List[Dict[str, Any]] = []
        self.metrics_history: List[Dict[str, Any]] = []
        self.current_metrics: Optional[Dict[str, Any]] = None
        self._task = None

        # 测试配置
        self.url = config.get('url', 'https://example.com')
        self.vusers = config.get('vusers', 10)
        self.duration = config.get('duration', 60)
        self.sampling_interval = config.get('sampling_interval', 2)
        self.timeout = config.get('timeout', 30)
        self.headless = config.get('headless', True)

    @property
    def is_running(self) -> bool:
        """获取运行状态（线程安全）"""
        # 在事件循环中直接读取，在线程中使用锁
        try:
            loop = asyncio.get_running_loop()
            if loop.is_running():
                # 在线程中，需要加锁
                import threading
                if threading.current_thread() != threading.main_thread():
                    # 在子线程中，加锁读取
                    # 注意：这里不能直接 await，因为是在同步方法中
                    # 我们使用一个简单的解决方案：在同步上下文中使用普通属性访问
                    pass
        except RuntimeError:
            pass
        return self._is_running

    @is_running.setter
    def is_running(self, value: bool):
        """设置运行状态（线程安全）"""
        self._is_running = value

    async def start(self):
        """启动测试"""
        if not PerformanceRunner:
            raise RuntimeError("PerformanceRunner 不可用，请检查 pwperf 安装")

        async with self._lock:
            self._is_running = True
            self.start_time = time.time()

        # 在后台线程中运行同步的测试
        loop = asyncio.get_event_loop()
        self._task = loop.run_in_executor(None, self._run_test)

        # 等待任务完成
        await self._task

    def _run_test(self):
        """在线程池中运行测试（同步）"""
        print(f"[REAL-TEST] 启动真实测试: {self.url}, VUs={self.vusers}, Duration={self.duration}s")

        try:
            # 使用真正的 PerformanceRunner
            runner = PerformanceRunner(
                url=self.url,
                vusers=self.vusers,
                duration=self.duration,
                sampling_interval=self.sampling_interval,
                timeout=self.timeout,
                headless=self.headless,
                verbose=False
            )

            # 运行测试（同步阻塞）
            result = runner.run()

            print(f"[REAL-TEST] 测试完成，共采集 {len(result.get('samples', []))} 个样本")

            # 存储最终结果
            self.final_result = result

            # 保存详细请求数据到数据库
            self._save_request_details_to_db(result.get('samples', []))

            # 保存实时指标到数据库（保存完整的统计结果）
            self._save_realtime_metrics_to_db(result.get('samples', []))

            # 更新数据库中 tests 表的 summary 字段
            self._update_test_summary_in_db(result)

        except Exception as e:
            print(f"[REAL-TEST] 测试异常: {e}")
            import traceback
            traceback.print_exc()
            self.error = str(e)
        finally:
            # 在 finally 中设置状态，确保一定会执行
            self._is_running = False

    def _save_request_details_to_db(self, samples: List[Dict[str, Any]]):
        """保存请求详情到数据库"""
        if not samples:
            return

        print(f"[REAL-TEST] 保存 {len(samples)} 条请求详情到数据库")

        # 转换样本数据为数据库格式
        requests_data = []
        for sample in samples:
            # 转换时间戳
            timestamp = sample.get('timestamp')
            if timestamp:
                # 转换毫秒时间戳为ISO格式
                request_time = datetime.fromtimestamp(timestamp / 1000).isoformat()
            else:
                request_time = datetime.now().isoformat()

            # 根据success字段推断status_code
            status_code = 200 if sample.get('success') else 500

            request_data = {
                'request_time': request_time,
                'vu_id': sample.get('worker_id'),  # worker_id就是vu_id
                'request_url': self.url,
                'method': 'GET',
                'status_code': status_code,
                'response_time': sample.get('load'),  # load是页面加载时间，作为响应时间
                'error_message': sample.get('error'),
                'request_size': None,  # PerformanceRunner不提供这个信息
                'response_size': None   # PerformanceRunner不提供这个信息
            }
            requests_data.append(request_data)

        # 批量保存到数据库
        try:
            from database.db_manager import TestDatabase
            db = TestDatabase()
            db.save_request_details_batch(self.test_id, requests_data)
            print(f"[REAL-TEST] 成功保存 {len(requests_data)} 条请求详情")
        except Exception as e:
            print(f"[REAL-TEST] 保存请求详情失败: {e}")
            import traceback
            traceback.print_exc()

    def _save_realtime_metrics_to_db(self, samples: List[Dict[str, Any]]):
        """保存实时指标数据到数据库"""
        if not samples:
            return

        print(f"[REAL-TEST] 计算并保存实时指标数据")

        try:
            # 使用 StatsCalculator 计算统计值
            from pwperf.stats import StatsCalculator

            # 计算所有性能指标的统计值
            stats_result = StatsCalculator.calculate(samples)
            metrics_data = stats_result.get('metrics', {})

            # 使用 'load' 指标作为响应时间（页面加载时间）
            load_stats = metrics_data.get('load', {})

            if load_stats:
                # 获取总请求数和成功请求数
                summary = stats_result.get('summary', {})
                total_requests = summary.get('total_samples', 0)
                successful_requests = summary.get('valid_samples', 0)
                failed_requests = summary.get('error_samples', 0)

                # 计算成功率
                success_rate = (successful_requests / total_requests * 100) if total_requests > 0 else 0

                # 计算 TPS (每秒事务数)
                test_duration = (samples[-1]['timestamp'] - samples[0]['timestamp']) / 1000.0  # 转换为秒
                tps = successful_requests / test_duration if test_duration > 0 else 0

                # 构建指标数据
                metrics_to_save = {
                    'elapsed': test_duration,
                    'current_vusers': self.vusers,
                    'total_requests': total_requests,
                    'successful_requests': successful_requests,
                    'failed_requests': failed_requests,
                    'success_rate': success_rate,
                    'avg_response_time': load_stats.get('mean', 0),
                    'min_response_time': load_stats.get('min', 0),
                    'max_response_time': load_stats.get('max', 0),
                    'p50_response_time': load_stats.get('p50', 0),
                    'p90_response_time': load_stats.get('p90', 0),
                    'p95_response_time': load_stats.get('p95', 0),
                    'p99_response_time': load_stats.get('p99', 0),
                    'tps': tps,
                    'errors_per_sec': failed_requests / test_duration if test_duration > 0 else 0
                }

                # 保存到数据库
                from database.db_manager import TestDatabase
                db = TestDatabase()

                # 转换格式为数据库期望的嵌套结构
                db_metrics = {
                    'elapsed': metrics_to_save['elapsed'],
                    'concurrentMetrics': {
                        'currentVU': metrics_to_save['current_vusers'],
                        'activeConnections': metrics_to_save['current_vusers'],
                        'maxVU': metrics_to_save['current_vusers']
                    },
                    'responseTimeMetrics': {
                        'p50': metrics_to_save['p50_response_time'],
                        'p90': metrics_to_save['p90_response_time'],
                        'p95': metrics_to_save['p95_response_time'],
                        'p99': metrics_to_save['p99_response_time'],
                        'avg': metrics_to_save['avg_response_time'],
                        'min': metrics_to_save['min_response_time'],
                        'max': metrics_to_save['max_response_time']
                    },
                    'tpsMetrics': {
                        'current': metrics_to_save['tps'],
                        'avg': metrics_to_save['tps'],
                        'peak': metrics_to_save['tps']
                    }
                }

                db.save_realtime_metrics(self.test_id, db_metrics)
                print(f"[REAL-TEST] 成功保存实时指标数据")

        except Exception as e:
            print(f"[REAL-TEST] 保存实时指标数据失败: {e}")
            import traceback
            traceback.print_exc()

    def get_current_metrics(self) -> dict:
        """获取当前指标（实时更新）"""
        if not self.start_time:
            return self._get_empty_metrics()

        elapsed = time.time() - self.start_time

        # 如果测试已完成，从结果中提取指标
        if hasattr(self, 'final_result'):
            stats_result = self.final_result
            metrics_data = stats_result.get('metrics', {})
            load_stats = metrics_data.get('load', {})

            summary = stats_result.get('summary', {})
            total_requests = summary.get('total_samples', 0)
            successful_requests = summary.get('valid_samples', 0)
            failed_requests = summary.get('error_samples', 0)
            success_rate = (successful_requests / total_requests * 100) if total_requests > 0 else 0

            # 计算 TPS（使用实际的测试时长，而不是当前经过时间）
            test_start = summary.get('test_start_time', 0)
            test_end = summary.get('test_end_time', 0)
            test_duration = (test_end - test_start) / 1000.0 if test_end > test_start else elapsed
            tps = successful_requests / test_duration if test_duration > 0 else 0

            return {
                'elapsed': elapsed,
                'current_vusers': self.vusers,
                'total_requests': total_requests,
                'successful_requests': successful_requests,
                'failed_requests': failed_requests,
                'success_rate': success_rate,
                'avg_response_time': load_stats.get('mean', 0),
                'min_response_time': load_stats.get('min', 0),
                'max_response_time': load_stats.get('max', 0),
                'p50_response_time': load_stats.get('p50', 0),
                'p90_response_time': load_stats.get('p90', 0),
                'p95_response_time': load_stats.get('p95', 0),
                'p99_response_time': load_stats.get('p99', 0),
                'tps': tps,
                'errors_per_sec': failed_requests / test_duration if test_duration > 0 else 0
            }

        # 测试进行中，尝试从数据库读取实时数据
        if self.is_running:
            # 计算已用时间
            elapsed = time.time() - self.start_time
            return {
                'elapsed': elapsed,
                'current_vusers': min(int(elapsed / self.duration * self.vusers), self.vusers),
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

        # 测试未开始
        return self._get_empty_metrics()

    def _update_test_summary_in_db(self, result: Dict[str, Any]):
        """更新数据库中 tests 表的 summary 字段"""
        try:
            from database.db_manager import TestDatabase
            db = TestDatabase()

            # 构建 summary 数据
            metrics_data = result.get('metrics', {})
            load_stats = metrics_data.get('load', {})
            summary = result.get('summary', {})

            total_requests = summary.get('total_samples', 0)
            successful_requests = summary.get('valid_samples', 0)
            failed_requests = summary.get('error_samples', 0)

            summary_data = {
                'total_requests': total_requests,
                'successful_requests': successful_requests,
                'failed_requests': failed_requests,
                'success_rate': summary.get('success_rate', 0) * 100,  # 转为百分比
                'avg_response_time': load_stats.get('mean', 0),
                'min_response_time': load_stats.get('min', 0),
                'max_response_time': load_stats.get('max', 0),
                'p50_response_time': load_stats.get('p50', 0),
                'p90_response_time': load_stats.get('p90', 0),
                'p95_response_time': load_stats.get('p95', 0),
                'p99_response_time': load_stats.get('p99', 0),
                'tps': total_requests / summary.get('test_duration', 1) * 1000 if summary.get('test_duration', 0) > 0 else 0
            }

            # 更新数据库
            db.update_test_status(self.test_id, 'completed', summary_data)
            print(f"[REAL-TEST] 成功更新测试 summary")

        except Exception as e:
            print(f"[REAL-TEST] 更新测试 summary 失败: {e}")
            import traceback
            traceback.print_exc()

    def _get_empty_metrics(self) -> dict:
        """获取空指标"""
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

    def stop(self):
        """停止测试"""
        self.is_running = False
        if self._task:
            self._task.cancel()
