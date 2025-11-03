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
                    }

                    // 2. 采集 Paint 指标 (FCP, FP)
                    const paintEntries = performance.getEntriesByType('paint');
                    const fcpEntry = paintEntries.find(p => p.name === 'first-contentful-paint');
                    const fpEntry = paintEntries.find(p => p.name === 'first-paint');

                    if (fcpEntry) result.fcp = fcpEntry.startTime;
                    if (fpEntry) result.fp = fpEntry.startTime;

                    // 3. 采集 JS Heap (仅 Chromium 支持)
                    // 注意：在 Playwright 无头模式下 performance.memory 不可靠，总是返回 10000000
                    // 因此我们跳过此指标的采集
                    result.jsHeap = null;  // 在无头模式下不可用

                    // 4. 采集 LCP (使用 PerformanceObserver)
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

                    // 5. 估算 TTI (简化版本)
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
        """检查样本是否有效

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
