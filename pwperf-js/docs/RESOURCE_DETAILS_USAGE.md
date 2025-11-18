# 资源明细数据收集使用指南

## 📋 概述

pwperf-js 支持收集页面加载过程中所有资源的详细时间信息，包括 CSS、JavaScript、图片、XHR 请求等。这些数据可以导出为 JSON 或 CSV 格式，用于深度性能分析。

---

## 🚀 快速开始

### 基本用法

```bash
# 启用资源明细收集
pwperf run --url https://example.com \
  --vusers 5 \
  --duration 30 \
  --export-resources
```

这将：
1. 收集每个页面加载的所有资源详情
2. 自动导出为 JSON 和 CSV 格式
3. 文件名格式：`pwperf-resources-{timestamp}-resources.json`

---

## 📊 CLI 选项

### `--export-resources`

启用资源明细数据收集。

```bash
pwperf run --url https://example.com --export-resources
```

### `--resource-sampling-rate <number>`

设置资源收集的采样率。默认值：`1`（每个样本都收集）

```bash
# 每 5 个样本收集一次资源明细（减少数据量）
pwperf run --url https://example.com \
  --export-resources \
  --resource-sampling-rate 5
```

**使用场景**:
- 长时间测试（减少数据量）
- 只需要抽样数据
- 降低性能影响

### `--resource-types <types>`

过滤要收集的资源类型（逗号分隔）。

```bash
# 只收集 JavaScript 和 CSS 资源
pwperf run --url https://example.com \
  --export-resources \
  --resource-types "script,css"

# 只收集 XHR 和 Fetch 请求
pwperf run --url https://example.com \
  --export-resources \
  --resource-types "xmlhttprequest,fetch"
```

**可用类型**:
- `script` - JavaScript 文件
- `css` - CSS 样式表
- `img` - 图片
- `xmlhttprequest` - XHR 请求
- `fetch` - Fetch API 请求
- `document` - HTML 文档
- `font` - 字体文件
- `other` - 其他资源

### `--output <file>`

指定输出文件名（不含扩展名）。

```bash
pwperf run --url https://example.com \
  --export-resources \
  --output my-test
```

生成的文件：
- `my-test-resources.json`
- `my-test-page-metrics.csv`
- `my-test-resource-details.csv`

---

## 📁 输出格式

### JSON 格式

完整的结构化数据，包含测试信息、汇总统计和详细的资源数据。

**文件名**: `{output}-resources.json`

**结构**:
```json
{
  "testInfo": {
    "url": "https://example.com",
    "startTime": "2025-11-12T10:00:00.000Z",
    "duration": 60000,
    "config": { ... }
  },
  "summary": {
    "totalSamples": 30,
    "totalResources": 1350,
    "avgResourcesPerPage": 45,
    "totalTransferSize": 61440000
  },
  "samples": [
    {
      "sampleId": 1,
      "timestamp": 1699876543210,
      "pageMetrics": { ... },
      "resourceSummary": { ... },
      "resources": [
        {
          "url": "https://example.com/app.js",
          "type": "script",
          "protocol": "h2",
          "duration": 230.6,
          "timing": {
            "dnsTime": 0,
            "tcpTime": 0,
            "sslTime": 0,
            "waitTime": 120.5,
            "downloadTime": 110.1
          },
          "size": {
            "transferSize": 125678,
            "encodedSize": 120000,
            "decodedSize": 350000
          },
          "cached": false,
          "compression": 0.34
        }
      ]
    }
  ]
}
```

### CSV 格式

两个 CSV 文件，便于在 Excel 或数据库中分析。

#### 1. 页面级指标 (`{output}-page-metrics.csv`)

包含每个样本的页面级性能指标。

**列**:
- `sampleId` - 样本 ID
- `timestamp` - 时间戳
- `workerId` - Worker ID
- `url` - 页面 URL
- `success` - 是否成功
- `statusCode` - HTTP 状态码
- `responseTime` - 响应时间
- `serverResponseTime` - 服务器响应时间
- `domContentLoaded` - DOMContentLoaded 时间
- `loadTime` - Load 时间
- `finishTime` - 完成时间
- `fcp` - First Contentful Paint
- `lcp` - Largest Contentful Paint
- `tti` - Time to Interactive
- `cls` - Cumulative Layout Shift
- `resourceCount` - 资源数量
- `totalTransferSize` - 总传输大小
- `cachedCount` - 缓存资源数量

#### 2. 资源级明细 (`{output}-resource-details.csv`)

包含每个资源的详细时间信息。

