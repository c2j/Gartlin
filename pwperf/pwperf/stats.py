"""统计计算模块"""
from typing import List, Dict, Any
import pandas as pd
import numpy as np


class StatsCalculator:
    """性能指标统计计算器"""

    # 需要统计的指标列表
    METRICS = ['response_time', 'finish_time', 'server_response_time', 'network_time', 'fcp', 'lcp', 'tti', 'domContentLoaded', 'load', 'jsHeap']

    @classmethod
    def calculate(cls, samples: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算所有性能指标的统计值

        Args:
            samples: 样本列表

        Returns:
            包含所有统计值的字典
        """
        # 分类样本
        valid_samples = []  # 完全成功的样本
        partial_samples = []  # 部分成功的样本
        failed_samples = []  # 完全失败的样本
        reload_timeout_samples = []  # reload 超时的样本

        for s in samples:
            validation = s.get('validation', {})

            if validation.get('is_valid', False):
                # 完全有效的样本
                valid_samples.append(s)
            elif validation.get('is_partial', False):
                # 部分成功的样本
                partial_samples.append(s)
                if validation.get('has_reload_timeout', False):
                    reload_timeout_samples.append(s)
            else:
                # 完全失败的样本
                failed_samples.append(s)
                if validation.get('has_reload_timeout', False):
                    reload_timeout_samples.append(s)

        # 计算总览
        summary = {
            'total_samples': len(samples),
            'valid_samples': len(valid_samples),
            'partial_samples': len(partial_samples),
            'failed_samples': len(failed_samples),
            'reload_timeout_samples': len(reload_timeout_samples),
            'success_rate': len(valid_samples) / len(samples) if samples else 0,
            'partial_success_rate': len(partial_samples) / len(samples) if samples else 0,
            'failure_rate': len(failed_samples) / len(samples) if samples else 0,
            'test_start_time': samples[0]['timestamp'] if samples else 0,
            'test_end_time': samples[-1]['timestamp'] if samples else 0,
            'test_duration': samples[-1]['timestamp'] - samples[0]['timestamp'] if len(samples) > 1 else 0
        }

        # 计算每个指标的统计值
        metrics = {}
        for metric in cls.METRICS:
            values = [s[metric] for s in valid_samples if metric in s and s[metric] is not None and s[metric] > 0]
            if values:
                metrics[metric] = cls._calculate_metric_stats(values)
            else:
                metrics[metric] = cls._empty_stats()

        # 阈值检查
        threshold_alerts = cls._check_thresholds(metrics, summary['success_rate'])

        result = {
            'summary': summary,
            'metrics': metrics,
            'samples': valid_samples,
            'threshold_alerts': threshold_alerts
        }

        return result

    @staticmethod
    def _calculate_metric_stats(values: List[float]) -> Dict[str, float]:
        """计算单个指标的统计值"""
        series = pd.Series(values)

        return {
            'count': int(len(values)),
            'mean': float(series.mean()),
            'median': float(series.median()),
            'std': float(series.std()),
            'min': float(series.min()),
            'max': float(series.max()),
            'p50': float(series.quantile(0.50)),
            'p90': float(series.quantile(0.90)),
            'p95': float(series.quantile(0.95)),
            'p99': float(series.quantile(0.99)),
            # 95% 置信区间
            'ci95_lower': float(series.quantile(0.05)),
            'ci95_upper': float(series.quantile(0.95))
        }

    @staticmethod
    def _empty_stats() -> Dict[str, float]:
        """返回空统计值"""
        return {
            'count': 0,
            'mean': 0.0,
            'median': 0.0,
            'std': 0.0,
            'min': 0.0,
            'max': 0.0,
            'p50': 0.0,
            'p90': 0.0,
            'p95': 0.0,
            'p99': 0.0,
            'ci95_lower': 0.0,
            'ci95_upper': 0.0,
            'unavailable': True  # 标记为不可用（用于 JSHeap）
        }

    @staticmethod
    def _check_thresholds(metrics: Dict[str, Any], success_rate: float) -> List[str]:
        """检查性能阈值

        阈值设置：
        - 成功率 < 95%
        - 端到端响应时间 P90 > 8000ms
        - TTI P90 > 5000ms
        - FCP P90 > 3000ms
        - LCP P90 > 4000ms

        Args:
            metrics: 性能指标
            success_rate: 成功率

        Returns:
            告警列表
        """
        alerts = []

        # 检查成功率
        if success_rate < 0.95:
            alerts.append(f"成功率过低: {success_rate:.2%} (阈值: 95%)")

        # 检查端到端响应时间
        if 'response_time' in metrics and metrics['response_time']['p90'] > 8000:
            alerts.append(f"端到端响应时间 P90 过高: {metrics['response_time']['p90']:.2f}ms (阈值: 8000ms)")

        # 检查服务端响应时间
        if 'server_response_time' in metrics and metrics['server_response_time']['p90'] > 3000:
            alerts.append(f"服务端响应时间 P90 过高: {metrics['server_response_time']['p90']:.2f}ms (阈值: 3000ms)")

        # 检查 TTI
        if 'tti' in metrics and metrics['tti']['p90'] > 5000:
            alerts.append(f"TTI P90 过高: {metrics['tti']['p90']:.2f}ms (阈值: 5000ms)")

        # 检查 FCP
        if 'fcp' in metrics and metrics['fcp']['p90'] > 3000:
            alerts.append(f"FCP P90 过高: {metrics['fcp']['p90']:.2f}ms (阈值: 3000ms)")

        # 检查 LCP
        if 'lcp' in metrics and metrics['lcp']['p90'] > 4000:
            alerts.append(f"LCP P90 过高: {metrics['lcp']['p90']:.2f}ms (阈值: 4000ms)")

        return alerts

    @staticmethod
    def format_metric_name(metric: str) -> str:
        """格式化指标名称为中文

        Args:
            metric: 指标英文名

        Returns:
            指标中文名
        """
        names = {
            'response_time': '端到端响应时间 (E2E)',
            'finish_time': '资源加载完成时间 (Finish)',
            'server_response_time': '服务端响应时间 (TTFB)',
            'network_time': '网络请求时间 (Network)',
            'fcp': '首次内容绘制 (FCP)',
            'lcp': '最大内容绘制 (LCP)',
            'tti': '可交互时间 (TTI)',
            'domContentLoaded': 'DOM 内容加载完成 (DCL)',
            'load': '页面完全加载 (Load)',
            'jsHeap': 'JS 堆内存使用'
        }
        return names.get(metric, metric)
