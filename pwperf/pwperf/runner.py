"""测试执行引擎"""
import asyncio
import time
import queue
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from .collector import MetricCollector
from .stats import StatsCalculator
from .tui.models import RequestResult, ErrorResult, ErrorType
from .tui.logger import get_logger


class VUWorker:
    """虚拟用户工作器"""

    def __init__(
        self,
        worker_id: int,
        url: str,
        sampling_interval: int,
        timeout: int = 30,
        headless: bool = True,
        verbose: bool = False,
        result_queue: Optional[queue.Queue] = None
    ):
        self.worker_id = worker_id
        self.url = url
        self.interval = sampling_interval
        self.timeout = timeout
        self.headless = headless
        self.verbose = verbose
        self.result_queue = result_queue
        self.samples: List[Dict[str, Any]] = []
        self.error_count = 0
        self.max_errors = 3

        # 日志
        self.logger = get_logger(enable=True)
        self.logger.info(f"VUWorker {worker_id} 初始化: url={url}, queue={result_queue}")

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
        self.logger.info(f"Worker {self.worker_id} 开始采样循环: duration={duration}s")
        start_time = time.time()
        timeout_ms = self.timeout * 1000
        sample_count = 0

        while time.time() - start_time < duration:
            sample = None
            reload_success = False
            reload_timeout = False
            sample_count += 1

            try:
                self.logger.debug(f"Worker {self.worker_id} 开始第 {sample_count} 次采样")

                # 记录端到端响应时间的开始时间（毫秒）
                e2e_start_time = time.time() * 1000
                self.logger.debug(f"Worker {self.worker_id} e2e_start_time={e2e_start_time:.3f}ms")

                # 刷新页面并等待网络空闲
                try:
                    await page.reload(wait_until='networkidle', timeout=timeout_ms)
                    reload_success = True
                    self.logger.debug(f"Worker {self.worker_id} 页面刷新成功")
                except Exception as reload_error:
                    # page.reload() 超时或失败
                    reload_timeout = True
                    self.logger.warning(f"Worker {self.worker_id} page.reload() 失败: {reload_error}")

                # 记录端到端响应时间的结束时间（毫秒）
                # 注意：必须在 collect() 之前记录，因为 collect() 会等待 3 秒来采集 LCP
                e2e_end_time = time.time() * 1000
                self.logger.debug(f"Worker {self.worker_id} e2e_end_time={e2e_end_time:.3f}ms")

                # 计算端到端响应时间（毫秒）
                response_time = e2e_end_time - e2e_start_time
                self.logger.debug(f"Worker {self.worker_id} response_time={response_time:.3f}ms")

                # 采集指标（注意：这会等待 3 秒来采集 LCP，但不应该计入 response_time）
                metrics = await MetricCollector.collect(page)
                self.logger.debug(f"Worker {self.worker_id} 指标采集完成: success={metrics.get('success')}")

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
                self.logger.debug(f"Worker {self.worker_id} 样本已记录，准备发送到 TUI")

                # 实时发送到 TUI（如果启用）
                if self.result_queue:
                    self.logger.debug(f"Worker {self.worker_id} 调用 _send_to_tui()")
                    await self._send_to_tui(metrics)
                else:
                    self.logger.debug(f"Worker {self.worker_id} result_queue 为 None，跳过发送")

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
                self.logger.error(f"Worker {self.worker_id} 采样异常，准备发送错误到 TUI: {str(e)}")

                # 实时发送错误到 TUI（如果启用）
                if self.result_queue:
                    self.logger.debug(f"Worker {self.worker_id} 调用 _send_to_tui() 发送错误")
                    await self._send_to_tui(failed_sample)
                else:
                    self.logger.debug(f"Worker {self.worker_id} result_queue 为 None，跳过发送错误")

                if self.verbose:
                    print(f"Worker {self.worker_id} 采样异常 (第 {self.error_count} 次): {e}")

                if self.error_count >= self.max_errors:
                    print(f"Worker {self.worker_id} 错误次数过多，退出")
                    break

                await asyncio.sleep(1)  # 出错后短暂等待

        # 冷却阶段：等待 5 秒
        await asyncio.sleep(5)

    async def _send_to_tui(self, metrics: Dict[str, Any]) -> None:
        """将指标转换并发送到 TUI 队列

        Args:
            metrics: 采集的指标数据
        """
        if not self.result_queue:
            self.logger.debug(f"Worker {self.worker_id}: result_queue 为 None，跳过发送")
            return

        try:
            if metrics.get('success', False):
                # 成功的请求
                result = RequestResult(
                    timestamp=metrics.get('timestamp', int(time.time() * 1000)),
                    worker_id=self.worker_id,
                    success=True,
                    status_code=200,  # 默认 200，后续可以从 Navigation API 获取
                    response_time=metrics.get('response_time', 0.0),
                    fcp=metrics.get('fcp'),
                    lcp=metrics.get('lcp'),
                    tti=metrics.get('tti'),
                    dom_content_loaded=metrics.get('domContentLoaded'),
                    load=metrics.get('load'),
                    data_bytes=0,  # 后续可以从 Navigation API 获取
                    server_response_time=metrics.get('server_response_time'),
                    network_time=metrics.get('network_time'),
                    finish_time=metrics.get('finish_time')
                )
                # 使用 put_nowait() 非阻塞发送
                self.result_queue.put_nowait(result)
                self.logger.debug(
                    f"Worker {self.worker_id} 发送成功结果: "
                    f"response_time={result.response_time:.3f}ms, "
                    f"server_response_time={result.server_response_time:.3f}ms"
                )
            else:
                # 失败的请求
                error_msg = metrics.get('error', 'Unknown error')

                # 判断错误类型
                if 'timeout' in error_msg.lower():
                    error_type = ErrorType.TIMEOUT
                elif 'connection' in error_msg.lower():
                    error_type = ErrorType.CONNECTION
                elif 'navigation' in error_msg.lower():
                    error_type = ErrorType.NAVIGATION
                elif 'script' in error_msg.lower() or 'execution' in error_msg.lower():
                    error_type = ErrorType.SCRIPT
                else:
                    error_type = ErrorType.UNKNOWN

                error = ErrorResult(
                    timestamp=metrics.get('timestamp', int(time.time() * 1000)),
                    worker_id=self.worker_id,
                    error_type=error_type,
                    error_message=error_msg,
                    response_time=metrics.get('response_time', 0.0)
                )
                # 使用 put_nowait() 非阻塞发送
                self.result_queue.put_nowait(error)
                self.logger.warning(f"Worker {self.worker_id} 发送错误结果: {error_type.value} - {error_msg}")
        except Exception as e:
            self.logger.exception(f"Worker {self.worker_id} 发送 TUI 数据失败: {e}")