**列**:
- `sampleId` - 样本 ID
- `timestamp` - 时间戳
- `workerId` - Worker ID
- `pageUrl` - 页面 URL
- `resourceUrl` - 资源 URL
- `type` - 资源类型
- `protocol` - 协议
- `startTime` - 开始时间
- `endTime` - 结束时间
- `duration` - 总时长
- `dnsTime` - DNS 时间
- `tcpTime` - TCP 时间
- `sslTime` - SSL 时间
- `waitTime` - 等待时间
- `downloadTime` - 下载时间
- `transferSize` - 传输大小
- `encodedSize` - 编码大小
- `decodedSize` - 解码大小
- `cached` - 是否缓存
- `compression` - 压缩率

---

## 💡 使用场景

### 场景 1: 性能瓶颈分析

找出加载最慢的资源：

```bash
# 收集资源明细
pwperf run --url https://example.com \
  --vusers 10 \
  --duration 60 \
  --export-resources

# 分析 CSV 数据（按 duration 排序）
sort -t, -k10 -nr my-test-resource-details.csv | head -20
```

### 场景 2: 缓存效率分析

分析哪些资源被缓存：

```bash
# 收集数据
pwperf run --url https://example.com \
  --export-resources

# 统计缓存命中率
awk -F, 'NR>1 {total++; if($19=="true") cached++} END {print "Cache Hit Rate:", cached/total*100"%"}' \
  my-test-resource-details.csv
```

### 场景 3: 第三方资源分析

只分析 XHR/Fetch 请求：

```bash
pwperf run --url https://example.com \
  --export-resources \
  --resource-types "xmlhttprequest,fetch"
```

### 场景 4: 长时间监控

使用采样率减少数据量：

```bash
# 24 小时测试，每 10 个样本收集一次资源
pwperf run --url https://example.com \
  --vusers 5 \
  --duration 86400 \
  --export-resources \
  --resource-sampling-rate 10
```

---

## 📈 数据分析示例

### 使用 jq 分析 JSON

```bash
# 查看测试摘要
cat test-resources.json | jq '.summary'

# 查看平均资源数量
cat test-resources.json | jq '.summary.avgResourcesPerPage'

# 查看按类型分组的资源统计
cat test-resources.json | jq '.samples[0].resourceSummary.byType'

# 找出最大的资源
cat test-resources.json | jq '.samples[].resources[] | select(.size.transferSize > 100000)'
```

### 使用 SQL 分析 CSV

```sql
-- 导入 CSV 到 SQLite
.mode csv
.import test-resource-details.csv resources

-- 按类型统计
SELECT 
  type,
  COUNT(*) as count,
  AVG(duration) as avg_duration,
  SUM(transferSize) as total_size
FROM resources
GROUP BY type
ORDER BY total_size DESC;

-- 找出慢速资源
SELECT resourceUrl, type, duration, waitTime
FROM resources
WHERE duration > 500
ORDER BY duration DESC
LIMIT 20;
```

---

## ⚠️ 注意事项

### 1. 数据量

资源明细数据可能很大：
- 每个页面 ~50-200 个资源
- 每个资源 ~500 字节
- 60 秒测试，10 VU = ~15 MB 数据

**建议**:
- 使用 `--resource-sampling-rate` 减少数据量
- 使用 `--resource-types` 过滤不需要的资源
- 短时间测试时使用

### 2. 性能影响

收集资源明细会略微增加性能开销（~5-10ms per sample）。

**建议**:
- 生产环境监控时使用采样率
- 性能测试时可以全量收集

### 3. 跨域资源

跨域资源的某些时间字段可能为 0，除非服务器设置了 `Timing-Allow-Origin` 头。

---

## 🔧 编程使用

```typescript
import { PerformanceRunner } from './core/runner';
import { ResourceExporter } from './reporters/resource-exporter';
import * as fs from 'fs';

const runner = new PerformanceRunner({
  url: 'https://example.com',
  vusers: 10,
  duration: 60,
  collectResourceDetails: true,
  resourceSamplingRate: 1,
  resourceTypeFilter: ['script', 'css'],
});

const result = await runner.run();

// 导出 JSON
const exporter = new ResourceExporter();
const json = exporter.exportToJSON(result, true);
fs.writeFileSync('resources.json', json);

// 导出 CSV
const { pageMetrics, resourceDetails } = exporter.exportToCSV(result);
fs.writeFileSync('page-metrics.csv', pageMetrics);
fs.writeFileSync('resource-details.csv', resourceDetails);
```

---

## 📚 相关文档

- [可行性分析](./RESOURCE_DETAILS_FEASIBILITY.md)
- [数据示例](./RESOURCE_DETAILS_EXAMPLE.md)
- [API 文档](../API.md)

---

**版本**: V1.0  
**更新日期**: 2025-11-12

