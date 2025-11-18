"""TUI 数据模型"""
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class ErrorType(Enum):
    """错误类型枚举"""
    TIMEOUT = "Timeout"
    CONNECTION = "Connection"
    NAVIGATION = "Navigation"
    SCRIPT = "Script"
    UNKNOWN = "Unknown"


@dataclass
class RequestResult:
    """单次请求结果"""
    timestamp: int  # Unix 毫秒时间戳
    worker_id: int  # 工作者 ID
    success: bool  # 是否成功
    status_code: Optional[int]  # HTTP 状态码
    response_time: float  # 端到端响应时间（毫秒，Playwright 层面测量，包括 networkidle 等待）
    fcp: Optional[float]  # First Contentful Paint（毫秒）
    lcp: Optional[float]  # Largest Contentful Paint（毫秒）
    tti: Optional[float]  # Time to Interactive（毫秒）
    dom_content_loaded: Optional[float]  # DOMContentLoaded（毫秒）
    load: Optional[float]  # Load 事件（毫秒）
    data_bytes: int = 0  # 数据大小（字节）
    server_response_time: Optional[float] = None  # 服务端响应时间（毫秒，TTFB - Navigation Timing API）
    network_time: Optional[float] = None  # 网络请求时间（毫秒，包括 DNS、TCP、TLS、服务端、下载 - Navigation Timing API）
    finish_time: Optional[float] = None  # 所有资源加载完成时间（毫秒，对应 Chrome DevTools Network 面板的 Finish - Resource Timing API）


@dataclass
class ErrorResult:
    """错误结果"""
    timestamp: int  # Unix 毫秒时间戳
    worker_id: int  # 工作者 ID
    error_type: ErrorType  # 错误类型
    error_message: str  # 错误信息
    response_time: float = 0.0  # 响应时间（毫秒，如果有）


@dataclass
class WindowStats:
    """时间窗口统计"""
    # 基本统计
    requests: int  # 请求数
    success_count: int  # 成功数
    error_count: int  # 错误数
    success_rate: float  # 成功率

    # 响应时间统计（秒）
    fastest: float  # 最快
    slowest: float  # 最慢
    average: float  # 平均
    median: float  # 中位数
    p90: float  # P90
    p95: float  # P95
    p99: float  # P99

    # 数据统计
    total_bytes: int  # 总数据量（字节）
    rps: float  # 每秒请求数

    # TTFB 统计（秒）
    ttfb_p50: float = 0.0
    ttfb_p90: float = 0.0
    ttfb_p95: float = 0.0
    ttfb_mean: float = 0.0
    ttfb_min: float = 0.0
    ttfb_max: float = 0.0

    # FCP 统计（秒）
    fcp_p50: float = 0.0
    fcp_p90: float = 0.0
    fcp_p95: float = 0.0
    fcp_mean: float = 0.0
    fcp_min: float = 0.0
    fcp_max: float = 0.0

    # LCP 统计（秒）
    lcp_p50: float = 0.0
    lcp_p90: float = 0.0
    lcp_p95: float = 0.0
    lcp_mean: float = 0.0
    lcp_min: float = 0.0
    lcp_max: float = 0.0

    # TTI 统计（秒）
    tti_p50: float = 0.0
    tti_p90: float = 0.0
    tti_p95: float = 0.0
    tti_mean: float = 0.0
    tti_min: float = 0.0
    tti_max: float = 0.0

    # 保留旧字段以兼容（已废弃）
    fcp_avg: float = 0.0
    lcp_avg: float = 0.0
    tti_avg: float = 0.0


@dataclass
class TotalStats:
    """总体统计（整个测试期间的 Min/Max/Avg）"""
    # Response Time
    response_time_min: float = 0.0
    response_time_max: float = 0.0
    response_time_avg: float = 0.0

    # Server Response Time (TTFB)
    server_response_min: float = 0.0
    server_response_max: float = 0.0
    server_response_avg: float = 0.0

    # DOM Content Loaded
    dom_content_loaded_min: float = 0.0
    dom_content_loaded_max: float = 0.0
    dom_content_loaded_avg: float = 0.0

    # Load
    load_min: float = 0.0
    load_max: float = 0.0
    load_avg: float = 0.0

    # FCP
    fcp_min: float = 0.0
    fcp_max: float = 0.0
    fcp_avg: float = 0.0

    # LCP
    lcp_min: float = 0.0
    lcp_max: float = 0.0
    lcp_avg: float = 0.0

    # TTI
    tti_min: float = 0.0
    tti_max: float = 0.0
    tti_avg: float = 0.0