class PerformanceRunner:
    """性能测试执行器"""

    def __init__(
        self,
        url: str,
        vusers: int,
        duration: int,
        sampling_interval: int = 2,
        timeout: int = 30,
        headless: bool = True,
        trace_enabled: bool = False,
        verbose: bool = False,
        enable_tui: bool = False,
        tui_fps: int = 16,
        disable_color: bool = False
    ):
        self.url = url
        self.vusers = vusers
        self.duration = duration
        self.sampling_interval = sampling_interval
        self.timeout = timeout
        self.headless = headless
        self.trace_enabled = trace_enabled
        self.verbose = verbose
        self.enable_tui = enable_tui
        self.tui_fps = tui_fps
        self.disable_color = disable_color

    def run(self) -> Dict[str, Any]:
        """执行性能测试

        Returns:
            测试结果统计
        """
        if self.enable_tui:
            # TUI 模式
            all_samples = asyncio.run(self._run_with_tui())
        else:
            # 普通模式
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

    async def _run_all_vusers(self, result_queue: Optional[queue.Queue] = None) -> List[Dict[str, Any]]:
        """并发运行所有 VU

        Args:
            result_queue: 可选的结果队列（用于 TUI）
        """
        print(f"启动 {self.vusers} 个并发用户...")

        workers = [
            VUWorker(
                i,
                self.url,
                self.sampling_interval,
                self.timeout,
                self.headless,
                self.verbose,
                result_queue
            )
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

    async def _run_with_tui(self) -> List[Dict[str, Any]]:
        """使用 TUI 模式运行测试"""
        from .tui.renderer import TUIRenderer

        logger = get_logger(enable=True)
        logger.info("=" * 60)
        logger.info("开始 TUI 模式测试")
        logger.info(f"  vusers: {self.vusers}")
        logger.info(f"  duration: {self.duration}s")
        logger.info(f"  url: {self.url}")
        logger.info("=" * 60)

        # 创建结果队列（线程安全的 queue.Queue）
        result_queue = queue.Queue(maxsize=10000)
        logger.info(f"创建结果队列: maxsize=10000, type={type(result_queue)}")

        # 创建并启动 TUI 渲染器
        renderer = TUIRenderer(
            result_queue=result_queue,
            url=self.url,
            vusers=self.vusers,
            total_requests=None,
            duration=self.duration,
            fps=self.tui_fps,
            disable_color=self.disable_color
        )
        logger.info("TUI 渲染器已创建，准备启动...")
        renderer.start()
        logger.info("TUI 渲染器已启动")

        try:
            # 运行测试
            logger.info("开始运行所有 VU 工作器...")
            all_samples = await self._run_all_vusers(result_queue)
            logger.info(f"所有 VU 工作器已完成，共采集 {len(all_samples)} 个样本")

            # 等待一小段时间让 TUI 处理完剩余的结果
            logger.info("等待 TUI 处理剩余结果...")
            await asyncio.sleep(0.5)
            logger.info(f"队列剩余: {result_queue.qsize()} 个结果")

            return all_samples
        finally:
            # 停止 TUI
            logger.info("停止 TUI 渲染器...")
            renderer.stop()
            logger.info("TUI 渲染器已停止")
