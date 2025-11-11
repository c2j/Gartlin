# Pwperf TUI 技术决策文档

## 1. TUI 库选择：Rich vs Textual vs Curses

### 决策：选择 Rich

#### 对比分析

| 特性 | Rich | Textual | Curses |
|------|------|---------|--------|
| 学习曲线 | 低 | 中 | 高 |
| 现代化 | ✓ | ✓ | ✗ |
| 布局系统 | ✓ | ✓ | 手动 |
| 实时刷新 | ✓ (Live) | ✓ | 手动 |
| 颜色支持 | ✓ | ✓ | 有限 |
| 跨平台 | ✓ | ✓ | 有限 |
| 依赖大小 | 小 | 中 | 标准库 |
| 社区活跃度 | 高 | 中 | 低 |
| 文档质量 | 优秀 | 良好 | 一般 |

#### 选择理由

1. **Rich 优势**：
   - 学习曲线低，API 简洁直观
   - 内置 `Live` 组件，完美支持实时刷新
   - 强大的布局系统（`Layout`）
   - 丰富的组件（`Panel`, `Table`, `Progress`）
   - 优秀的文档和示例
   - 活跃的社区支持

2. **Textual 劣势**：
   - 基于 Rich，但更复杂（类似 React）
   - 对于简单 TUI 过于重量级
   - 学习曲线较陡

3. **Curses 劣势**：
   - API 过时，难以使用
   - 需要手动管理布局和刷新
   - 跨平台支持差（Windows 需要额外库）

#### 参考案例

