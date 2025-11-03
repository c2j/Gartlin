"""测试执行引擎"""
import asyncio
import time
from typing import List, Dict, Any
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from .collector import MetricCollector
from .stats import StatsCalculator


class VUWorker:
    """虚拟用户工作器"""

    def __init__(self, worker_id: int, url: str, sampling_interval: int, headless: bool = True):
        self.worker_id = worker_id
        self.url = url
        self.interval = sampling_interval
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
            await page.goto(self.url, wait_until='domcontentloaded', timeout=30000)
            await page.wait_for_load_state('networkidle', timeout=30000)
        except Exception as e:
            print(f"Worker {self.worker_id} 预热失败: {e}")

    async def _sampling_loop(self, page: Page, duration: int) -> None:
        """采样循环"""
        start_time = time.time()

        while time.time() - start_time < duration:
            try:
                # 刷新页面
                await page.reload(wait_until='networkidle', timeout=30000)

                # 采集指标
                metrics = await MetricCollector.collect(page)

                # 添加 VU ID
                metrics['worker_id'] = self.worker_id

                if MetricCollector.is_valid_sample(metrics):
                    self.samples.append(metrics)
                    self.error_count = 0  # 重置错误计数
                else:
                    self.error_count += 1
                    print(f"Worker {self.worker_id} 采集失败 (第 {self.error_count} 次): {metrics.get('error', 'Unknown')}")

                # 检查是否达到最大错误数
                if self.error_count >= self.max_errors:
                    print(f"Worker {self.worker_id} 错误次数过多，退出")
                    break

                # 等待采样间隔
                await asyncio.sleep(self.interval)

            except Exception as e:
                self.error_count += 1
                print(f"Worker {self.worker_id} 采样异常: {e}")
                if self.error_count >= self.max_errors:
                    break

                await asyncio.sleep(1)  # 出错后短暂等待

        # 冷却阶段：等待 5 秒
        await asyncio.sleep(5)


class PerformanceRunner:
    """性能测试执行器"""

    def __init__(self, url: str, vusers: int, duration: int, sampling_interval: int = 2,
                 headless: bool = True, trace_enabled: bool = False, verbose: bool = False):
        self.url = url
        self.vusers = vusers
        self.duration = duration
        self.sampling_interval = sampling_interval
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
            'headless': self.headless
        }

        return result

    async def _run_all_vusers(self) -> List[Dict[str, Any]]:
        """并发运行所有 VU"""
        print(f"启动 {self.vusers} 个并发用户...")

        workers = [
            VUWorker(i, self.url, self.sampling_interval, self.headless)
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
