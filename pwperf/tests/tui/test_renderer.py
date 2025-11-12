"""测试 TUI 渲染器"""
import time
import asyncio
import pytest
from pwperf.tui.models import RequestResult, ErrorResult, ErrorType
from pwperf.tui.renderer import TUIRenderer


class TestTUIRenderer:
    """测试 TUIRenderer 类"""
    
    def test_init(self):
        """测试初始化"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(
            result_queue=queue,
            total_requests=100,
            duration=None,
            fps=16
        )
        
        assert renderer.total_requests == 100
        assert renderer.duration is None
        assert renderer.fps == 16
        assert renderer.running is False
    
    def test_consume_results(self):
        """测试消费结果"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=10)
        
        # 添加一些结果到队列
        for i in range(5):
            result = RequestResult(
                timestamp=int(time.time() * 1000),
                worker_id=i,
                success=True,
                status_code=200,
                response_time=100.0,
                fcp=50.0,
                lcp=80.0,
                tti=120.0,
                dom_content_loaded=60.0,
                load=90.0,
                data_bytes=1024
            )
            queue.put_nowait(result)
        
        # 消费结果
        renderer._consume_results()
        
        assert renderer.completed_requests == 5
        assert len(renderer.aggregator.all_results) == 5
    
    def test_build_layout(self):
        """测试构建布局"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=100)
        
        # 添加一些测试数据
        for i in range(10):
            result = RequestResult(
                timestamp=int(time.time() * 1000),
                worker_id=i % 3,
                success=True,
                status_code=200,
                response_time=100.0 + i * 10,
                fcp=50.0,
                lcp=80.0,
                tti=120.0,
                dom_content_loaded=60.0,
                load=90.0,
                data_bytes=1024
            )
            renderer.aggregator.add_result(result)
            renderer.completed_requests += 1
        
        # 构建布局（不应该抛出异常）
        layout = renderer._build_layout()
        
        assert layout is not None
    
    def test_build_progress_fixed_requests(self):
        """测试构建进度条（固定次数模式）"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=100)
        renderer.completed_requests = 50
        
        panel = renderer._build_progress()
        
        assert panel is not None
        assert "Progress" in panel.title
    
    def test_build_progress_duration(self):
        """测试构建进度条（持续时长模式）"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, duration=60)
        
        panel = renderer._build_progress()
        
        assert panel is not None
        assert "Progress" in panel.title
    
    def test_build_stats_panel(self):
        """测试构建统计面板"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=100)
        
        # 添加一些测试数据
        now = int(time.time() * 1000)
        for i in range(10):
            result = RequestResult(
                timestamp=now - i * 100,
                worker_id=i % 3,
                success=True,
                status_code=200,
                response_time=100.0 + i * 10,
                fcp=50.0,
                lcp=80.0,
                tti=120.0,
                dom_content_loaded=60.0,
                load=90.0,
                data_bytes=1024
            )
            renderer.aggregator.add_result(result)
        
        panel = renderer._build_stats_panel()
        
        assert panel is not None
        assert "Stats" in panel.title
    
    def test_build_status_panel(self):
        """测试构建状态码面板"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=100)
        
        # 添加一些测试数据
        now = int(time.time() * 1000)
        for code in [200, 200, 200, 404, 500]:
            result = RequestResult(
                timestamp=now,
                worker_id=1,
                success=code == 200,
                status_code=code,
                response_time=100.0,
                fcp=50.0,
                lcp=80.0,
                tti=120.0,
                dom_content_loaded=60.0,
                load=90.0,
                data_bytes=1024
            )
            renderer.aggregator.add_result(result)
        
        panel = renderer._build_status_panel()
        
        assert panel is not None
        assert "Distribution" in panel.title
    
    def test_build_timeseries_panel(self):
        """测试构建时间序列面板"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=100)
        
        # 添加一些测试数据
        now = int(time.time() * 1000)
        for i in range(20):
            result = RequestResult(
                timestamp=now - i * 50,
                worker_id=i % 3,
                success=True,
                status_code=200,
                response_time=100.0,
                fcp=50.0,
                lcp=80.0,
                tti=120.0,
                dom_content_loaded=60.0,
                load=90.0,
                data_bytes=1024
            )
            renderer.aggregator.add_result(result)
        
        panel = renderer._build_timeseries_panel()
        
        assert panel is not None
        assert "Requests" in panel.title
    
    def test_build_histogram_panel(self):
        """测试构建直方图面板"""
        queue = asyncio.Queue()
        renderer = TUIRenderer(result_queue=queue, total_requests=100)
        
        # 添加不同响应时间的测试数据
        now = int(time.time() * 1000)
        response_times = [30, 80, 150, 300, 800, 1500]
        
        for rt in response_times:
            result = RequestResult(
                timestamp=now,
                worker_id=1,
                success=True,
                status_code=200,
                response_time=float(rt),
                fcp=50.0,
                lcp=80.0,
                tti=120.0,
                dom_content_loaded=60.0,
                load=90.0,
                data_bytes=1024
            )
            renderer.aggregator.add_result(result)
        
        panel = renderer._build_histogram_panel()
        
        assert panel is not None
        assert "Histogram" in panel.title


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

