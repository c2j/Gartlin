"""测试 TUI 聚合器"""
import time
import pytest
from pwperf.tui.models import RequestResult, ErrorResult, ErrorType
from pwperf.tui.aggregator import TUIAggregator, TimeScale


class TestTUIAggregator:
    """测试 TUIAggregator 类"""
    
    def test_init(self):
        """测试初始化"""
        agg = TUIAggregator()
        assert agg.timescale == TimeScale.S_1
        assert agg.auto_timescale is True
        assert len(agg.all_results) == 0
    
    def test_add_request_result(self):
        """测试添加请求结果"""
        agg = TUIAggregator()
        
        result = RequestResult(
            timestamp=int(time.time() * 1000),
            worker_id=1,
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
        
        agg.add_result(result)
        
        assert len(agg.all_results) == 1
        assert agg.status_codes[200] == 1
    
    def test_add_error_result(self):
        """测试添加错误结果"""
        agg = TUIAggregator()
        
        error = ErrorResult(
            timestamp=int(time.time() * 1000),
            worker_id=1,
            error_type=ErrorType.TIMEOUT,
            error_message="Request timeout",
            response_time=30000.0
        )
        
        agg.add_result(error)
        
        assert len(agg.all_results) == 1
        assert agg.errors[ErrorType.TIMEOUT.value] == 1
    
    def test_get_window_stats_empty(self):
        """测试空窗口统计"""
        agg = TUIAggregator()
        stats = agg.get_window_stats()
        
        assert stats.requests == 0
        assert stats.success_count == 0
        assert stats.error_count == 0
    
    def test_get_window_stats_with_data(self):
        """测试有数据的窗口统计"""
        agg = TUIAggregator()
        
        # 添加多个结果
        now = int(time.time() * 1000)
        for i in range(10):
            result = RequestResult(
                timestamp=now - i * 100,  # 最近 1 秒内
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
            agg.add_result(result)
        
        stats = agg.get_window_stats()
        
        assert stats.requests == 10
        assert stats.success_count == 10
        assert stats.error_count == 0
        assert stats.success_rate == 1.0
        assert stats.fastest > 0
        assert stats.slowest > 0
        assert stats.average > 0
    
    def test_get_status_distribution(self):
        """测试状态码分布"""
        agg = TUIAggregator()
        
        # 添加不同状态码的结果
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
            agg.add_result(result)
        
        dist = agg.get_status_distribution()
        
        assert len(dist) == 3
        assert dist[0][0] == 200  # 最多的状态码
        assert dist[0][1] == 3  # 数量
        assert dist[0][2] == 0.6  # 百分比
    
    def test_get_error_distribution(self):
        """测试错误分布"""
        agg = TUIAggregator()
        
        # 添加不同类型的错误
        now = int(time.time() * 1000)
        for error_type in [ErrorType.TIMEOUT, ErrorType.TIMEOUT, ErrorType.CONNECTION]:
            error = ErrorResult(
                timestamp=now,
                worker_id=1,
                error_type=error_type,
                error_message="Error",
                response_time=0.0
            )
            agg.add_result(error)
        
        dist = agg.get_error_distribution()
        
        assert len(dist) == 2
        assert dist[0][0] == ErrorType.TIMEOUT.value
        assert dist[0][1] == 2
    
    def test_zoom_in(self):
        """测试缩小时间尺度"""
        agg = TUIAggregator(timescale=TimeScale.S_1)
        
        result = agg.zoom_in()
        
        assert result is True
        assert agg.timescale == TimeScale.MS_100
        assert agg.auto_timescale is False
    
    def test_zoom_out(self):
        """测试放大时间尺度"""
        agg = TUIAggregator(timescale=TimeScale.S_1)
        
        result = agg.zoom_out()
        
        assert result is True
        assert agg.timescale == TimeScale.S_5
        assert agg.auto_timescale is False
    
    def test_toggle_auto_timescale(self):
        """测试切换自动时间尺度"""
        agg = TUIAggregator(auto_timescale=True)
        
        result = agg.toggle_auto_timescale()
        assert result is False
        assert agg.auto_timescale is False
        
        result = agg.toggle_auto_timescale()
        assert result is True
        assert agg.auto_timescale is True
    
    def test_update_auto_timescale(self):
        """测试自动更新时间尺度"""
        agg = TUIAggregator(auto_timescale=True)
        
        # 短时间测试
        agg.update_auto_timescale(10)
        assert agg.timescale == TimeScale.MS_100
        
        # 中等时间测试
        agg.update_auto_timescale(60)
        assert agg.timescale == TimeScale.S_1
        
        # 长时间测试
        agg.update_auto_timescale(300)
        assert agg.timescale == TimeScale.S_5
        
        # 超长时间测试
        agg.update_auto_timescale(600)
        assert agg.timescale == TimeScale.S_10
    
    def test_get_histogram_data(self):
        """测试获取直方图数据"""
        agg = TUIAggregator()
        
        # 添加不同响应时间的结果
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
            agg.add_result(result)
        
        histogram = agg.get_histogram_data()
        
        assert len(histogram) == 6
        assert histogram[0][0] == "0-50ms"
        assert histogram[5][0] == "1s+"
    
    def test_get_timeseries_data(self):
        """测试获取时间序列数据"""
        agg = TUIAggregator()
        
        timeseries = agg.get_timeseries_data()
        
        assert len(timeseries) == 32
        assert all(count >= 0 for count in timeseries)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