- **使用 Rich 的项目**：
  - [httpie](https://github.com/httpie/httpie)
  - [poetry](https://github.com/python-poetry/poetry)
  - [pip](https://github.com/pypa/pip)（进度条）

---

## 2. 数据通信：Queue vs Channel vs Shared Memory

### 决策：使用 asyncio.Queue

#### 对比分析

| 方案 | 优点 | 缺点 |
|------|------|------|
| `asyncio.Queue` | 线程安全、简单、标准库 | 需要在异步上下文中使用 |
| `queue.Queue` | 线程安全、简单、标准库 | 同步阻塞 |
| `multiprocessing.Queue` | 进程安全 | 过于重量级、序列化开销 |
| Shared Memory | 性能最高 | 复杂、易出错 |

#### 选择理由

1. **asyncio.Queue**：
   - VUWorker 已经是异步的（使用 Playwright async API）
   - 天然支持异步生产者-消费者模式
   - 无需额外依赖
   - 性能足够（每秒数千条消息）

2. **实现方式**：
   ```python
   # 在 Runner 中创建
   result_queue = asyncio.Queue(maxsize=10000)
   
   # VUWorker 发送
   await result_queue.put(RequestResult(...))
   
   # TUI 消费（在独立线程中使用 asyncio.run）
   while not queue.empty():
       result = await queue.get()
   ```

---

## 3. 线程模型：单线程 vs 多线程

### 决策：TUI 在独立线程运行

#### 对比分析

| 方案 | 优点 | 缺点 |
|------|------|------|
| 单线程（异步） | 简单、无锁 | TUI 渲染可能阻塞测试 |
| TUI 独立线程 | 测试和 TUI 解耦 | 需要线程同步 |
| TUI 独立进程 | 完全隔离 | 通信复杂、资源开销大 |

#### 选择理由

1. **TUI 独立线程**：
   - 测试执行不受 TUI 渲染影响
   - 使用 `queue.Queue` 线程安全通信
   - 可以优雅退出（设置 `running = False`）
   - 资源开销小

2. **实现方式**：
   ```python
   # 启动 TUI 线程
   tui_thread = threading.Thread(target=tui.run, daemon=False)
   tui_thread.start()
   
   # 运行测试
   results = await run_test()
   
   # 等待 TUI 完成
   tui.running = False
   tui_thread.join(timeout=5)
   ```

---

## 4. 时间窗口统计：滑动窗口 vs 固定桶

### 决策：滑动窗口 + 固定桶混合

#### 对比分析

| 方案 | 优点 | 缺点 |
|------|------|------|
| 滑动窗口 | 精确、实时 | 计算开销大 |
| 固定桶 | 高效、内存友好 | 精度有限 |
| 混合方案 | 平衡精度和性能 | 实现复杂 |

#### 选择理由

1. **混合方案**：
   - **统计数据**：使用滑动窗口（过滤最近 N 秒的数据）
   - **时间序列**：使用 32 个固定桶
   - **直方图**：使用固定桶

2. **实现细节**：
   ```python
   # 滑动窗口（统计）
   window_start = now - timescale.seconds
   window_results = [r for r in all_results if r.timestamp >= window_start]
   
   # 固定桶（时间序列）
   bucket_duration = timescale.seconds / 32
   bucket_idx = int((timestamp - window_start) / bucket_duration)
   timeseries_buckets[bucket_idx] += 1
   ```

3. **内存优化**：
   - 使用 `deque(maxlen=100000)` 限制历史数据
   - 定期清理过期数据

---

## 5. 响应时间直方图：固定桶 vs 动态桶

### 决策：固定桶

#### 对比分析

| 方案 | 优点 | 缺点 |
|------|------|------|
| 固定桶 | 简单、可预测 | 可能不适合所有场景 |
| 动态桶 | 自适应 | 复杂、难以比较 |
| 对数桶 | 覆盖范围广 | 不直观 |

#### 选择理由

1. **固定桶**：
   - 符合用户直觉（0-50ms、50-100ms...）
   - 易于实现和维护
   - 适合大多数 Web 性能测试场景

2. **桶定义**：
   ```python
   HISTOGRAM_BUCKETS = [
       (0, 50),      # 优秀
       (50, 100),    # 良好
       (100, 200),   # 一般
       (200, 500),   # 较慢
       (500, 1000),  # 慢
       (1000, inf)   # 非常慢
   ]
   ```

---

## 6. 键盘输入：阻塞 vs 非阻塞

### 决策：非阻塞输入（Unix）

#### 对比分析

| 方案 | 优点 | 缺点 |
|------|------|------|
| 阻塞输入 | 简单 | 阻塞渲染循环 |
| 非阻塞输入 | 不影响渲染 | 平台相关 |
| 事件驱动 | 最优 | 复杂 |

#### 选择理由

1. **非阻塞输入**：
   - 使用 `select.select` 检查输入可用性
   - 不阻塞渲染循环
   - 仅在 Unix 系统支持（Windows 降级）

2. **实现方式**：
   ```python
   import select
   import sys
   
   def _handle_input(self):
       if sys.platform == 'win32':
           return  # Windows 不支持
       
       if select.select([sys.stdin], [], [], 0)[0]:
           key = sys.stdin.read(1)
           if key == '+':
               self.aggregator.zoom_in()
   ```

---

## 7. 自动时间尺度：固定规则 vs 自适应

### 决策：固定规则

#### 对比分析

| 方案 | 优点 | 缺点 |
|------|------|------|
| 固定规则 | 简单、可预测 | 可能不够智能 |
| 自适应 | 智能 | 复杂、难以调试 |

#### 选择理由

1. **固定规则**：
   - 基于测试总时长选择时间尺度
   - 简单易懂
   - 用户可以手动覆盖

2. **规则定义**：
   ```python
   if duration <= 10:
       timescale = "100ms"
   elif duration <= 60:
       timescale = "1s"
   elif duration <= 300:
       timescale = "5s"
   else:
       timescale = "10s"
   ```

---

## 8. TTY 检测：自动 vs 手动

### 决策：自动检测 + 手动覆盖

#### 检测逻辑

```python
def should_enable_tui(args) -> bool:
    # 手动禁用
    if args.no_tui:
        return False
    
    # 调试模式禁用
    if args.debug:
        return False
    
    # 非 TTY 禁用
    if not sys.stdout.isatty():
        return False
    
    # CI 环境禁用
    if os.getenv('CI') == 'true':
        return False
    
    return True
```

#### 选择理由

1. **自动检测**：
   - 管道输出自动禁用（`| tee`）
   - CI 环境自动禁用
   - 调试模式自动禁用

2. **手动覆盖**：
   - `--no-tui` 强制禁用
   - 用户有完全控制权

---

## 9. 性能优化策略

### 9.1 队列消费优化

```python
def _consume_results(self):
    consumed = 0
    while not self.queue.empty() and consumed < 1000:
        result = self.queue.get_nowait()
        self.aggregator.add_result(result)
        consumed += 1
```

**理由**：
- 限制单次消费数量，避免阻塞渲染
- 使用 `get_nowait()` 避免阻塞

### 9.2 渲染频率优化

```python
refresh_per_second=16  # 16 FPS
```

**理由**：
- 16 FPS 足够流畅（人眼感知阈值 ~12 FPS）
- 降低 CPU 使用率
- 用户可通过 `--fps` 调整

### 9.3 内存优化

```python
self.all_results = deque(maxlen=100000)
```

**理由**：
- 限制历史数据大小
- 避免长时间运行的内存泄漏
- 100,000 条记录足够统计分析

---

## 10. 错误处理策略

### 10.1 TUI 渲染错误

```python
try:
    with Live(...) as live:
        # 渲染循环
except Exception as e:
    # 降级到文本模式
    print(f"TUI error: {e}")
    self._print_text_summary()
```

### 10.2 队列通信错误

```python
try:
    result = self.queue.get_nowait()
except queue.Empty:
    pass  # 正常情况
except Exception as e:
    logger.error(f"Queue error: {e}")
```

### 10.3 键盘输入错误

```python
try:
    key = sys.stdin.read(1)
except Exception as e:
    # 忽略输入错误
    pass
```

---

## 11. 测试策略

### 11.1 单元测试

- 测试数据聚合逻辑
- 测试时间窗口计算
- 测试直方图分桶
- 测试时间尺度缩放

### 11.2 集成测试

- 测试 TUI 与 Runner 集成
- 测试队列通信
- 测试线程同步

### 11.3 性能测试

- 测试 TUI 对测试性能的影响
- 测试内存使用
- 测试长时间运行稳定性

---

## 12. 未来扩展考虑

### 12.1 可能的增强

1. **高级可视化**：
   - 使用 `plotext` 绘制折线图
   - 热力图显示响应时间分布

2. **高级交互**：
   - 鼠标支持（点击切换面板）
   - 滚动查看历史数据

3. **多测试对比**：
   - 并排显示多个测试结果
   - 实时对比性能差异

### 12.2 架构预留

- 模块化设计，易于扩展新面板
- 数据聚合器与渲染器解耦
- 支持自定义布局

---

## 13. 参考资料

1. **Rich 官方文档**：https://rich.readthedocs.io/
2. **k6 TUI 设计**：https://k6.io/docs/
3. **wrk2 输出格式**：https://github.com/giltene/wrk2
4. **Textual 文档**：https://textual.textualize.io/
5. **Python asyncio 文档**：https://docs.python.org/3/library/asyncio.html

---

## 14. 决策总结

| 决策点 | 选择 | 理由 |
|--------|------|------|
| TUI 库 | Rich | 简单、现代、文档好 |
| 数据通信 | asyncio.Queue | 异步、线程安全 |
| 线程模型 | TUI 独立线程 | 解耦、不阻塞测试 |
| 时间窗口 | 滑动窗口 + 固定桶 | 平衡精度和性能 |
| 直方图 | 固定桶 | 简单、直观 |
| 键盘输入 | 非阻塞（Unix） | 不影响渲染 |
| 时间尺度 | 固定规则 | 简单、可预测 |
| TTY 检测 | 自动 + 手动 | 智能、可控 |

---

## 15. 风险缓解

| 风险 | 缓解措施 |
|------|---------|
| Rich 学习曲线 | 参考官方示例、逐步实现 |
| 线程同步问题 | 使用线程安全队列、充分测试 |
| 性能影响 | 限制队列大小、优化渲染频率 |
| 终端兼容性 | 自动检测 TTY、提供降级方案 |
| Windows 支持 | 禁用键盘输入、保留核心功能 |

