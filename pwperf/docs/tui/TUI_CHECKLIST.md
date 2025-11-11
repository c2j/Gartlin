# Pwperf TUI 实施检查清单

## Phase 1: 基础架构搭建（预计 1-2 天）

### 1.1 项目结构
- [ ] 创建 `pwperf/tui/` 目录
- [ ] 创建 `pwperf/tui/__init__.py`
- [ ] 创建 `pwperf/tui/models.py`
- [ ] 创建 `pwperf/tui/aggregator.py`
- [ ] 创建 `pwperf/tui/renderer.py`
- [ ] 创建 `pwperf/tui/utils.py`

### 1.2 依赖管理
- [ ] 在 `requirements.txt` 添加 `rich>=13.0.0,<14.0.0`
- [ ] 在 `pyproject.toml` 添加 `rich>=13.0.0`
- [ ] （可选）添加 `psutil>=5.9.0` 用于文件描述符监控
- [ ] 运行 `pip install -r requirements.txt` 测试依赖安装

### 1.3 数据模型实现
- [ ] 实现 `ErrorType` 枚举
- [ ] 实现 `RequestResult` 数据类
- [ ] 实现 `ErrorResult` 数据类
- [ ] 实现 `WindowStats` 数据类
- [ ] 编写单元测试 `tests/test_tui_models.py`

### 1.4 数据聚合器实现
- [ ] 实现 `TimeScale` 枚举
- [ ] 实现 `TUIAggregator` 类
  - [ ] `__init__` 方法
  - [ ] `add_result` 方法
  - [ ] `get_window_stats` 方法
  - [ ] `get_status_distribution` 方法
  - [ ] `get_error_distribution` 方法
  - [ ] `get_timeseries_data` 方法
  - [ ] `get_histogram_data` 方法
  - [ ] `zoom_in` / `zoom_out` 方法
  - [ ] `toggle_auto_timescale` 方法
  - [ ] `update_auto_timescale` 方法
  - [ ] `_update_timeseries` 私有方法
  - [ ] `_update_histogram` 私有方法
- [ ] 编写单元测试 `tests/test_tui_aggregator.py`

---

## Phase 2: TUI 渲染器实现（预计 2-3 天）

### 2.1 渲染器基础框架
- [ ] 实现 `TUIRenderer` 类
  - [ ] `__init__` 方法
  - [ ] `run` 方法（主循环）
  - [ ] `_consume_results` 方法
  - [ ] `_handle_input` 方法（键盘处理）
  - [ ] `_build_layout` 方法
  - [ ] `_print_summary` 方法（最终摘要）

### 2.2 顶部进度条
- [ ] 实现 `_build_header` 方法
  - [ ] 显示 URL
  - [ ] 显示进度条（固定次数模式）
  - [ ] 显示进度条（持续时长模式）
  - [ ] 进度百分比
  - [ ] 颜色编码（绿/黄/红）
- [ ] 测试不同进度阶段的显示效果

### 2.3 统计面板
- [ ] 实现 `_build_stats_panel` 方法
  - [ ] 显示请求数
  - [ ] 显示最快/最慢/平均响应时间
  - [ ] 显示中位数、P90、P95
  - [ ] 显示数据总量
  - [ ] 显示成功率
  - [ ] 显示 RPS
  - [ ] （可选）显示打开文件数
- [ ] 格式化数字（千位分隔符）
- [ ] 格式化时间单位（ms/s）
- [ ] 格式化数据大小（KB/MB/GB）

### 2.4 状态码与错误分布面板
- [ ] 实现 `_build_status_panel` 方法
  - [ ] 显示状态码分布（降序）
  - [ ] 显示百分比
  - [ ] 状态码颜色编码（2xx 绿、3xx 蓝、4xx 黄、5xx 红）
  - [ ] 显示错误分布（降序）
  - [ ] 错误类型颜色编码
- [ ] 限制显示条目数（最多 10 条）

### 2.5 底部控制栏
- [ ] 实现 `_build_footer` 方法
  - [ ] 显示快捷键说明
  - [ ] 显示当前模式（Auto/Manual）
  - [ ] 显示当前时间尺度
  - [ ] 显示已用时间/剩余时间

---

## Phase 3: 可视化图表实现（预计 1-2 天）

### 3.1 时间序列条形图
- [ ] 实现 `_build_timeseries_panel` 方法
  - [ ] 使用 Unicode 块字符绘制（`▁▂▃▄▅▆▇█`）
  - [ ] 32 个时间桶
  - [ ] 自动缩放 Y 轴
  - [ ] 显示时间轴标签
- [ ] 测试不同数据分布的显示效果

