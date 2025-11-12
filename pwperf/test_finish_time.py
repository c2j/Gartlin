#!/usr/bin/env python3
"""测试 finish_time 指标"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from pwperf.collector import MetricCollector
from playwright.async_api import async_playwright


async def test_finish_time():
    """测试 finish_time 采集"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        print("=" * 80)
        print("测试 finish_time 指标采集")
        print("=" * 80)
        
        # 访问页面
        await page.goto('http://localhost:8002/A2/1/1', wait_until='networkidle')
        
        # 采集指标
        metrics = await MetricCollector.collect(page)
        
        print(f"\n✅ 采集成功: {metrics.get('success')}")
        print(f"\n时间指标:")
        print(f"  server_response_time (TTFB):  {metrics.get('server_response_time', 0):.2f} ms")
        print(f"  network_time:                 {metrics.get('network_time', 0):.2f} ms")
        print(f"  domContentLoaded:             {metrics.get('domContentLoaded', 0):.2f} ms")
        print(f"  load:                         {metrics.get('load', 0):.2f} ms")
        print(f"  finish_time (NEW):            {metrics.get('finish_time', 0):.2f} ms")
        print(f"  fcp:                          {metrics.get('fcp', 0):.2f} ms")
        print(f"  lcp:                          {metrics.get('lcp', 0):.2f} ms")
        print(f"  tti:                          {metrics.get('tti', 0):.2f} ms")
        
        await browser.close()
        
        print("\n✅ 测试完成！")


if __name__ == '__main__':
    asyncio.run(test_finish_time())

