# pwperf TUI Changelog

## [Unreleased] - 2025-11-12

### ✨ Added

#### 优化 1: Response Time Histogram 坐标轴说明
- **文件**: `pwperf/tui/renderer.py`
- **修改**: 在 Response Time Histogram 标题中添加坐标轴说明 `(X: Time Range, Y: Request Count)`
- **效果**: 用户现在可以清楚地知道直方图的 X 轴和 Y 轴代表什么
- **参考**: pwperf-js TUI 优化

#### 优化 2: Total Requests Statistics 面板
- **文件**: 
  - `pwperf/tui/models.py` - 添加 `TotalStats` 数据类
  - `pwperf/tui/aggregator.py` - 添加 `get_total_stats()` 方法
  - `pwperf/tui/renderer.py` - 添加 `_build_total_stats_panel()` 方法
- **功能**: 显示整个测试期间的总体统计（Min/Max/Avg）
- **指标**: Response Time, Server Response, DOM Content Loaded, Load, FCP, LCP, TTI
- **效果**: 用户现在可以看到整个测试期间的总体统计，而不仅仅是时间窗口统计
- **参考**: pwperf-js TUI 优化

#### 优化 3: 6 面板布局
- **文件**: `pwperf/tui/renderer.py`
- **修改**: 
  - 将 Progress Bar 改为 Header（显示更多测试信息）
  - 将 Stats Panel 改为 Real-time Statistics（更清晰的标题）
  - 移除 Status Panel（状态码/错误分布），简化布局
  - 添加 Total Statistics Panel
  - 添加 Footer（显示键盘快捷键）
- **新布局**:
  ```
  ┌─────────────────────────────────────────────────────────┐
  │ 1. Header (测试信息)                                     │
  ├─────────────────────────────────────────────────────────┤
  │ 2. Real-time Statistics (Last 10s)                      │
  ├──────────────────────┬──────────────────────────────────┤
  │ 3. Response Time     │ 4. Requests/sec Time Series      │
  │    Histogram         │                                  │
  ├──────────────────────┴──────────────────────────────────┤
  │ 5. Total Requests Statistics                            │
  ├─────────────────────────────────────────────────────────┤
  │ 6. Footer (键盘快捷键)                                   │
  └─────────────────────────────────────────────────────────┘
  ```
- **效果**: 布局更清晰、更专业，信息更丰富
- **参考**: pwperf-js TUI 优化

### 🔧 Changed

#### Header 面板
- **修改前**: 只显示进度条
- **修改后**: 显示完整测试信息（进度、成功、错误）
- **新方法**: `_build_header()`

#### Stats 面板
- **修改前**: 标题为 "Stats (past 10s)"
- **修改后**: 标题为 "📈 Real-time Statistics (Last 10s)"
- **效果**: 标题更清晰，更易理解

### ❌ Removed

#### Status Panel
- **移除**: `_build_status_panel()` 方法
- **原因**: 简化布局，状态码和错误分布不是核心指标
- **替代**: 可以在 Summary 报告中查看状态码和错误分布

### 📚 Documentation

#### 新增文档
- `pwperf/docs/tui/TUI_OPTIMIZATION_PLAN.md` - 优化计划和详细设计
- `pwperf/docs/tui/TUI_OPTIMIZATION_SUMMARY.md` - 优化总结和测试指南

#### 测试脚本
- `pwperf/test-tui-optimization.sh` - TUI 优化测试脚本

### 📊 Statistics

#### 代码变更
- **models.py**: +45 行
- **aggregator.py**: +118 行
- **renderer.py**: +109 行, -33 行 (净增 +76 行)
- **总计**: +239 行

#### 实施时间
- **总时间**: ~1 小时
- **优化 1**: 5 分钟
- **优化 2**: 30 分钟
- **优化 3**: 25 分钟

---

## [1.0.0] - 2025-11-10

### ✨ Initial Release

#### TUI 基础功能
- ✅ 5 面板布局（Progress, Stats, Status, Timeseries, Histogram）
- ✅ 时间窗口统计（可调整时间尺度）
- ✅ 状态码和错误分布
- ✅ 时间序列图
- ✅ 响应时间直方图
- ✅ 独立渲染线程
- ✅ 队列式结果消费
- ✅ 自动时间尺度调整

#### 技术栈
- Rich (>=13.0.0) - TUI 框架
- Threading - 独立渲染线程
- queue.Queue - 线程安全的结果队列

---

## 对比总结