### 3.2 响应时间直方图
- [ ] 实现 `_build_histogram_panel` 方法
  - [ ] 水平条形图
  - [ ] 显示数量和百分比
  - [ ] 颜色编码（快→慢：绿→黄→红）
  - [ ] 自动缩放条形长度
- [ ] 测试不同响应时间分布

### 3.3 图表工具函数
- [ ] 实现 `_format_bar_chart` 工具函数
- [ ] 实现 `_normalize_values` 工具函数
- [ ] 实现 `_unicode_sparkline` 工具函数

---

## Phase 4: 交互功能实现（预计 1 天）

### 4.1 键盘输入处理
- [ ] 实现非阻塞键盘读取（Unix）
- [ ] 实现 `+` 键：放大时间尺度
- [ ] 实现 `-` 键：缩小时间尺度
- [ ] 实现 `a` 键：切换自动/手动模式
- [ ] 实现 `q` 键：退出测试
- [ ] 实现 `Ctrl-C` 处理：优雅退出
- [ ] （可选）Windows 键盘输入支持

### 4.2 自动时间尺度
- [ ] 实现自动时间尺度算法
- [ ] 测试不同测试时长的自动选择
- [ ] 测试手动切换后禁用自动模式

---

## Phase 5: 集成到现有代码（预计 1-2 天）

### 5.1 修改 CLI
- [ ] 在 `cli.py` 添加 `--no-tui` 参数
- [ ] 在 `cli.py` 添加 `--fps` 参数
- [ ] 在 `cli.py` 添加 `--disable-color` 参数
- [ ] 实现 TTY 检测逻辑
- [ ] 实现 CI 环境检测
- [ ] 实现 `--debug` 自动禁用 TUI

### 5.2 修改 Runner
- [ ] 在 `PerformanceRunner` 添加 `enable_tui` 参数
- [ ] 创建 `result_queue` (asyncio.Queue)
- [ ] 实现 `_run_with_tui` 方法
- [ ] 实现 `_run_without_tui` 方法（保持原有逻辑）
- [ ] 启动 TUI 渲染线程
- [ ] 等待 TUI 线程完成

### 5.3 修改 VUWorker
- [ ] 在 `VUWorker` 添加 `result_queue` 参数
- [ ] 在采样循环中发送 `RequestResult` 到队列
- [ ] 处理成功请求
- [ ] 处理失败请求
- [ ] 处理错误请求
- [ ] 提取 HTTP 状态码（从 Playwright Response）
- [ ] 计算数据大小（从 Response headers）

### 5.4 数据转换
- [ ] 实现 `_convert_sample_to_request_result` 方法
- [ ] 从现有 `metrics` 字典提取数据
- [ ] 映射错误类型到 `ErrorType` 枚举
- [ ] 处理缺失字段

---

## Phase 6: 测试与调优（预计 1-2 天）

### 6.1 单元测试
- [ ] `tests/test_tui_models.py`
  - [ ] 测试 `RequestResult` 创建
  - [ ] 测试 `ErrorResult` 创建
  - [ ] 测试 `WindowStats` 计算
- [ ] `tests/test_tui_aggregator.py`
  - [ ] 测试 `add_result` 方法
  - [ ] 测试 `get_window_stats` 方法
  - [ ] 测试时间窗口过滤
  - [ ] 测试状态码分布
  - [ ] 测试错误分布
  - [ ] 测试时间序列桶更新
  - [ ] 测试直方图桶更新
  - [ ] 测试时间尺度缩放
- [ ] `tests/test_tui_renderer.py`
  - [ ] 测试布局构建
  - [ ] 测试进度条渲染
  - [ ] 测试统计面板渲染
  - [ ] 测试图表渲染

### 6.2 集成测试
- [ ] `tests/test_tui_integration.py`
  - [ ] 测试 TUI 与 Runner 集成
  - [ ] 测试队列通信
  - [ ] 测试线程同步
  - [ ] 测试优雅退出

### 6.3 手动测试
- [ ] 测试启用 TUI 模式
  ```bash
  pwperf run -u 10 -d 60 --url https://example.com
  ```
- [ ] 测试禁用 TUI 模式
  ```bash
  pwperf run -u 10 -d 60 --url https://example.com --no-tui
  ```
- [ ] 测试调试模式（自动禁用 TUI）
  ```bash
  pwperf run -u 10 -d 60 --url https://example.com --debug
  ```
- [ ] 测试管道输出（自动禁用 TUI）
  ```bash
  pwperf run -u 10 -d 60 --url https://example.com | tee output.log
  ```
- [ ] 测试键盘交互
  - [ ] 按 `+` 放大时间尺度
  - [ ] 按 `-` 缩小时间尺度
  - [ ] 按 `a` 切换自动/手动
  - [ ] 按 `q` 退出
  - [ ] 按 `Ctrl-C` 退出
