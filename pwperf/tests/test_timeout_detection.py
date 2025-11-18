"""测试超时检测功能"""
import asyncio
from playwright.async_api import async_playwright
from pwperf.collector import MetricCollector
from pwperf.stats import StatsCalculator
import time


async def test_timeout_detection():
    """测试超时检测功能"""
    print("=" * 60)
    print("测试超时检测功能")
    print("=" * 60)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        samples = []
        
        # 测试 1: 正常加载
        print("\n测试 1: 正常加载 (https://example.com)")
        try:
            e2e_start = time.time() * 1000
            await page.goto('https://example.com', wait_until='networkidle', timeout=30000)
            e2e_end = time.time() * 1000
            
            metrics = await MetricCollector.collect(page)
            metrics['response_time'] = e2e_end - e2e_start
            metrics['worker_id'] = 0
            
            validation = MetricCollector.validate_sample(metrics)
            metrics['validation'] = validation
            
            samples.append(metrics)
            
            print(f"  - 成功: {metrics['success']}")
            print(f"  - Response Time: {metrics['response_time']:.2f}ms")
            print(f"  - 验证结果: {validation['is_valid']}")
            print(f"  - 原因: {validation['reason'] or 'N/A'}")
            
        except Exception as e:
            print(f"  - 异常: {e}")
        
        # 测试 2: 超时场景（使用很短的超时时间）
        print("\n测试 2: 超时场景 (超时时间 = 100ms)")
        reload_timeout = False
        try:
            e2e_start = time.time() * 1000
            try:
                await page.reload(wait_until='networkidle', timeout=100)  # 极短的超时
            except Exception as reload_error:
                reload_timeout = True
                print(f"  - Reload 超时: {reload_error}")
            
            e2e_end = time.time() * 1000
            
            metrics = await MetricCollector.collect(page)
            metrics['response_time'] = e2e_end - e2e_start
            metrics['worker_id'] = 0
            
            if reload_timeout:
                metrics['reload_timeout'] = True
                if metrics.get('success', False):
                    metrics['partial_success'] = True
                    metrics['success'] = False
                    metrics['error'] = 'page.reload() timeout'
            
            validation = MetricCollector.validate_sample(metrics)
            metrics['validation'] = validation
            
            samples.append(metrics)
            
            print(f"  - 成功: {metrics['success']}")
            print(f"  - Reload 超时: {reload_timeout}")
            print(f"  - Response Time: {metrics['response_time']:.2f}ms")
            print(f"  - 验证结果: valid={validation['is_valid']}, partial={validation['is_partial']}")
            print(f"  - 原因: {validation['reason']}")
            
        except Exception as e:
            print(f"  - 异常: {e}")
        
        # 测试 3: 完全失败的场景
        print("\n测试 3: 完全失败场景")
        failed_sample = {
            'timestamp': int(time.time() * 1000),
            'success': False,
            'error': 'Test error',
            'worker_id': 0,
            'response_time': 0,
            'fcp': 0,
            'lcp': 0,
            'tti': 0,
            'domContentLoaded': 0,
            'load': 0,
            'jsHeap': None,
        }
        validation = MetricCollector.validate_sample(failed_sample)
        failed_sample['validation'] = validation
        samples.append(failed_sample)
        
        print(f"  - 成功: {failed_sample['success']}")
        print(f"  - 验证结果: valid={validation['is_valid']}, partial={validation['is_partial']}")
        print(f"  - 原因: {validation['reason']}")
        
        await browser.close()
        
        # 统计结果
        print("\n" + "=" * 60)
        print("统计结果")
        print("=" * 60)
        
        result = StatsCalculator.calculate(samples)
        summary = result['summary']
        
        print(f"总采样数: {summary['total_samples']}")
        print(f"  - 完全成功: {summary['valid_samples']} ({summary['success_rate']:.2%})")
        print(f"  - 部分成功: {summary['partial_samples']} ({summary['partial_success_rate']:.2%})")
        print(f"  - 完全失败: {summary['failed_samples']} ({summary['failure_rate']:.2%})")
        print(f"  - Reload 超时: {summary['reload_timeout_samples']}")
        
        # 验证结果
        print("\n" + "=" * 60)
        print("验证结果")
        print("=" * 60)
        
        expected_total = 3
        expected_valid = 1
        expected_partial = 1
        expected_failed = 1
        expected_timeout = 1
        
        assert summary['total_samples'] == expected_total, f"总采样数错误: 期望 {expected_total}, 实际 {summary['total_samples']}"
        assert summary['valid_samples'] == expected_valid, f"完全成功数错误: 期望 {expected_valid}, 实际 {summary['valid_samples']}"
        assert summary['partial_samples'] == expected_partial, f"部分成功数错误: 期望 {expected_partial}, 实际 {summary['partial_samples']}"
        assert summary['failed_samples'] == expected_failed, f"完全失败数错误: 期望 {expected_failed}, 实际 {summary['failed_samples']}"
        assert summary['reload_timeout_samples'] == expected_timeout, f"Reload 超时数错误: 期望 {expected_timeout}, 实际 {summary['reload_timeout_samples']}"
        
        print("✅ 所有验证通过！")
        print("\n采样计数问题已修复：")
        print("  1. ✅ 所有采样尝试都被记录（包括失败的）")
        print("  2. ✅ 区分了完全成功、部分成功、完全失败")
        print("  3. ✅ 检测到 page.reload() 超时")
        print("  4. ✅ 总采样数 = 完全成功 + 部分成功 + 完全失败")


if __name__ == '__main__':
    asyncio.run(test_timeout_detection())

