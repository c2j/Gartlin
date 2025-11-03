#!/usr/bin/env python3
"""
Pwperf 使用示例

演示如何在代码中直接调用 Pwperf 进行性能测试
"""

import asyncio
from pwperf.runner import PerformanceRunner
from pwperf.reporter import HTMLReporter, JSONReporter


async def main():
    """示例：测试 https://example.com 的性能"""
    print("🚀 开始性能测试...")

    # 配置测试参数
    runner = PerformanceRunner(
        url="https://example.com",
        vusers=10,  # 10 个并发用户
        duration=60,  # 测试 60 秒
        sampling_interval=2,  # 每 2 秒采样一次
        headless=True,  # 无头模式
        trace_enabled=False,
        verbose=True
    )

    # 执行测试
    result = runner.run()

    # 打印结果摘要
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)
    print(f"总采样数: {result['summary']['total_samples']}")
    print(f"成功率: {result['summary']['success_rate']:.2%}")
    print(f"平均 FCP: {result['metrics']['fcp']['mean']:.2f} ms")
    print(f"P90 FCP: {result['metrics']['fcp']['p90']:.2f} ms")
    print(f"P90 LCP: {result['metrics']['lcp']['p90']:.2f} ms")
    print(f"P90 TTI: {result['metrics']['tti']['p90']:.2f} ms")

    # 检查阈值
    if result.get('threshold_alerts'):
        print("\n⚠️ 阈值告警:")
        for alert in result['threshold_alerts']:
            print(f"  - {alert}")
    else:
        print("\n✅ 所有指标均在阈值范围内")

    # 生成报告
    print("\n📊 生成报告...")

    # 生成 HTML 报告
    html_reporter = HTMLReporter(
        template_dir='pwperf/templates'
    )
    html_reporter.generate(result, 'examples_report.html')
    print("✓ HTML 报告: examples_report.html")

    # 生成 JSON 报告
    JSONReporter.generate(result, 'examples_metrics.json')
    print("✓ JSON 报告: examples_metrics.json")

    print("\n🎉 测试完成！请查看报告文件。")


if __name__ == '__main__':
    asyncio.run(main())
