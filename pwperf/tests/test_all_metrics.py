#!/usr/bin/env python3
"""测试所有时间指标"""
import asyncio
import time
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from pwperf.collector import MetricCollector
from playwright.async_api import async_playwright


async def test_all_metrics():
    """测试所有时间指标"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        print("=" * 80)
        print("测试所有时间指标 - 对比 Chrome DevTools")
        print("URL: http://localhost:8002/A2/1/1")
        print("=" * 80)
        
        # 先访问一次
        await page.goto('http://localhost:8002/A2/1/1', wait_until='networkidle')
        
        # 开始测量（模拟 pwperf 的方式）
        print("\n【测试】模拟 pwperf 的测量方式")
        
        e2e_start_time = time.time() * 1000
        print(f"\n⏱️  开始时间: {e2e_start_time:.2f} ms")
        
        # 刷新页面
        await page.reload(wait_until='networkidle')
        
        e2e_end_time = time.time() * 1000
        print(f"⏱️  结束时间: {e2e_end_time:.2f} ms")
        
        response_time = e2e_end_time - e2e_start_time
        print(f"\n✅ Python 测量的 response_time: {response_time:.2f} ms")
        
        # 采集指标
        metrics = await MetricCollector.collect(page)
        
        print("\n" + "=" * 80)
        print("所有时间指标")
        print("=" * 80)
        
        print(f"\n📊 Playwright 层面测量:")
        print(f"  response_time (E2E):          {response_time:.2f} ms")
        
        print(f"\n📊 Performance API 测量:")
        print(f"  server_response_time (TTFB):  {metrics.get('server_response_time', 0):.2f} ms")
        print(f"  network_time:                 {metrics.get('network_time', 0):.2f} ms")
        print(f"  domContentLoaded:             {metrics.get('domContentLoaded', 0):.2f} ms")
        print(f"  load:                         {metrics.get('load', 0):.2f} ms")
        print(f"  finish_time (NEW):            {metrics.get('finish_time', 0):.2f} ms  ⭐ 对应 Chrome DevTools Finish")
        print(f"  fcp:                          {metrics.get('fcp', 0):.2f} ms")
        print(f"  lcp:                          {metrics.get('lcp', 0):.2f} ms")
        print(f"  tti:                          {metrics.get('tti', 0):.2f} ms")
        
        print(f"\n📏 差异分析:")
        finish_time = metrics.get('finish_time', 0)
        if finish_time > 0:
            diff = response_time - finish_time
            print(f"  response_time - finish_time = {diff:.2f} ms")
            print(f"  这个差异应该接近 500ms (networkidle 等待时间)")
            
            if 400 <= diff <= 600:
                print(f"  ✅ 差异在合理范围内 (400-600ms)")
            else:
                print(f"  ⚠️  差异不在预期范围内")
        
        print(f"\n📊 对应 Chrome DevTools Network 面板:")
        print(f"  Finish:          {finish_time:.0f} ms ({finish_time / 1000:.2f} s)")
        print(f"  DOMContentLoaded: {metrics.get('domContentLoaded', 0):.0f} ms")
        print(f"  Load:            {metrics.get('load', 0):.0f} ms")
        
        await browser.close()
        
        print("\n✅ 测试完成！")
        
        return {
            'response_time': response_time,
            'finish_time': finish_time,
            'server_response_time': metrics.get('server_response_time', 0),
            'network_time': metrics.get('network_time', 0),
            'domContentLoaded': metrics.get('domContentLoaded', 0),
            'load': metrics.get('load', 0)
        }


async def run_multiple_tests(count=3):
    """运行多次测试"""
    print("\n" + "=" * 80)
    print(f"运行 {count} 次测试，统计结果")
    print("=" * 80)
    
    results = []
    for i in range(count):
        print(f"\n{'=' * 80}")
        print(f"第 {i + 1}/{count} 次测试")
        print(f"{'=' * 80}")
        result = await test_all_metrics()
        results.append(result)
        
        if i < count - 1:
            print("\n⏳ 等待 2 秒后开始下一次测试...")
            await asyncio.sleep(2)
    
    # 统计
    print("\n\n" + "=" * 80)
    print("统计结果")
    print("=" * 80)
    
    for key in ['response_time', 'finish_time', 'server_response_time', 'network_time', 'domContentLoaded', 'load']:
        values = [r[key] for r in results]
        print(f"\n{key}:")
        print(f"  最小值: {min(values):.2f} ms")
        print(f"  最大值: {max(values):.2f} ms")
        print(f"  平均值: {sum(values) / len(values):.2f} ms")
    
    # 计算差异
    diffs = [r['response_time'] - r['finish_time'] for r in results]
    print(f"\nresponse_time - finish_time (networkidle 等待):")
    print(f"  最小值: {min(diffs):.2f} ms")
    print(f"  最大值: {max(diffs):.2f} ms")
    print(f"  平均值: {sum(diffs) / len(diffs):.2f} ms")


if __name__ == '__main__':
    asyncio.run(run_multiple_tests(3))