| 特性 | V1.0.0 | Unreleased (2025-11-12) |
|------|--------|-------------------------|
| **布局面板数** | 5 个 | 6 个 |
| **Header** | ❌ 只有进度条 | ✅ 完整测试信息 |
| **实时统计** | ✅ 时间窗口统计 | ✅ Last 10s 统计（标题更清晰） |
| **直方图坐标轴** | ❌ 无说明 | ✅ 有说明 (X: Time Range, Y: Request Count) |
| **总体统计** | ❌ 无 | ✅ Min/Max/Avg for all metrics |
| **Footer** | ❌ 无 | ✅ 键盘快捷键 |
| **状态码分布** | ✅ 有 | ❌ 移除（简化布局） |

---

## [1.2.0] - 2025-11-12 - 完整功能实现

### ✨ Added

#### 优化 10: TTFB/FCP/LCP/TTI 详细统计
- **文件**: `pwperf/tui/models.py`, `pwperf/tui/aggregator.py`, `pwperf/tui/renderer.py`
- **新增**: TTFB/FCP/LCP/TTI 的 P50/P90/P95/Mean/Min/Max 统计
- **修改**: WindowStats 添加 24 个新字段（每个指标 6 个统计值）
- **新增方法**: `_calculate_percentiles()` - 计算百分位数的辅助方法
- **效果**: Real-time Statistics 不再显示 "N/A"，显示完整的统计数据
- **参考**: pwperf-js TUI

#### 优化 11: 键盘交互功能
- **文件**: `pwperf/tui/renderer.py`
- **新增**: 键盘监听线程 `_keyboard_listener()`
- **新增**: 键盘处理方法 `_handle_key()`
- **新增**: 保存快照方法 `_save_snapshot()`
- **功能**:
  - `p` - 暂停测试（停止消费结果队列）
  - `r` - 恢复测试
  - `s` - 保存当前快照到 JSON 文件
  - `q` - 退出测试
- **状态**: 暂停时 Footer 显示 "⏸️ PAUSED - Press 'r' to resume"
- **快照**: 保存到 `pwperf-snapshot-YYYYMMDD-HHMMSS.json`
- **参考**: pwperf-js TUI

### 🔧 Changed

#### 暂停状态
- **新增字段**: `is_paused: bool` - 暂停状态标志
- **新增字段**: `footer_message: Optional[str]` - 自定义 Footer 消息
- **修改**: `_run()` 方法 - 暂停时跳过结果消费
- **修改**: `_build_footer()` 方法 - 根据暂停状态显示不同消息

#### 键盘监听
- **新增线程**: `keyboard_thread` - 独立的键盘监听线程
- **平台支持**: 仅在 Unix/Linux/macOS 上支持（使用 termios + select）
- **Windows**: 暂不支持（需要额外的库）

### 📚 Documentation

#### 更新文档
- `pwperf/test-tui-alignment.sh` - 添加键盘交互说明

### 📦 Dependencies

#### 新增依赖
- **requirements.txt**: 添加 `rich>=13.0.0,<14.0.0` - TUI 界面库

### 📊 Statistics

#### 代码变更
- **models.py**: +24 行（新增 TTFB/FCP/LCP/TTI 统计字段）
- **aggregator.py**: +30 行（新增 `_calculate_percentiles()` 方法）
- **renderer.py**: +169 行（键盘监听、暂停/恢复、保存快照）
- **总计**: +223 行

#### 实施时间
- **总时间**: ~1 小时
- **TTFB/FCP/LCP/TTI 统计**: 30 分钟
- **键盘交互功能**: 30 分钟

---

## [1.1.0] - 2025-11-12 - TUI 对齐优化

### ✨ Added

#### 优化 4: Header 面板增强
- **文件**: `pwperf/tui/renderer.py`
- **新增**: URL、VUsers、Remaining 时间、Progress 百分比
- **格式**: `Pwperf Performance Test - {URL}\nVUs: {vusers} | Duration: {duration}s | Elapsed: {elapsed}s | Remaining: {remaining}s | Progress: {progress}%`
- **参考**: pwperf-js TUI

#### 优化 5: Real-time Statistics 7 列表格
- **文件**: `pwperf/tui/renderer.py`
- **新增**: 7 列表格 - Metric | P50 | P90 | P95 | Mean | Min | Max
- **指标**: 只显示 5 个核心指标（Response Time, TTFB, FCP, LCP, TTI）
- **数据格式**: 毫秒 (ms)，2 位小数
- **参考**: pwperf-js TUI

