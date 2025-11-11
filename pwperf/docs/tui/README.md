# Pwperf TUI 功能设计文档

## 📚 文档概览

本目录包含 Pwperf 命令行工具的 **TUI（Terminal User Interface）实时状态显示功能** 的完整设计文档。

---

## 🎯 快速导航

### 🚀 快速开始

1. **了解 TUI 功能** → 阅读 [TUI_DESIGN_SUMMARY.md](./TUI_DESIGN_SUMMARY.md)
2. **查看兼容性分析** → 阅读 [TUI_COMPATIBILITY_ANALYSIS.md](./TUI_COMPATIBILITY_ANALYSIS.md) ⭐
3. **开始实施** → 阅读 [TUI_IMPLEMENTATION_PLAN.md](./TUI_IMPLEMENTATION_PLAN.md)
4. **跟踪进度** → 使用 [TUI_CHECKLIST.md](./TUI_CHECKLIST.md)
5. **开发参考** → 使用 [TUI_QUICK_REFERENCE.md](./TUI_QUICK_REFERENCE.md)

### 📖 完整文档列表

| 文档 | 说明 | 优先级 |
|------|------|--------|
| [TUI_INDEX.md](./TUI_INDEX.md) | 文档索引与导航 | ⭐⭐⭐ |
| [TUI_COMPATIBILITY_ANALYSIS.md](./TUI_COMPATIBILITY_ANALYSIS.md) | **兼容性分析报告** | ⭐⭐⭐ |
| [TUI_DESIGN_SUMMARY.md](./TUI_DESIGN_SUMMARY.md) | 总结性文档 | ⭐⭐⭐ |
| [TUI_DESIGN.md](./TUI_DESIGN.md) | 完整技术设计 | ⭐⭐⭐ |
| [TUI_IMPLEMENTATION_PLAN.md](./TUI_IMPLEMENTATION_PLAN.md) | 实施方案 | ⭐⭐⭐ |
| [TUI_UI_MOCKUP.md](./TUI_UI_MOCKUP.md) | 界面设计详细稿 | ⭐⭐ |
| [TUI_TECHNICAL_DECISIONS.md](./TUI_TECHNICAL_DECISIONS.md) | 技术决策文档 | ⭐⭐ |
| [TUI_CHECKLIST.md](./TUI_CHECKLIST.md) | 实施检查清单 | ⭐⭐⭐ |
| [TUI_QUICK_REFERENCE.md](./TUI_QUICK_REFERENCE.md) | 快速参考卡片 | ⭐⭐⭐ |

---

## ✅ 兼容性分析结论

### 当前代码兼容性：✅ **完全兼容**

根据 [TUI_COMPATIBILITY_ANALYSIS.md](./TUI_COMPATIBILITY_ANALYSIS.md) 的详细分析：

1. ✅ **数据完整性**：所有 TUI 需要的核心指标都已经在采集
   - timestamp, worker_id, response_time, fcp, lcp, tti, domContentLoaded, load
   - success/error 标志和错误信息

2. ✅ **架构合理性**：异步执行、并发运行、采样循环都已经实现
   - VUWorker 使用 asyncio 异步执行
   - PerformanceRunner 使用 asyncio.gather 并发运行多个 VU
   - _sampling_loop 持续采样

3. ✅ **扩展性**：代码结构清晰，扩展点明确
   - VUWorker 可以轻松添加队列参数
   - PerformanceRunner 可以轻松添加 TUI 模式
   - CLI 可以轻松添加 TUI 参数

4. ✅ **修改量小**：只需要 **65-95 行代码修改**即可支持 TUI
   - VUWorker: 10-15 行
   - PerformanceRunner: 30-40 行
   - MetricCollector: 5-10 行
   - CLI: 20-30 行

### 实施可行性：✅ **高度可行**

- **修改量**：约 65-95 行代码（现有代码约 500 行，修改比例 ~15%）
- **风险**：低（主要是添加新功能，不影响现有逻辑）
- **时间**：3-5 天（MVP），8-13 天（完整功能）

---

## 🎯 核心功能

### 实时 TUI 功能

1. **运行与数据流**
   - 工作者通过 `asyncio.Queue` 持续上报请求结果
   - TUI 从队列消费数据并实时聚合
   - 16 FPS 渲染循环

2. **版面与可视化**
   - 顶部进度条（Gauge）
   - 中部统计面板（最近时间窗统计、状态码分布、错误分布）
   - 底部图表（时间序列条形图、响应时间直方图）

3. **交互**
   - `+/-`：缩放时间尺度
   - `a`：切换自动/手动模式
   - `q` 或 `Ctrl-C`：退出

4. **配置**
   - `--no-tui`：禁用 TUI
   - `--fps`：控制帧率
   - `--disable-color`：禁用颜色
   - 自动 TTY 检测

---

## 🏗️ 技术栈

