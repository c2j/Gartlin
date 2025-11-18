#!/usr/bin/env python3
"""测试服务端响应时间指标 - 对比不同的时间测量方式"""
import asyncio
import time
from playwright.async_api import async_playwright


async def test_response_time_comparison():
    """对比不同的响应时间测量方式"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        print("=" * 80)
        print("响应时间对比测试 - http://localhost:8002/A2/1/1")
        print("=" * 80)

        # 测试 1: 使用 goto() + networkidle
        print("\n【测试 1】使用 page.goto() + networkidle")
        start_time = time.time() * 1000
        await page.goto('http://localhost:8002/A2/1/1', wait_until='networkidle')
        end_time = time.time() * 1000
        goto_time = end_time - start_time
        print(f"  Python 测量时间: {goto_time:.2f} ms")

        # 采集 Navigation Timing 指标
        nav_metrics = await page.evaluate("""() => {
            const navigation = performance.getEntriesByType('navigation')[0];
            if (!navigation) return null;

            return {
                fetchStart: navigation.fetchStart,
                domainLookupStart: navigation.domainLookupStart,
                domainLookupEnd: navigation.domainLookupEnd,
                connectStart: navigation.connectStart,
                connectEnd: navigation.connectEnd,
                requestStart: navigation.requestStart,
                responseStart: navigation.responseStart,
                responseEnd: navigation.responseEnd,
                domContentLoadedEventEnd: navigation.domContentLoadedEventEnd,
                loadEventEnd: navigation.loadEventEnd,

                // 计算各个阶段的时间
                dns: navigation.domainLookupEnd - navigation.domainLookupStart,
                tcp: navigation.connectEnd - navigation.connectStart,
                ttfb: navigation.responseStart - navigation.requestStart,
                download: navigation.responseEnd - navigation.responseStart,
                domProcessing: navigation.domContentLoadedEventEnd - navigation.responseEnd,
                resourceLoading: navigation.loadEventEnd - navigation.domContentLoadedEventEnd,

                // 总时间
                domContentLoaded: navigation.domContentLoadedEventEnd - navigation.fetchStart,
                load: navigation.loadEventEnd - navigation.fetchStart,
                networkTime: navigation.responseEnd - navigation.fetchStart
            };
        }""")

        if nav_metrics:
            print(f"  Navigation Timing API:")
            print(f"    - DNS 解析: {nav_metrics['dns']:.2f} ms")
            print(f"    - TCP 连接: {nav_metrics['tcp']:.2f} ms")
            print(f"    - TTFB (服务端处理): {nav_metrics['ttfb']:.2f} ms")
            print(f"    - 响应下载: {nav_metrics['download']:.2f} ms")
            print(f"    - DOM 处理: {nav_metrics['domProcessing']:.2f} ms")
            print(f"    - 资源加载: {nav_metrics['resourceLoading']:.2f} ms")
            print(f"    - Network Time (到 HTML 下载完成): {nav_metrics['networkTime']:.2f} ms")
            print(f"    - DOMContentLoaded: {nav_metrics['domContentLoaded']:.2f} ms")
            print(f"    - Load: {nav_metrics['load']:.2f} ms")

        # 测试 2: 使用 reload() + networkidle（模拟 pwperf 的方式）
        print("\n【测试 2】使用 page.reload() + networkidle (pwperf 方式)")
        start_time = time.time() * 1000
        await page.reload(wait_until='networkidle')
        end_time = time.time() * 1000
        reload_time = end_time - start_time
        print(f"  Python 测量时间: {reload_time:.2f} ms")

        # 再次采集 Navigation Timing 指标
        nav_metrics2 = await page.evaluate("""() => {
            const navigation = performance.getEntriesByType('navigation')[0];
            if (!navigation) return null;

            return {
                ttfb: navigation.responseStart - navigation.requestStart,
                networkTime: navigation.responseEnd - navigation.fetchStart,
                domContentLoaded: navigation.domContentLoadedEventEnd - navigation.fetchStart,
                load: navigation.loadEventEnd - navigation.fetchStart
            };
        }""")

        if nav_metrics2:
            print(f"  Navigation Timing API:")
            print(f"    - TTFB (服务端处理): {nav_metrics2['ttfb']:.2f} ms")
            print(f"    - Network Time: {nav_metrics2['networkTime']:.2f} ms")
            print(f"    - DOMContentLoaded: {nav_metrics2['domContentLoaded']:.2f} ms")
            print(f"    - Load: {nav_metrics2['load']:.2f} ms")

        # 测试 3: 检查所有网络请求
        print("\n【测试 3】检查所有网络请求")

        # 重新加载页面并监听网络请求
        requests = []
        responses = []

        def on_request(request):
            requests.append({
                'url': request.url,
                'method': request.method,
                'resource_type': request.resource_type
            })

        def on_response(response):
            responses.append({
                'url': response.url,
                'status': response.status,
                'resource_type': response.request.resource_type
            })

        page.on('request', on_request)
        page.on('response', on_response)

        start_time = time.time() * 1000
        await page.reload(wait_until='networkidle')
        end_time = time.time() * 1000
        reload_with_monitoring = end_time - start_time

        print(f"  Python 测量时间: {reload_with_monitoring:.2f} ms")
        print(f"  总请求数: {len(requests)}")
        print(f"  总响应数: {len(responses)}")

        # 按资源类型分组
        resource_types = {}
        for resp in responses:
            rt = resp['resource_type']
            if rt not in resource_types:
                resource_types[rt] = 0
            resource_types[rt] += 1

        print(f"  资源类型分布:")
        for rt, count in sorted(resource_types.items()):
            print(f"    - {rt}: {count}")

        await browser.close()

        # 总结
        print("\n" + "=" * 80)
        print("总结")
        print("=" * 80)
        print(f"goto() + networkidle:   {goto_time:.2f} ms")
        print(f"reload() + networkidle:  {reload_time:.2f} ms")
        print(f"reload() + 监听网络:     {reload_with_monitoring:.2f} ms")

        if nav_metrics:
            print(f"\nNavigation Timing API 指标:")
            print(f"  TTFB (服务端处理):     {nav_metrics['ttfb']:.2f} ms")
            print(f"  Network Time:          {nav_metrics['networkTime']:.2f} ms")
            print(f"  DOMContentLoaded:      {nav_metrics['domContentLoaded']:.2f} ms")
            print(f"  Load:                  {nav_metrics['load']:.2f} ms")

        print("\n✅ 测试完成！")


if __name__ == '__main__':
    asyncio.run(test_response_time_comparison())

