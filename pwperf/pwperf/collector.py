"""性能指标采集器"""
import time
from typing import Dict, Any
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError


class MetricCollector:
    """性能指标采集器"""

    @staticmethod
    async def collect(page: Page) -> Dict[str, Any]:
        """采集所有性能指标

        Args:
            page: Playwright Page 对象

        Returns:
            包含所有性能指标的字典
        """
        try:
            metrics = await page.evaluate("""async () => {
                const result = {
                    timestamp: Date.now(),
                    success: true,
                    error: null
                };

                try {
                    // 1. 采集 Navigation Timing
                    const navigation = performance.getEntriesByType('navigation')[0];
                    if (navigation) {
                        result.domContentLoaded = navigation.domContentLoadedEventEnd - navigation.fetchStart;
                        result.load = navigation.loadEventEnd - navigation.fetchStart;

                        // 服务端响应时间 (TTFB - Time To First Byte)
                        // responseStart - requestStart = 服务端处理时间
                        result.server_response_time = navigation.responseStart - navigation.requestStart;

                        // 完整的网络请求时间（包括 DNS、TCP、TLS、服务端处理、下载）
                        // responseEnd - fetchStart = 从开始到 HTML 下载完成
                        result.network_time = navigation.responseEnd - navigation.fetchStart;
                    }

                    // 2. 采集 Resource Timing - 计算 Finish time（对应 Chrome DevTools Network 面板的 Finish）
                    const resources = performance.getEntriesByType('resource');
                    let maxFinishTime = 0;

                    for (const resource of resources) {
                        const finishTime = resource.fetchStart + resource.duration;
                        if (finishTime > maxFinishTime) {
                            maxFinishTime = finishTime;
                        }
                    }

                    // Finish time = 最后一个资源完成的时间（相对于 navigation.fetchStart）
                    if (navigation && maxFinishTime > 0) {
                        result.finish_time = maxFinishTime - navigation.fetchStart;
                    } else if (navigation) {
                        // 如果没有资源，使用 loadEventEnd
                        result.finish_time = navigation.loadEventEnd - navigation.fetchStart;
                    }

                    // 3. 采集 Paint 指标 (FCP, FP)
                    const paintEntries = performance.getEntriesByType('paint');
                    const fcpEntry = paintEntries.find(p => p.name === 'first-contentful-paint');
                    const fpEntry = paintEntries.find(p => p.name === 'first-paint');

                    if (fcpEntry) result.fcp = fcpEntry.startTime;
                    if (fpEntry) result.fp = fpEntry.startTime;

                    // 4. 采集 JS Heap (仅 Chromium 支持)
                    // 注意：在 Playwright 无头模式下 performance.memory 不可靠，总是返回 10000000
                    // 因此我们跳过此指标的采集
                    result.jsHeap = null;  // 在无头模式下不可用

                    // 5. 采集 LCP (使用 PerformanceObserver)
                    const lcp = await new Promise((resolve) => {
                        let lcpValue = 0;
                        const observer = new PerformanceObserver((list) => {
                            const entries = list.getEntries();
                            const lastEntry = entries[entries.length - 1];
                            lcpValue = lastEntry.startTime;
                        });

                        observer.observe({type: 'largest-contentful-paint', buffered: true});

                        // 3秒后结束监听
                        setTimeout(() => {
                            observer.disconnect();
                            resolve(lcpValue);
                        }, 3000);
                    });

                    result.lcp = lcp;

                    // 6. 估算 TTI (简化版本)
                    // TTI 近似为 DOMContentLoaded + 1000ms
                    if (navigation) {
                        result.tti = result.domContentLoaded + 1000;
                    }

                } catch (error) {
                    result.success = false;
                    result.error = error.message;
                }

                return result;
            }""")

            return metrics

        except Exception as e:
            return {
                'timestamp': int(time.time() * 1000),
                'success': False,
                'error': str(e),
                'fcp': 0,
                'lcp': 0,
                'tti': 0,
                'domContentLoaded': 0,
                'load': 0,
                'jsHeap': 0
            }

    @staticmethod
    async def wait_for_network_idle(page: Page, timeout: int = 30000) -> None:
        """等待网络空闲

        Args:
            page: Playwright Page 对象
            timeout: 超时时间（毫秒）
        """
        try:
            # 等待页面达到 networkidle 状态
            await page.wait_for_load_state('networkidle', timeout=timeout)
        except PlaywrightTimeoutError:
            # 如果等待超时，尝试等待 load 状态
            await page.wait_for_load_state('load', timeout=5000)

    @staticmethod
    def is_valid_sample(sample: Dict[str, Any]) -> bool:
        """检查样本是否有效（保留用于向后兼容）

        Args:
            sample: 样本数据

        Returns:
            样本是否有效
        """
        return (
            sample.get('success', False) and
            sample.get('error') is None and
            sample.get('fcp', 0) > 0 and
            sample.get('domContentLoaded', 0) > 0
        )

    @staticmethod
    def validate_sample(sample: Dict[str, Any]) -> Dict[str, Any]:
        """增强的样本验证逻辑

        检查：
        1. 基本字段是否存在
        2. 关键指标是否有效（> 0）
        3. page.reload() 是否超时
        4. 资源加载是否完整

        Args:
            sample: 样本数据

        Returns:
            验证结果字典，包含：
            - is_valid: bool - 样本是否完全有效
            - is_partial: bool - 样本是否部分有效
            - reason: str - 失败或部分成功的原因
            - missing_fields: List[str] - 缺失的字段
            - has_reload_timeout: bool - 是否有 reload 超时
        """
        result = {
            'is_valid': True,
            'is_partial': False,
            'reason': '',
            'missing_fields': [],
            'has_reload_timeout': False
        }

        # 检查是否有 reload 超时（优先检查，因为这会导致后续采集失败）
        if sample.get('reload_timeout', False):
            result['has_reload_timeout'] = True
            result['is_partial'] = True
            result['is_valid'] = False
            result['reason'] = 'page.reload() timeout'
            # reload 超时通常会导致后续采集失败，但仍然记录为部分成功
            # 因为我们至少记录了 response_time
            return result

        # 检查基本成功标志
        if not sample.get('success', False):
            result['is_valid'] = False
            error_msg = sample.get('error', 'Unknown error')

            # 检查是否是因为 reload 超时导致的采集失败
            if 'Execution context was destroyed' in error_msg or 'navigation' in error_msg.lower():
                result['is_partial'] = True
                result['has_reload_timeout'] = True
                result['reason'] = 'page.reload() timeout (detected from error message)'
            else:
                result['reason'] = error_msg

            return result

        # 检查关键指标字段
        required_fields = {
            'fcp': 'First Contentful Paint',
            'domContentLoaded': 'DOMContentLoaded',
            'load': 'Load Event',
            'response_time': 'Response Time'
        }

        missing = []
        for field, name in required_fields.items():
            value = sample.get(field, 0)
            if value is None or value <= 0:
                missing.append(name)

        if missing:
            result['missing_fields'] = missing
            result['is_valid'] = False
            result['is_partial'] = True
            result['reason'] = f'Missing or invalid fields: {", ".join(missing)}'
            return result

        # 检查指标合理性
        # response_time 应该 >= load 时间
        response_time = sample.get('response_time', 0)
        load_time = sample.get('load', 0)

        if response_time > 0 and load_time > 0:
            # response_time 通常应该 >= load，但允许一定误差
            if response_time < load_time * 0.5:
                result['is_partial'] = True
                result['reason'] = f'response_time ({response_time:.2f}ms) significantly less than load ({load_time:.2f}ms)'

        # 如果有部分成功标记，则不是完全有效
        if result['is_partial']:
            result['is_valid'] = False

        return result
