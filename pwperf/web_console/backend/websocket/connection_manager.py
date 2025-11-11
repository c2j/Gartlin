"""
WebSocket 连接管理器
负责管理所有 WebSocket 连接和消息推送
"""

from fastapi import WebSocket
from typing import Dict, List
import json


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        # test_id -> List[WebSocket]
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, test_id: str):
        """接受 WebSocket 连接"""
        await websocket.accept()
        if test_id not in self.active_connections:
            self.active_connections[test_id] = []
        self.active_connections[test_id].append(websocket)

    def disconnect(self, websocket: WebSocket, test_id: str):
        """断开 WebSocket 连接"""
        if test_id in self.active_connections:
            if websocket in self.active_connections[test_id]:
                self.active_connections[test_id].remove(websocket)

            # 如果没有连接了，删除整个列表
            if not self.active_connections[test_id]:
                self.active_connections.pop(test_id)

    async def send_to_test(self, test_id: str, message: dict):
        """向指定测试的所有连接发送消息"""
        if test_id not in self.active_connections:
            return

        disconnected = []
        for connection in self.active_connections[test_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error sending message: {e}")
                disconnected.append(connection)

        # 清理断开的连接
        for conn in disconnected:
            self.disconnect(conn, test_id)

    async def broadcast(self, message: dict):
        """向所有连接广播消息"""
        all_connections = []
        for connections in self.active_connections.values():
            all_connections.extend(connections)

        disconnected = []
        for connection in all_connections:
            try:
                await connection.send_json(message)
            except:
                disconnected.append(connection)

        # 清理断开的连接
        for conn in disconnected:
            for test_id, connections in self.active_connections.items():
                if conn in connections:
                    self.disconnect(conn, test_id)

    def get_connection_count(self, test_id: str = None) -> int:
        """获取连接数"""
        if test_id:
            return len(self.active_connections.get(test_id, []))
        return sum(len(connections) for connections in self.active_connections.values())
