"""
Pwperf Web Console 后端服务
FastAPI 应用入口
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import asyncio
from typing import Dict, List

from websocket.connection_manager import ConnectionManager
from database.db_manager import TestDatabase
from models.schemas import TestConfig, TestStatus
from utils.metrics_calculator import RealtimeMetricsCalculator
from utils.test_engine import TestEngineSimulator
from utils.real_test_engine import RealTestEngine

# 创建 FastAPI 应用
app = FastAPI(
    title="Pwperf Web Console",
    description="Pwperf 实时性能测试控制台",
    version="0.1.0"
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
connection_manager = ConnectionManager()
test_db = TestDatabase()
active_calculators: Dict[str, RealtimeMetricsCalculator] = {}
active_test_engines: Dict[str, TestEngineSimulator] = {}

@app.get("/")
async def root():
    """根路径 - 健康检查"""
    return {
        "status": "running",
        "service": "pwperf-web-console",
        "version": "0.1.0"
    }

@app.get("/api/tests/history")
async def get_test_history(limit: int = 50):
    """获取测试历史记录"""
    try:
        tests = test_db.get_test_history(limit=limit)
        return {"success": True, "data": tests}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/tests/{test_id}/details")
async def get_test_details(test_id: str, limit: int = 1000):
    """获取测试的详细请求记录"""
    try:
        details = test_db.get_request_details(test_id, limit=limit)
        count = test_db.get_request_details_count(test_id)
        return {
            "success": True,
            "data": details,
            "total": count,
            "returned": len(details)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/tests/{test_id}/download")
async def download_test_details(test_id: str, format: str = "csv"):
    """下载测试详细数据（CSV或JSON格式）"""
    try:
        from fastapi.responses import StreamingResponse
        import io
        import csv

        details = test_db.get_request_details(test_id, limit=100000)

        if format.lower() == "json":
            # 返回JSON格式
            output = io.StringIO()
            import json
            json.dump(details, output, indent=2, default=str)
            output.seek(0)

            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="application/json",
                headers={
                    "Content-Disposition": f"attachment; filename={test_id}-details.json"
                }
            )

        else:
            # 返回CSV格式
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=[
                'id', 'request_time', 'vu_id', 'request_url', 'method',
                'status_code', 'response_time', 'error_message',
                'request_size', 'response_size'
            ])
            writer.writeheader()
            for detail in details:
                # 转换datetime为字符串
                row = {k: str(v) if v is not None else '' for k, v in detail.items()}
                writer.writerow(row)
            output.seek(0)

            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="text/csv",
                headers={
                    "Content-Disposition": f"attachment; filename={test_id}-details.csv"
                }
            )
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/tests/{test_id}/start")
async def start_test(test_id: str, config: TestConfig):
    """启动测试"""
    try:
        # 创建测试记录
        test_db.create_test(test_id, config.dict())

        # 创建指标计算器
        calculator = RealtimeMetricsCalculator(window_size=200)
        active_calculators[test_id] = calculator

        # 通知前端测试启动
        await connection_manager.send_to_test(test_id, {
            "type": "test_started",
            "data": {
                "testId": test_id,
                "status": "running",
                "config": config.dict()
            }
        })

        return {"success": True, "message": "测试已启动"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/tests/{test_id}/stop")
async def stop_test(test_id: str):
    """停止测试"""
    try:
        # 更新测试状态
        test_db.update_test_status(test_id, "stopped")

        # 清理资源
        active_calculators.pop(test_id, None)

        # 通知前端测试停止
        await connection_manager.send_to_test(test_id, {
            "type": "test_stopped",
            "data": {
                "testId": test_id,
                "status": "stopped"
            }
        })

        return {"success": True, "message": "测试已停止"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.websocket("/ws/{test_id}")
async def websocket_endpoint(websocket: WebSocket, test_id: str):
    """WebSocket 端点 - 实时数据推送"""
    print(f"[WS] New connection for test_id: {test_id}")
    await connection_manager.connect(websocket, test_id)
    try:
        while True:
            # 接收客户端消息
            print(f"[WS] Waiting for message from {test_id}...")
            data = await websocket.receive_text()
            print(f"[WS] Received raw data: {data}")
            message = json.loads(data)
            print(f"[WS] Parsed message: {message}")

            message_type = message.get("type")

            if message_type == "start_test":
                # 处理测试启动
                config_data = message.get("data")
                print(f"[TEST] 收到启动测试请求: {config_data}")

                # 检查测试是否已经在运行
                if test_id in active_test_engines:
                    print(f"[TEST] 测试已在运行，忽略重复请求: {test_id}")
                else:
                    config = TestConfig(**config_data)

                    # 创建并启动测试引擎（优先使用真实测试引擎）
                    try:
                        engine = RealTestEngine(test_id, config_data)
                        print(f"[TEST] 使用真实测试引擎: {test_id}")
                    except Exception as e:
                        print(f"[TEST] 无法创建真实测试引擎: {e}，使用模拟引擎")
                        engine = TestEngineSimulator(test_id, config_data)

                    active_test_engines[test_id] = engine

                    # 创建指标计算器
                    calculator = RealtimeMetricsCalculator(window_size=200)
                    active_calculators[test_id] = calculator

                    try:
                        # 创建数据库记录（如果失败则跳过，不影响测试）
                        test_db.create_test(test_id, config_data)
                    except Exception as e:
                        print(f"[TEST] 数据库创建记录失败（不影响测试）: {e}")

                    # 通知前端测试启动
                    await connection_manager.send_to_test(test_id, {
                        "type": "test_started",
                        "data": {
                            "testId": test_id,
                            "status": "running",
                            "config": config_data
                        }
                    })

                    print(f"[TEST] 测试引擎已启动: {test_id}")

                    # 在后台启动测试引擎
                    asyncio.create_task(engine.start())

            elif message_type == "stop_test":
                print(f"[WS] 收到停止测试请求")
                # 处理测试停止
                engine = active_test_engines.get(test_id)
                if engine:
                    engine.stop()

                # 更新测试状态
                test_db.update_test_status(test_id, "stopped")

                # 清理资源
                active_test_engines.pop(test_id, None)
                active_calculators.pop(test_id, None)

                await connection_manager.send_to_test(test_id, {
                    "type": "test_stopped",
                    "data": {
                        "testId": test_id,
                        "status": "stopped"
                    }
                })

            elif message_type == "ping":
                # 心跳检测
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": int(asyncio.get_event_loop().time())
                })

    except WebSocketDisconnect:
        connection_manager.disconnect(websocket, test_id)
    except Exception as e:
        await connection_manager.send_to_test(test_id, {
            "type": "error",
            "data": {"message": str(e)}
        })

# 实时数据推送任务
async def broadcast_metrics():
    """定期广播实时指标数据"""
    while True:
        await asyncio.sleep(2)  # 每 2 秒推送一次

        # 使用 list() 复制字典项，避免迭代时修改字典
        engines_list = list(active_test_engines.items())

        for test_id, engine in engines_list:
            try:
                # 从测试引擎获取当前指标
                metrics = engine.get_current_metrics()

                # 推送给前端
                await connection_manager.send_to_test(test_id, {
                    "type": "test_progress",
                    "data": metrics
                })

                if int(metrics.get('elapsed', 0)) % 10 == 0 and metrics.get('elapsed', 0) > 0:
                    print(f"[METRICS] 推送 {test_id} 指标: elapsed={metrics.get('elapsed'):.1f}s, vusers={metrics.get('current_vusers')}, tps={metrics.get('tps'):.2f}")

                # 检查测试是否完成
                if not engine.is_running:
                    # 测试完成，发送完成事件
                    try:
                        await connection_manager.send_to_test(test_id, {
                            "type": "test_completed",
                            "data": {
                                "testId": test_id,
                                "status": "completed",
                                "final_metrics": metrics
                            }
                        })
                    except Exception as e:
                        print(f"[TEST] 发送完成事件失败: {e}")

                    # 清理资源
                    active_test_engines.pop(test_id, None)
                    active_calculators.pop(test_id, None)

                    try:
                        test_db.update_test_status(test_id, "completed")
                    except Exception as e:
                        print(f"[TEST] 数据库更新状态失败: {e}")

            except Exception as e:
                print(f"Error broadcasting metrics for {test_id}: {e}")

# 启动时启动后台任务
@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    asyncio.create_task(broadcast_metrics())

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
