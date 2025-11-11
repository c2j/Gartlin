"""
数据模型模式定义
使用 Pydantic 进行数据验证
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum


class TestStatus(str, Enum):
    """测试状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"


class TestConfig(BaseModel):
    """测试配置"""
    name: Optional[str] = None
    url: str = Field(..., description="测试页面 URL")
    vusers: int = Field(..., gt=0, le=50, description="虚拟用户数")
    duration: int = Field(..., gt=0, le=3600, description="测试时长（秒）")
    sampling_interval: int = Field(default=2, gt=0, le=60, description="采样间隔（秒）")
    timeout: int = Field(default=30, ge=5, le=600, description="页面加载超时时间（秒）")
    headless: bool = Field(default=True, description="无头模式")


class ConcurrentMetrics(BaseModel):
    """并发数指标"""
    currentVU: int
    activeConnections: int
    maxVU: int
    trend: str  # 'up' | 'down' | 'stable'


class ResponseTimeMetrics(BaseModel):
    """响应时间指标"""
    p50: float
    p90: float
    p95: float
    p99: float
    avg: float
    min: float
    max: float
    trend: str  # 'up' | 'down' | 'stable'


class TPSMetrics(BaseModel):
    """TPS 指标"""
    current: float
    avg: float
    peak: float
    trend: str  # 'up' | 'down' | 'stable'


class RealtimeData(BaseModel):
    """实时数据"""
    testId: str
    timestamp: float
    elapsed: float
    total: float
    concurrentMetrics: ConcurrentMetrics
    responseTimeMetrics: ResponseTimeMetrics
    tpsMetrics: TPSMetrics


class TestRecord(BaseModel):
    """测试记录"""
    id: str
    name: Optional[str]
    url: str
    vusers: int
    duration: int
    status: TestStatus
    start_time: str
    end_time: Optional[str]
    summary: Optional[Dict[str, Any]]


class TestSummary(BaseModel):
    """测试摘要"""
    total_samples: int
    success_rate: float
    metrics: Dict[str, Any]
    threshold_alerts: list
