#!/usr/bin/env python3
"""
快速测试脚本

用于验证 Pwperf 是否正常工作
"""

from pwperf.runner import PerformanceRunner


def quick_test():
    """快速测试：5 VU 持续 30 秒"""
    print("🔍 Pwperf 快速测试")
    print("配置: 5 VU, 30 秒, 2 秒采样间隔\n")

    runner = PerformanceRunner(
        url="https://example.com",
        vusers=5,
        duration=30,
        sampling_interval=2,
        headless=True,
        verbose=True
    )

    result = runner.run()

    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)
    print(f"总采样数: {result['summary']['total_samples']}")
    print(f"成功率: {result['summary']['success_rate']:.2%}")

    for metric_name, stats in result['metrics'].items():
        if stats['count'] > 0:
            print(f"\n{metric_name}:")
            print(f"  P50: {stats['p50']:.2f} ms")
            print(f"  P90: {stats['p90']:.2f} ms")
            print(f"  P95: {stats['p95']:.2f} ms")


if __name__ == '__main__':
    quick_test()
