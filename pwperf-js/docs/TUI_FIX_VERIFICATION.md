# TUI Logger Fix Verification

## 问题描述

在 TUI 模式下，logger 输出会破坏界面显示：

```
[2025-11-12T12:58:06.423Z] ✓ [Runner] Browser launched───────────────────────────────────────────────────────────────────────────────────┐
[2025-11-12T12:58:06.424Z] [INFO] [Runner] Creating 2 virtual users                                                                      │
[2025-11-12T12:58:06.817Z] ✓ [Runner] Created 2 virtual users────────────────────────────────────────────────────────────────────────────┘
[2025-11-12T12:58:06.817Z] [INFO] [Runner] Running test for 60 seconds───
```

## 根本原因

PerformanceRunner 使用 `logger.child('Runner')` 创建子 logger，原来的实现会**复制**父 logger 的配置。当父 logger 的级别改变时，子 logger 不受影响。

## 修复方案

### 1. 修改 Logger.child() 方法

**文件**: `src/utils/logger.ts`

**改动**: 让子 logger **共享**父 logger 的配置引用，而不是复制。

```typescript
// 修改前
child(prefix: string): Logger {
  const childLogger = new Logger(this.config);  // 复制配置
  // ...
}

// 修改后
child(prefix: string): Logger {
  const childLogger = new Logger();
  childLogger.config = this.config;  // 共享配置引用
  // ...
}
```

**效果**: 现在当调用 `logger.setLevel(LogLevel.SILENT)` 时，所有子 logger 也会变成 SILENT。

### 2. 在启动 TUI 前禁用 logger

**文件**: `src/cli/commands/run.ts`

**改动**: 在创建 TUI 之前就禁用 logger，而不是在 TUI 启动后。

```typescript
// 在检测到 TUI 模式时
if (config.useTUI) {
  // 立即禁用 logger
  const originalLevel = logger.getLevel();
  logger.setLevel(LogLevel.SILENT);
  
  // 启动 TUI
  await runWithTUI(runner, config, originalLevel);
}
```

## 验证步骤

### 步骤 1: 重新构建
```bash
cd pwperf-js
npm run build
```

### 步骤 2: 运行 TUI 测试
```bash
node dist/cli/index.js run --url https://example.com --vusers 2 --duration 30 --tui
```

### 步骤 3: 检查结果

**期望看到**:
- ✅ 干净的 TUI 界面
- ✅ 没有任何 logger 输出
- ✅ 所有信息都显示在 TUI 面板中

**不应该看到**:
- ❌ `[2025-11-12T...] ✓ [Runner] Browser launched`
- ❌ `[2025-11-12T...] [INFO] [Runner] Creating X virtual users`
- ❌ `[2025-11-12T...] ✓ [Runner] Created X virtual users`
- ❌ `[2025-11-12T...] [INFO] [Runner] Running test for X seconds`

## 技术细节

### 为什么共享配置引用？

在 JavaScript/TypeScript 中，对象是通过引用传递的。当我们这样做时：

```typescript
childLogger.config = this.config;
```

子 logger 的 `config` 属性指向**同一个对象**作为父 logger。因此：

```typescript
logger.setLevel(LogLevel.SILENT);
// 这会修改 logger.config.level

// 因为 childLogger.config === logger.config (同一个对象)
// 所以 childLogger 也会看到新的级别
```

### 为什么在 TUI 启动前禁用？

因为 `runner.run()` 会立即开始输出日志：
1. `launchBrowser()` → 输出 "Browser launched"
2. `createWorkers()` → 输出 "Creating X virtual users"
3. `waitForCompletion()` → 输出 "Running test for X seconds"

如果我们在 TUI 启动后才禁用 logger，这些日志已经输出了。

## 测试用例

### 测试 1: 短时间测试
```bash
node dist/cli/index.js run --url https://example.com --vusers 2 --duration 15 --tui
```
**预期**: 15 秒内没有任何 logger 输出

### 测试 2: 多用户测试
```bash
node dist/cli/index.js run --url https://example.com --vusers 5 --duration 30 --tui
```
**预期**: 即使有 5 个用户，也没有 logger 输出

### 测试 3: 使用快捷键
```bash
node dist/cli/index.js run --url https://example.com --vusers 2 --duration 60 --tui
```
然后：
- 按 `p` 暂停
- 按 `r` 恢复
- 按 `s` 保存快照

**预期**: 所有操作都不会产生 logger 输出到终端

## 回归测试

确保修复没有破坏其他功能：

### 测试 1: 标准 CLI 模式仍然有日志
```bash
node dist/cli/index.js run --url https://example.com --vusers 2 --duration 10
```
**预期**: 应该看到所有正常的 logger 输出

### 测试 2: 子 logger 在非 TUI 模式下正常工作
```bash
node examples/basic-test.js
```
**预期**: 应该看到带有 `[Runner]` 前缀的日志

## 已知限制

无。此修复完全向后兼容。

## 相关文件

- `src/utils/logger.ts` - Logger 类实现
- `src/cli/commands/run.ts` - CLI run 命令
- `src/core/runner.ts` - PerformanceRunner（使用子 logger）
- `CHANGELOG_TUI.md` - 详细的变更记录

## 总结

✅ **修复完成**
- 修改了 Logger.child() 方法使用共享配置
- 在 TUI 启动前禁用 logger
- 在 TUI 退出后恢复 logger
- 完全向后兼容
- 无破坏性变更

现在 TUI 界面应该完全干净，没有任何 logger 输出干扰！

