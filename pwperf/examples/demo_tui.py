"""TUI 功能演示脚本"""
import time
import random
import queue
from pwperf.tui.models import RequestResult, ErrorResult, ErrorType
from pwperf.tui.renderer import TUIRenderer


def simulate_load_test():
    """模拟负载测试"""
    # 创建结果队列（线程安全的 queue.Queue）
    result_queue = queue.Queue()

    # 创建并启动 TUI 渲染器
    renderer = TUIRenderer(
        result_queue=result_queue,
        url="https://example.com",
        vusers=3,
        total_requests=None,
        duration=30,  # 30 秒测试
        fps=16,
        disable_color=False
    )
    renderer.start()

    try:
        # 模拟 30 秒的负载测试
        start_time = time.time()
        request_id = 0

        while time.time() - start_time < 30:
            # 模拟 3 个并发工作者
            for worker_id in range(3):
                request_id += 1

                # 90% 成功率
                if random.random() < 0.9:
                    # 成功的请求
                    result = RequestResult(
                        timestamp=int(time.time() * 1000),
                        worker_id=worker_id,
                        success=True,
                        status_code=random.choice([200, 200, 200, 200, 304]),
                        response_time=random.uniform(50, 500),  # 50-500ms
                        fcp=random.uniform(100, 300),  # 100-300ms
                        lcp=random.uniform(200, 600),  # 200-600ms
                        tti=random.uniform(300, 1000),  # 300-1000ms
                        dom_content_loaded=random.uniform(150, 400),  # 150-400ms
                        load=random.uniform(200, 500),  # 200-500ms
                        data_bytes=random.randint(10000, 500000)
                    )
                    result_queue.put_nowait(result)
                else:
                    # 失败的请求
                    error = ErrorResult(
                        timestamp=int(time.time() * 1000),
                        worker_id=worker_id,
                        error_type=random.choice([
                            ErrorType.TIMEOUT,
                            ErrorType.CONNECTION,
                            ErrorType.NAVIGATION
                        ]),
                        error_message="Simulated error",
                        response_time=random.uniform(1000, 5000)  # 1-5秒（毫秒）
                    )
                    result_queue.put_nowait(error)

            # 模拟请求间隔
            time.sleep(random.uniform(0.1, 0.5))

        # 等待一小段时间让 TUI 处理完剩余的结果
        time.sleep(1.0)

    finally:
        # 停止 TUI
        renderer.stop()

        print("\n\n" + "=" * 60)
        print("演示完成！")
        print("=" * 60)


if __name__ == '__main__':
    print("=" * 60)
    print("Pwperf TUI 功能演示")
    print("=" * 60)
    print("模拟 30 秒的负载测试，3 个并发工作者")
    print("按 Ctrl+C 可以提前退出")
    print("=" * 60)
    print()

    try:
        simulate_load_test()
    except KeyboardInterrupt:
        print("\n\n演示被用户中断")