#### 优化 6: 动态 Histogram
- **文件**: `pwperf/tui/aggregator.py`
- **修改**: 从 6 个固定桶改为 8 个动态桶
- **算法**: 基于实际数据的 min/max 自动计算桶范围
- **标签格式**: "120-150ms"
- **参考**: pwperf-js TUI

#### 优化 7: Last 60s Time Series
- **文件**: `pwperf/tui/aggregator.py`, `pwperf/tui/renderer.py`
- **修改**: 从可调时间窗口改为固定 Last 60s
- **数据点**: 60 个（每秒 1 个）
- **标题**: "📉 Requests per Second (Last 60s)"
- **参考**: pwperf-js TUI

#### 优化 8: Total Statistics 7 列表格
- **文件**: `pwperf/tui/renderer.py`
- **新增**: 7 列表格 - Metric | Total | Success | Failed | Min | Max | Avg
- **第一行**: Total Requests（总数/成功/失败）
- **数据格式**: 毫秒 (ms)，1 位小数
- **参考**: pwperf-js TUI

#### 优化 9: Footer 更新
- **文件**: `pwperf/tui/renderer.py`
- **修改**: "💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot"
- **参考**: pwperf-js TUI（完全一致）

### 🔧 Changed

#### TUIRenderer 参数
- **文件**: `pwperf/tui/renderer.py`, `pwperf/runner.py`, `examples/demo_tui.py`
- **新增参数**: `url: str`, `vusers: int`
- **影响**: 所有创建 TUIRenderer 的地方都需要传递这两个参数

#### 数据格式统一
- **修改**: 所有时间指标从秒 (s) 改为毫秒 (ms)
- **影响**: Real-time Statistics, Total Statistics
- **效果**: 与 pwperf-js 保持一致

### 📚 Documentation

#### 新增文档
- `pwperf/docs/tui/TUI_DETAILED_COMPARISON.md` - 详细对比分析（300 行）
- `pwperf/docs/tui/TUI_ALIGNMENT_SUMMARY.md` - 对齐总结（300 行）

#### 测试脚本
- `pwperf/test-tui-alignment.sh` - TUI 对齐测试脚本

### 📊 Statistics

#### 代码变更
- **renderer.py**: +49 行（净增）
- **aggregator.py**: +37 行（净增）
- **runner.py**: +2 行
- **demo_tui.py**: +2 行
- **总计**: +90 行

#### 实施时间
- **总时间**: ~1.5 小时
- **Header 优化**: 15 分钟
- **Real-time Statistics 优化**: 20 分钟
- **Histogram 优化**: 15 分钟
- **Time Series 优化**: 15 分钟
- **Total Statistics 优化**: 20 分钟
- **Footer 优化**: 5 分钟
- **测试和文档**: 10 分钟

---

## 版本对比总表

| 特性 | V1.0.0 | Unreleased | V1.1.0 | V1.2.0 |
|------|--------|------------|--------|--------|
| **布局面板数** | 5 个 | 6 个 | 6 个 | 6 个 |
| **Header 显示 URL/VUsers** | ❌ | ❌ | ✅ | ✅ |
| **Real-time Stats 列数** | 2 | 2 | 7 | 7 |
| **Real-time Stats 指标数** | 15+ | 15+ | 5 | 5 |
| **TTFB/FCP/LCP/TTI 统计** | ❌ | ❌ | ⚠️ 部分 (N/A) | ✅ 完整 |
| **Histogram 桶数** | 6 (固定) | 6 (固定) | 8 (动态) | 8 (动态) |
| **Time Series 窗口** | 可调 | 可调 | Last 60s | Last 60s |
| **Total Statistics 列数** | ❌ | 4 | 7 | 7 |
| **数据单位** | 秒 (s) | 秒 (s) | 毫秒 (ms) | 毫秒 (ms) |
| **Footer 快捷键** | ❌ | q, +/-, a | q, p, r, s | q, p, r, s |
| **键盘交互** | ❌ | ❌ | ❌ | ✅ (p/r/s/q) |
| **保存快照** | ❌ | ❌ | ❌ | ✅ (JSON) |
| **暂停/恢复** | ❌ | ❌ | ❌ | ✅ |
| **与 pwperf-js 对齐度** | ~50% | ~70% | ~90% | ~98% |

---

**维护者**: Chen Jianjun (c2j)
**项目**: Gartlin/pwperf
**当前版本**: V1.2.0
**更新日期**: 2025-11-12

