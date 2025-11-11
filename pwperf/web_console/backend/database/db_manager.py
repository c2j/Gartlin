"""
数据库管理器
负责测试记录和实时数据的存储
"""

import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
import os


class TestDatabase:
    """测试数据库管理器"""

    def __init__(self, db_path: str = "pwperf_console.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 测试记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tests (
                id TEXT PRIMARY KEY,
                name TEXT,
                url TEXT NOT NULL,
                vusers INTEGER NOT NULL,
                duration INTEGER NOT NULL,
                sampling_interval INTEGER NOT NULL,
                status TEXT NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME,
                summary TEXT
            )
        """)

        # 实时指标聚合表（每 5 秒存储一次）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS realtime_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT NOT NULL,
                metric_time DATETIME NOT NULL,
                elapsed_seconds INTEGER NOT NULL,
                concurrent_current_vu INTEGER,
                concurrent_active_connections INTEGER,
                concurrent_max_vu INTEGER,
                response_p50 REAL,
                response_p90 REAL,
                response_p95 REAL,
                response_p99 REAL,
                response_avg REAL,
                response_min REAL,
                response_max REAL,
                tps_current REAL,
                tps_avg REAL,
                tps_peak REAL,
                FOREIGN KEY (test_id) REFERENCES tests (id)
            )
        """)

        # 详细请求记录表（存储每个请求的详细信息）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS request_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT NOT NULL,
                request_time DATETIME NOT NULL,
                vu_id INTEGER,
                request_url TEXT,
                method TEXT,
                status_code INTEGER,
                response_time REAL,
                error_message TEXT,
                request_size INTEGER,
                response_size INTEGER,
                FOREIGN KEY (test_id) REFERENCES tests (id)
            )
        """)

        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tests_status ON tests(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tests_start_time ON tests(start_time)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_realtime_metrics_test_id ON realtime_metrics(test_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_request_details_test_id ON request_details(test_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_request_details_time ON request_details(request_time)")

        conn.commit()
        conn.close()

    def create_test(self, test_id: str, config: Dict[str, Any]) -> None:
        """创建测试记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tests (id, name, url, vusers, duration, sampling_interval, status, start_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            config.get('name'),
            config['url'],
            config['vusers'],
            config['duration'],
            config['sampling_interval'],
            'running',
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()

    def update_test_status(self, test_id: str, status: str, summary: Optional[Dict[str, Any]] = None) -> None:
        """更新测试状态"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if summary:
            cursor.execute("""
                UPDATE tests SET status = ?, end_time = ?, summary = ?
                WHERE id = ?
            """, (status, datetime.now().isoformat(), json.dumps(summary), test_id))
        else:
            cursor.execute("""
                UPDATE tests SET status = ?
                WHERE id = ?
            """, (status, test_id))
        conn.commit()
        conn.close()

    def get_test_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取测试历史记录"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 允许通过列名访问
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, url, vusers, duration, status, start_time, end_time, summary
            FROM tests
            ORDER BY start_time DESC
            LIMIT ?
        """, (limit,))
        tests = []
        for row in cursor.fetchall():
            test = {
                'id': row['id'],
                'name': row['name'],
                'url': row['url'],
                'vusers': row['vusers'],
                'duration': row['duration'],
                'status': row['status'],
                'start_time': row['start_time'],
                'end_time': row['end_time'],
                'summary': json.loads(row['summary']) if row['summary'] else None
            }
            tests.append(test)
        conn.close()
        return tests

    def save_realtime_metrics(self, test_id: str, metrics: Dict[str, Any]) -> None:
        """保存实时指标数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        concurrent = metrics.get('concurrentMetrics', {})
        response = metrics.get('responseTimeMetrics', {})
        tps = metrics.get('tpsMetrics', {})

        cursor.execute("""
            INSERT INTO realtime_metrics (
                test_id, metric_time, elapsed_seconds,
                concurrent_current_vu, concurrent_active_connections, concurrent_max_vu,
                response_p50, response_p90, response_p95, response_p99,
                response_avg, response_min, response_max,
                tps_current, tps_avg, tps_peak
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            datetime.now().isoformat(),
            metrics.get('elapsed', 0),
            concurrent.get('currentVU'),
            concurrent.get('activeConnections'),
            concurrent.get('maxVU'),
            response.get('p50'),
            response.get('p90'),
            response.get('p95'),
            response.get('p99'),
            response.get('avg'),
            response.get('min'),
            response.get('max'),
            tps.get('current'),
            tps.get('avg'),
            tps.get('peak')
        ))
        conn.commit()
        conn.close()

    def get_realtime_metrics(self, test_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """获取实时指标历史数据"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM realtime_metrics
            WHERE test_id = ?
            ORDER BY metric_time DESC
            LIMIT ?
        """, (test_id, limit))
        metrics = []
        for row in cursor.fetchall():
            metrics.append(dict(row))
        conn.close()
        return metrics

    def save_request_detail(self, test_id: str, request_data: Dict[str, Any]) -> None:
        """保存单个请求的详细信息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO request_details (
                test_id, request_time, vu_id, request_url, method,
                status_code, response_time, error_message, request_size, response_size
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            request_data.get('request_time', datetime.now().isoformat()),
            request_data.get('vu_id'),
            request_data.get('request_url'),
            request_data.get('method', 'GET'),
            request_data.get('status_code'),
            request_data.get('response_time'),
            request_data.get('error_message'),
            request_data.get('request_size'),
            request_data.get('response_size')
        ))
        conn.commit()
        conn.close()

    def save_request_details_batch(self, test_id: str, requests_data: List[Dict[str, Any]]) -> None:
        """批量保存请求详细信息（提高性能）"""
        if not requests_data:
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT INTO request_details (
                test_id, request_time, vu_id, request_url, method,
                status_code, response_time, error_message, request_size, response_size
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                test_id,
                req.get('request_time', datetime.now().isoformat()),
                req.get('vu_id'),
                req.get('request_url'),
                req.get('method', 'GET'),
                req.get('status_code'),
                req.get('response_time'),
                req.get('error_message'),
                req.get('request_size'),
                req.get('response_size')
            )
            for req in requests_data
        ])
        conn.commit()
        conn.close()

    def get_request_details(self, test_id: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """获取测试的详细请求记录"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM request_details
            WHERE test_id = ?
            ORDER BY request_time DESC
            LIMIT ?
        """, (test_id, limit))
        requests = []
        for row in cursor.fetchall():
            requests.append(dict(row))
        conn.close()
        return requests

    def get_request_details_count(self, test_id: str) -> int:
        """获取测试的请求总数"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) as count
            FROM request_details
            WHERE test_id = ?
        """, (test_id,))
        row = cursor.fetchone()
        count = row['count'] if row else 0
        conn.close()
        return count
