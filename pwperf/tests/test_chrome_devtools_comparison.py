#!/usr/bin/env python3
"""对比 pwperf 测量的时间与 Chrome DevTools Network 面板的时间"""
import asyncio
import time
from playwright.async_api import async_playwright


async def test_chrome_devtools_timing():
    """测试并对比不同的时间测量方式"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        print("=" * 80)
        print("Chrome DevTools Network 时间对比测试")
        print("URL: http://localhost:8002/A2/1/1")
        print("=" * 80)
        
        # 收集所有网络请求
        requests_list = []
        responses_list = []
        request_start_times = {}
        request_end_times = {}
        
        def on_request(request):
            requests_list.append(request)
            request_start_times[request.url] = time.time() * 1000
        
        def on_response(response):
            responses_list.append(response)
        
        def on_request_finished(request):
            request_end_times[request.url] = time.time() * 1000
        
        page.on('request', on_request)
        page.on('response', on_response)
        page.on('requestfinished', on_request_finished)
        
        # 测试：使用 reload() + networkidle（模拟 pwperf）
        print("\n【测试】使用 page.reload() + networkidle (pwperf 方式)")
        
        # 先访问一次页面
        await page.goto('http://localhost:8002/A2/1/1', wait_until='networkidle')
        
        # 清空之前的记录
        requests_list.clear()
        responses_list.clear()
        request_start_times.clear()
        request_end_times.clear()
        
        # 开始测量
        e2e_start_time = time.time() * 1000
        print(f"\n⏱️  开始时间: {e2e_start_time:.2f} ms")
        
        # 刷新页面
        await page.reload(wait_until='networkidle')
        
        e2e_end_time = time.time() * 1000
        print(f"⏱️  结束时间: {e2e_end_time:.2f} ms")
        
        response_time = e2e_end_time - e2e_start_time
        print(f"\n✅ Python 测量的 response_time: {response_time:.2f} ms")
        
        # 等待一下，确保所有请求都完成
        await asyncio.sleep(0.5)
        
        # 采集 Navigation Timing 和 Resource Timing
        timing_data = await page.evaluate("""() => {
            const result = {
                navigation: null,
                resources: [],
                summary: {
                    total_requests: 0,
                    total_transfer_size: 0,
                    total_encoded_size: 0,
                    total_decoded_size: 0,
                    finish_time: 0,
                    dom_content_loaded: 0,
                    load: 0
                }
            };
            
            // 1. Navigation Timing
            const navigation = performance.getEntriesByType('navigation')[0];
            if (navigation) {
                result.navigation = {
                    fetchStart: navigation.fetchStart,
                    domContentLoadedEventEnd: navigation.domContentLoadedEventEnd,
                    loadEventEnd: navigation.loadEventEnd,
                    duration: navigation.duration,
                    
                    // 计算时间
                    domContentLoaded: navigation.domContentLoadedEventEnd - navigation.fetchStart,
                    load: navigation.loadEventEnd - navigation.fetchStart
                };
                
                result.summary.dom_content_loaded = result.navigation.domContentLoaded;
                result.summary.load = result.navigation.load;
            }
            
            // 2. Resource Timing
            const resources = performance.getEntriesByType('resource');
            let maxFinishTime = 0;
            
            for (const resource of resources) {
                const finishTime = resource.fetchStart + resource.duration;
                if (finishTime > maxFinishTime) {
                    maxFinishTime = finishTime;
                }
                
                result.resources.push({
                    name: resource.name,
                    type: resource.initiatorType,
                    duration: resource.duration,
                    transferSize: resource.transferSize || 0,
                    encodedBodySize: resource.encodedBodySize || 0,
                    decodedBodySize: resource.decodedBodySize || 0,
                    fetchStart: resource.fetchStart,
                    finishTime: finishTime
                });
                
                result.summary.total_transfer_size += resource.transferSize || 0;
                result.summary.total_encoded_size += resource.encodedBodySize || 0;
                result.summary.total_decoded_size += resource.decodedBodySize || 0;
            }
            
            result.summary.total_requests = resources.length + 1; // +1 for document
            
            // Finish time = 最后一个资源完成的时间
            if (navigation) {
                result.summary.finish_time = maxFinishTime - navigation.fetchStart;
            }
            
            return result;
        }""")
        
        # 打印结果
        print("\n" + "=" * 80)
        print("Chrome DevTools Network 面板数据（通过 Performance API 获取）")
        print("=" * 80)
        
        summary = timing_data['summary']
        print(f"\n📊 总览:")
        print(f"  {summary['total_requests']} requests")
        print(f"  {summary['total_transfer_size'] / 1024:.1f} kB transferred")
        print(f"  {summary['total_decoded_size'] / 1024:.1f} kB resources")
        print(f"  Finish: {summary['finish_time']:.0f} ms ({summary['finish_time'] / 1000:.2f} s)")
        print(f"  DOMContentLoaded: {summary['dom_content_loaded']:.0f} ms")
        print(f"  Load: {summary['load']:.0f} ms")
        
        # 对比
        print("\n" + "=" * 80)
        print("对比分析")
        print("=" * 80)
        print(f"\n1️⃣  pwperf 测量的 response_time:     {response_time:.2f} ms")
        print(f"2️⃣  Performance API 的 Finish time:  {summary['finish_time']:.2f} ms")
        print(f"3️⃣  Navigation Timing 的 Load:       {summary['load']:.2f} ms")
        print(f"4️⃣  Navigation Timing 的 DCL:        {summary['dom_content_loaded']:.2f} ms")
        
        # 计算差异
        diff = abs(response_time - summary['finish_time'])
        diff_percent = (diff / summary['finish_time'] * 100) if summary['finish_time'] > 0 else 0
        
        print(f"\n📏 差异分析:")
        print(f"  pwperf vs Finish time: {diff:.2f} ms ({diff_percent:.1f}%)")
        
        if diff_percent < 5:
            print(f"  ✅ 差异很小（< 5%），测量准确！")
        elif diff_percent < 10:
            print(f"  ⚠️  差异较小（< 10%），基本准确")
        else:
            print(f"  ❌ 差异较大（>= 10%），需要调查")
        
        # 显示资源加载详情（前 10 个和最后 10 个）
        print("\n" + "=" * 80)
        print("资源加载详情")
        print("=" * 80)
        
        resources = timing_data['resources']
        resources_sorted = sorted(resources, key=lambda x: x['finishTime'])
        
        print(f"\n总共 {len(resources)} 个资源")
        
        if len(resources) > 0:
            print(f"\n最早完成的 5 个资源:")
            for i, res in enumerate(resources_sorted[:5], 1):
                print(f"  {i}. {res['type']:10s} {res['duration']:7.1f}ms  {res['name'][:60]}")
            
            print(f"\n最晚完成的 5 个资源:")
            for i, res in enumerate(resources_sorted[-5:], len(resources) - 4):
                print(f"  {i}. {res['type']:10s} {res['duration']:7.1f}ms  finish at {res['finishTime']:.1f}ms  {res['name'][:50]}")
        
        await browser.close()
        
        print("\n✅ 测试完成！")
        
        return {
            'pwperf_response_time': response_time,
            'finish_time': summary['finish_time'],
            'load_time': summary['load'],
            'dcl_time': summary['dom_content_loaded'],
            'total_requests': summary['total_requests']
        }


async def run_multiple_tests(count=5):
    """运行多次测试，统计结果"""
    print("\n" + "=" * 80)
    print(f"运行 {count} 次测试，统计结果")
    print("=" * 80)
    
    results = []
    for i in range(count):
        print(f"\n{'=' * 80}")
        print(f"第 {i + 1}/{count} 次测试")
        print(f"{'=' * 80}")
        result = await test_chrome_devtools_timing()
        results.append(result)
        
        if i < count - 1:
            print("\n⏳ 等待 2 秒后开始下一次测试...")
            await asyncio.sleep(2)
    
    # 统计
    print("\n\n" + "=" * 80)
    print("统计结果")
    print("=" * 80)
    
    pwperf_times = [r['pwperf_response_time'] for r in results]
    finish_times = [r['finish_time'] for r in results]
    
    print(f"\npwperf response_time:")
    print(f"  最小值: {min(pwperf_times):.2f} ms")
    print(f"  最大值: {max(pwperf_times):.2f} ms")
    print(f"  平均值: {sum(pwperf_times) / len(pwperf_times):.2f} ms")
    
    print(f"\nPerformance API Finish time:")
    print(f"  最小值: {min(finish_times):.2f} ms")
    print(f"  最大值: {max(finish_times):.2f} ms")
    print(f"  平均值: {sum(finish_times) / len(finish_times):.2f} ms")
    
    print(f"\n差异:")
    diffs = [abs(pwperf_times[i] - finish_times[i]) for i in range(len(results))]
    print(f"  最小差异: {min(diffs):.2f} ms")
    print(f"  最大差异: {max(diffs):.2f} ms")
    print(f"  平均差异: {sum(diffs) / len(diffs):.2f} ms")


if __name__ == '__main__':
    # 运行单次测试
    # asyncio.run(test_chrome_devtools_timing())
    
    # 运行多次测试
    asyncio.run(run_multiple_tests(5))

