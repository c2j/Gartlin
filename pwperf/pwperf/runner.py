"""测试执行引擎"""
import asyncio
import time
from typing import List, Dict, Any
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from .collector import MetricCollector
from .stats import StatsCalculator


class VUWorker:
    """虚拟用户工作器"""

    def __init__(self, worker_id: int, url: str, sampling_interval: int, timeout: int = 30, headless: bool = True):
        self.worker_id = worker_id
        self.url = url
        self.interval = sampling_interval
        self.timeout = timeout
        self.headless = headless
        self.samples: List[Dict[str, Any]] = []
        self.error_count = 0
        self.max_errors = 3

    async def run(self, duration: int) -> List[Dict[str, Any]]:
        """运行单个 VU 的测试

        Args:
            duration: 测试时长（秒）

        Returns:
            该 VU 的所有样本
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--enable-features=SharedMemory'  # 启用内存共享特性
                ]
            )

            try:
                context = await browser.new_context(
                    viewport={'width': 1280, 'height': 720},
                    java_script_enabled=True
                )

                page = await context.new_page()

                # 预热阶段
                await self._warmup(page)

                # 采样循环
                await self._sampling_loop(page, duration)

            finally:
                await browser.close()

        return self.samples

    async def _warmup(self, page: Page) -> None:
        """预热阶段：访问一次页面"""
        try:
            timeout_ms = self.timeout * 1000
            await page.goto(self.url, wait_until='domcontentloaded', timeout=timeout_ms)
            await page.wait_for_load_state('networkidle', timeout=timeout_ms)
        except Exception as e:
            print(f"Worker {self.worker_id} 预热失败: {e}")

    async def _sampling_loop(self, page: Page, duration: int) -> None:
        """采样循环"""
        start_time = time.time()
        timeout_ms = self.timeout * 1000

        while time.time() - start_time < duration:
            sample = None
            reload_success = False
            reload_timeout = False

            try:
                # 记录端到端响应时间的开始时间（毫秒）
                e2e_start_time = time.time() * 1000

                # 刷新页面并等待网络空闲
                try:
                    await page.reload(wait_until='networkidle', timeout=timeout_ms)
                    reload_success = True
                except Exception as reload_error:
                    # page.reload() 超时或失败
                    reload_timeout = True
                    if self.verbose:
                        print(f"Worker {self.worker_id} page.reload() 失败: {reload_error}")

                # 记录端到端响应时间的结束时间（毫秒）
                e2e_end_time = time.time() * 1000

                # 计算端到端响应时间（毫秒）
                response_time = e2e_end_time - e2e_start_time

                # 采集指标
                metrics = await MetricCollector.collect(page)

                # 添加端到端响应时间指标
                metrics['response_time'] = response_time

                # 添加 VU ID
                metrics['worker_id'] = self.worker_id

                # 添加 reload 状态标记
                if reload_timeout:
                    metrics['reload_timeout'] = True
                    # 如果 reload 超时，标记为部分成功
                    if metrics.get('success', False):
                        metrics['partial_success'] = True
                        metrics['success'] = False
                        metrics['error'] = 'page.reload() timeout or failed'

                # 验证样本完整性
                validation_result = MetricCollector.validate_sample(metrics)
                metrics['validation'] = validation_result

                # 所有采样尝试都记录（包括失败的）
                self.samples.append(metrics)

                # 根据验证结果更新错误计数
                if validation_result['is_valid']:
                    self.error_count = 0  # 重置错误计数
                else:
                    self.error_count += 1
                    if self.verbose:
                        print(f"Worker {self.worker_id} 采样验证失败 (第 {self.error_count} 次): {validation_result['reason']}")

                # 检查是否达到最大错误数
                if self.error_count >= self.max_errors:
                    print(f"Worker {self.worker_id} 错误次数过多，退出")
                    break

                # 等待采样间隔
                await asyncio.sleep(self.interval)

            except Exception as e:
                # 捕获其他异常，记录失败样本
                self.error_count += 1
                failed_sample = {
                    'timestamp': int(time.time() * 1000),
                    'success': False,
                    'error': f'Sampling exception: {str(e)}',
                    'worker_id': self.worker_id,
                    'response_time': 0,
                    'fcp': 0,
                    'lcp': 0,
                    'tti': 0,
                    'domContentLoaded': 0,
                    'load': 0,
                    'jsHeap': None,
                    'validation': {
                        'is_valid': False,
                        'reason': f'Exception: {str(e)}',
                        'missing_fields': [],
                        'has_reload_timeout': False
                    }
                }
                self.samples.append(failed_sample)

                if self.verbose:
                    print(f"Worker {self.worker_id} 采样异常 (第 {self.error_count} 次): {e}")

                if self.error_count >= self.max_errors:
                    print(f"Worker {self.worker_id} 错误次数过多，退出")
                    break

                await asyncio.sleep(1)  # 出错后短暂等待

        # 冷却阶段：等待 5 秒
        await asyncio.sleep(5)


class PerformanceRunner:
    """性能测试执行器"""

    def __init__(self, url: str, vusers: int, duration: int, sampling_interval: int = 2,
                 timeout: int = 30, headless: bool = True, trace_enabled: bool = False, verbose: bool = False):
        self.url = url
        self.vusers = vusers
        self.duration = duration
        self.sampling_interval = sampling_interval
        self.timeout = timeout
        self.headless = headless
        self.trace_enabled = trace_enabled
        self.verbose = verbose

    def run(self) -> Dict[str, Any]:
        """执行性能测试

        Returns:
            测试结果统计
        """
        # 并发运行所有 VU
        all_samples = asyncio.run(self._run_all_vusers())

        # 计算统计值
        result = StatsCalculator.calculate(all_samples)

        # 添加测试配置信息
        result['config'] = {
            'url': self.url,
            'vusers': self.vusers,
            'duration': self.duration,
            'sampling_interval': self.sampling_interval,
            'timeout': self.timeout,
            'headless': self.headless
        }

        return result

    async def _run_all_vusers(self) -> List[Dict[str, Any]]:
        """并发运行所有 VU"""
        print(f"启动 {self.vusers} 个并发用户...")

        workers = [
            VUWorker(i, self.url, self.sampling_interval, self.timeout, self.headless)
            for i in range(self.vusers)
        ]

        # 并发执行所有 workers
        start_time = time.time()
        results = await asyncio.gather(*[worker.run(self.duration) for worker in workers])
        elapsed_time = time.time() - start_time

        if self.verbose:
            total_samples = sum(len(r) for r in results)
            print(f"\n执行完成！")
            print(f"总耗时: {elapsed_time:.2f} 秒")
            print(f"总采样数: {total_samples}")
            print(f"平均采样速度: {total_samples / elapsed_time:.2f} 样本/秒")

        # 合并所有结果
        all_samples = []
        for result in results:
            all_samples.extend(result)

        return all_samples