| 组件 | 技术 | 版本 |
|------|------|------|
| TUI 库 | Rich | >=13.0.0 |
| 数据通信 | asyncio.Queue | 标准库 |
| 线程模型 | threading | 标准库 |
| 可选依赖 | psutil | >=5.9.0 |

---

## 📈 实施时间线

```
Week 1:
  Day 1-2: Phase 1 - 基础架构（数据模型、聚合器）
  Day 3-5: Phase 2 - TUI 渲染器（布局、面板）

Week 2:
  Day 1-2: Phase 3 - 可视化图表（时间序列、直方图）
  Day 3:   Phase 4 - 交互功能（键盘输入）
  Day 4-5: Phase 5 - 集成到现有代码

Week 3:
  Day 1-2: Phase 6 - 测试与调优
  Day 3:   Phase 7 - 文档与发布
```

**总计**：8-13 天（核心功能 3-5 天）

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install rich>=13.0.0
```

### 2. 创建目录结构

```bash
mkdir -p pwperf/tui
touch pwperf/tui/__init__.py
touch pwperf/tui/models.py
touch pwperf/tui/aggregator.py
touch pwperf/tui/renderer.py
```

### 3. 实现数据模型

参考 [TUI_IMPLEMENTATION_PLAN.md](./TUI_IMPLEMENTATION_PLAN.md) 中的代码框架

### 4. 运行测试

```bash
# 启用 TUI（默认）
pwperf run -u 10 -d 60 --url https://example.com

# 禁用 TUI
pwperf run -u 10 -d 60 --url https://example.com --no-tui
```

---

## 📊 文档统计

| 文档 | 行数 | 大小 |
|------|------|------|
| TUI_INDEX.md | ~350 | 8.7K |
| TUI_COMPATIBILITY_ANALYSIS.md | ~250 | 12K |
| TUI_DESIGN_SUMMARY.md | ~300 | 11K |
| TUI_DESIGN.md | ~550 | 20K |
| TUI_IMPLEMENTATION_PLAN.md | ~520 | 16K |
| TUI_UI_MOCKUP.md | ~320 | 18K |
| TUI_TECHNICAL_DECISIONS.md | ~460 | 10K |
| TUI_CHECKLIST.md | ~360 | 10K |
| TUI_QUICK_REFERENCE.md | ~525 | 10K |
| **总计** | **~3,635** | **~116K** |

---

## ✅ 成功标准

- [ ] TUI 在 TTY 环境下自动启用
- [ ] TUI 在非 TTY 环境下自动禁用
- [ ] 所有界面元素正确显示
- [ ] 键盘交互正常工作
- [ ] TUI 对测试性能影响 < 5%
- [ ] 16 FPS 渲染流畅
- [ ] 所有单元测试通过
- [ ] 所有集成测试通过
- [ ] 文档完整且准确

---

## 🤝 贡献指南

### 实施顺序

1. **第一个 PR**：数据模型 + 聚合器 + 单元测试
2. **第二个 PR**：修改 VUWorker 和 PerformanceRunner
3. **第三个 PR**：实现 TUI 渲染器
4. **第四个 PR**：集成到 CLI
5. **第五个 PR**：测试、文档、发布

### 代码审查要点

- [ ] 代码符合 PEP 8 规范
- [ ] 所有公共方法有文档字符串
- [ ] 单元测试覆盖率 > 80%
- [ ] 性能测试通过
- [ ] 文档更新完整

---

## 📚 参考资料

1. **Rich 官方文档**：https://rich.readthedocs.io/
2. **k6 TUI 设计**：https://k6.io/docs/
3. **wrk2 输出格式**：https://github.com/giltene/wrk2
4. **Python asyncio**：https://docs.python.org/3/library/asyncio.html

---

## 📝 更新日志

| 日期 | 版本 | 更新内容 |
|------|------|---------|
| 2025-11-11 | 1.0 | 初始设计文档完成 |
| 2025-11-11 | 1.1 | 添加兼容性分析报告 |

---

## 🎉 总结

本次设计提供了 Pwperf TUI 功能的**完整、详细、可执行**的设计方案：

✅ **9 份完整设计文档**（~3,635 行，~116KB）  
✅ **兼容性分析报告**（确认当前代码完全兼容）  
✅ **清晰的技术方案**（Rich + asyncio.Queue + 独立线程）  
✅ **详细的实施计划**（7 个阶段，8-13 天）  
✅ **完整的代码框架**（数据模型、聚合器、渲染器）  
✅ **充分的开发支持**（快速参考、代码模板、调试技巧）  

**关键发现**：当前代码架构非常适合添加 TUI 功能，只需要 **65-95 行代码修改**（修改比例 ~15%），即可实现完整的 TUI 实时监测功能！

**预计时间**：**3-5 天**（MVP），**8-13 天**（完整功能）

---

**设计完成！准备开始实施！🚀**