- [ ] 测试不同终端尺寸
  - [ ] 80x24（最小）
  - [ ] 120x40（推荐）
  - [ ] 更大尺寸
- [ ] 测试不同测试时长
  - [ ] 短时间（10s）
  - [ ] 中等时间（60s）
  - [ ] 长时间（300s）
- [ ] 测试不同并发数
  - [ ] 1 VU
  - [ ] 10 VU
  - [ ] 50 VU
- [ ] 测试高错误率场景
- [ ] 测试无响应场景

### 6.4 性能调优
- [ ] 测试 TUI 对测试性能的影响
- [ ] 优化队列消费频率
- [ ] 优化渲染帧率
- [ ] 优化内存使用（限制 deque 大小）
- [ ] 测试长时间运行的内存泄漏

---

## Phase 7: 文档与发布（预计 1 天）

### 7.1 文档更新
- [ ] 更新 `README.md`
  - [ ] 添加 TUI 功能说明
  - [ ] 添加 TUI 截图
  - [ ] 添加 TUI 参数说明
- [ ] 更新 `QUICKSTART.md`
  - [ ] 添加 TUI 使用示例
- [ ] 更新 `PROJECT_OVERVIEW.md`
  - [ ] 添加 TUI 模块说明
- [ ] 创建 `TUI_USER_GUIDE.md`
  - [ ] 快捷键说明
  - [ ] 界面元素说明
  - [ ] 常见问题

### 7.2 示例与演示
- [ ] 录制 TUI 演示 GIF
- [ ] 创建示例脚本 `examples/tui_demo.sh`
- [ ] 创建对比示例（TUI vs 文本模式）

### 7.3 发布准备
- [ ] 更新版本号（0.1.0 → 0.2.0）
- [ ] 更新 CHANGELOG.md
- [ ] 运行完整测试套件
- [ ] 代码审查
- [ ] 合并到主分支

---

## 可选增强功能（Phase 8+）

### 8.1 高级可视化
- [ ] 实时折线图（使用 plotext）
- [ ] 热力图（响应时间分布）
- [ ] 多指标对比图

### 8.2 高级交互
- [ ] 鼠标支持（点击切换面板）
- [ ] 滚动查看历史数据
- [ ] 暂停/恢复测试
- [ ] 动态调整并发数

### 8.3 高级功能
- [ ] 导出 TUI 截图
- [ ] 录制 TUI 会话
- [ ] 实时告警（错误率、响应时间）
- [ ] 多测试对比视图

### 8.4 跨平台支持
- [ ] Windows 键盘输入支持
- [ ] Windows 文件描述符监控
- [ ] 测试 macOS 兼容性
- [ ] 测试 Linux 兼容性

---

## 风险与缓解

### 风险 1：Rich 库学习曲线
- **缓解**：先实现简单布局，逐步增加复杂度
- **参考**：Rich 官方文档和示例

### 风险 2：线程同步问题
- **缓解**：使用 `queue.Queue` 线程安全队列
- **测试**：压力测试高并发场景

### 风险 3：性能影响
- **缓解**：限制队列大小、优化渲染频率
- **测试**：对比启用/禁用 TUI 的性能差异

### 风险 4：终端兼容性
- **缓解**：自动检测 TTY，提供降级方案
- **测试**：多种终端环境测试

---

## 成功标准

- [ ] TUI 在 TTY 环境下自动启用
- [ ] TUI 在非 TTY 环境下自动禁用
- [ ] 所有单元测试通过
- [ ] 所有集成测试通过
- [ ] 手动测试覆盖所有场景
- [ ] TUI 对测试性能影响 < 5%
- [ ] 文档完整且准确
- [ ] 代码审查通过

---

## 时间估算

| Phase | 任务 | 预计时间 |
|-------|------|---------|
| 1 | 基础架构 | 1-2 天 |
| 2 | TUI 渲染器 | 2-3 天 |
| 3 | 可视化图表 | 1-2 天 |
| 4 | 交互功能 | 1 天 |
| 5 | 集成 | 1-2 天 |
| 6 | 测试调优 | 1-2 天 |
| 7 | 文档发布 | 1 天 |
| **总计** | | **8-13 天** |

---

## 下一步行动

1. **立即开始**：创建 `pwperf/tui/` 目录结构
2. **第一个 PR**：实现数据模型和聚合器
3. **第二个 PR**：实现 TUI 渲染器基础框架
4. **第三个 PR**：实现可视化图表
5. **第四个 PR**：集成到现有代码
6. **第五个 PR**：测试、文档、发布

