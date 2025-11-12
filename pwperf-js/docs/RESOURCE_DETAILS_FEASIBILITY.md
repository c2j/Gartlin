# 资源明细数据收集可行性分析

## 📋 需求概述

**目标**: 记录测试期间的明细数据，包括：
- **页面级数据**: 主文档的性能指标
- **资源级数据**: 页面中所有内置资源（CSS、JS、XHR、图片等）的详细信息

**必需字段**:
- URL
- 开始时间
- 完成时间
- 加载时间
- 等待时间
- 大小
- 类型

**用途**: 提供给其他应用进行深度分析

---

## ✅ 可行性结论

**结论**: **完全可行** ✅

pwperf-js 已经具备收集资源明细数据的基础能力，只需要：
1. 扩展现有的 `MetricCollector` 类
2. 增强 `ResourceTiming` 类型定义
3. 添加数据导出功能

**实现难度**: ⭐⭐☆☆☆ (简单)  
**预计工作量**: 1-2 天

---

## 🔍 现有能力分析

### 1. 已有的资源收集功能

pwperf-js 的 `MetricCollector` 类已经实现了基础的资源收集：

<augment_code_snippet path="pwperf-js/src/core/collector.ts" mode="EXCERPT">
````typescript
/**
 * Collect resource timing data
 */
private async collectResourceTiming(): Promise<ResourceTiming[]> {
  return await this.page.evaluate(() => {
    return performance.getEntriesByType('resource').map((r) => {
      const resource = r as any;
      return {
        name: resource.name,
        fetchStart: resource.fetchStart,
        duration: resource.duration,
        transferSize: resource.transferSize,
        initiatorType: resource.initiatorType,
      };
    });
  });
}
````
</augment_code_snippet>

**当前收集的字段**:
- ✅ `name` - URL
- ✅ `fetchStart` - 开始时间
- ✅ `duration` - 加载时间
- ✅ `transferSize` - 大小
- ✅ `initiatorType` - 类型

**缺少的字段**:
- ❌ 完成时间 (可计算: `fetchStart + duration`)
- ❌ 等待时间 (需要添加)
- ❌ 更详细的时间分解

---

## 📊 Playwright Performance API 能力

### 1. PerformanceResourceTiming API

Playwright 通过 `performance.getEntriesByType('resource')` 可以获取所有资源的详细时间信息：

```typescript
interface PerformanceResourceTiming {
  // 基本信息
  name: string;                    // 资源 URL
  entryType: string;               // "resource"
  initiatorType: string;           // 资源类型: script, css, img, xmlhttprequest, fetch, etc.
  
  // 时间信息 (所有时间都是相对于 navigationStart 的毫秒数)
  startTime: number;               // 开始时间
  fetchStart: number;              // 开始获取时间
  domainLookupStart: number;       // DNS 查询开始
  domainLookupEnd: number;         // DNS 查询结束
  connectStart: number;            // TCP 连接开始
  connectEnd: number;              // TCP 连接结束
  secureConnectionStart: number;   // SSL 握手开始
  requestStart: number;            // 请求开始
  responseStart: number;           // 响应开始
  responseEnd: number;             // 响应结束
  duration: number;                // 总时长
  
  // 大小信息
  transferSize: number;            // 传输大小 (包括 HTTP 头)
  encodedBodySize: number;         // 编码后的 body 大小
  decodedBodySize: number;         // 解码后的 body 大小
  
  // 其他
  nextHopProtocol: string;         // 协议: h2, http/1.1, etc.
  serverTiming: PerformanceServerTiming[];  // 服务器时间
}
```

**完全满足需求！** ✅

---

## 🎯 详细字段映射

### 需求字段 → Playwright API 映射

| 需求字段 | Playwright API | 计算方式 | 说明 |
|---------|---------------|---------|------|
| **URL** | `name` | 直接获取 | 资源完整 URL |
| **开始时间** | `fetchStart` | 直接获取 | 相对于页面导航开始的时间 |
| **完成时间** | `responseEnd` | 直接获取 | 响应完成时间 |
| **加载时间** | `duration` | 直接获取 | 总加载时长 |
| **等待时间** | - | `responseStart - requestStart` | 服务器处理时间 (TTFB) |
| **大小** | `transferSize` | 直接获取 | 传输大小 (字节) |
| **类型** | `initiatorType` | 直接获取 | script, css, img, xhr, fetch, etc. |

### 额外可提供的字段

| 字段 | API | 说明 |
|------|-----|------|
| **DNS 时间** | `domainLookupEnd - domainLookupStart` | DNS 查询耗时 |
| **TCP 时间** | `connectEnd - connectStart` | TCP 连接耗时 |
| **SSL 时间** | `connectEnd - secureConnectionStart` | SSL 握手耗时 |
| **下载时间** | `responseEnd - responseStart` | 内容下载耗时 |
| **编码大小** | `encodedBodySize` | 压缩后的大小 |
| **解码大小** | `decodedBodySize` | 解压后的大小 |
| **协议** | `nextHopProtocol` | HTTP/1.1, h2, h3 |
| **缓存状态** | - | `transferSize === 0` 表示从缓存加载 |

---

## 📐 数据结构设计

### 1. 增强的 ResourceTiming 类型

```typescript
// src/types/metrics.ts

/**
 * 详细的资源时间信息
 */
export interface DetailedResourceTiming {
  // 基本信息
  url: string;                     // 资源 URL
  type: string;                    // 资源类型
  protocol: string;                // 协议 (http/1.1, h2, etc.)
  
  // 时间信息 (毫秒)
  startTime: number;               // 开始时间
  endTime: number;                 // 完成时间
  duration: number;                // 总时长
  
  // 时间分解
  dnsTime: number;                 // DNS 查询时间
  tcpTime: number;                 // TCP 连接时间
  sslTime: number;                 // SSL 握手时间
  waitTime: number;                // 等待时间 (TTFB)
  downloadTime: number;            // 下载时间
  
  // 大小信息 (字节)
  transferSize: number;            // 传输大小
  encodedSize: number;             // 编码大小
  decodedSize: number;             // 解码大小
  
  // 状态
  cached: boolean;                 // 是否从缓存加载
  
  // 时间戳 (绝对时间)
  timestamp: number;               // 采样时间戳
  workerId: number;                // Worker ID
}
```

### 2. 页面级数据结构

```typescript
/**
 * 页面级性能数据
 */
export interface PagePerformanceDetails {
  // 基本信息
  url: string;                     // 页面 URL
  timestamp: number;               // 采样时间戳
  workerId: number;                // Worker ID
  success: boolean;                // 是否成功
  
  // 页面时间指标
  responseTime: number;            // 总响应时间
  serverResponseTime: number;      // 服务器响应时间 (TTFB)
  domContentLoaded: number;        // DOMContentLoaded
  loadTime: number;                // Load 事件
  finishTime: number;              // 所有资源加载完成
  
  // Web Vitals
  fcp: number;                     // First Contentful Paint
  lcp: number;                     // Largest Contentful Paint
  tti: number;                     // Time to Interactive
  cls: number;                     // Cumulative Layout Shift
  
  // 资源统计
  resourceCount: number;           // 资源总数
  totalTransferSize: number;       // 总传输大小
  
  // 资源明细
  resources: DetailedResourceTiming[];
}
```

---

## 🛠️ 实现方案

### 方案 1: 扩展 MetricCollector (推荐) ⭐

**优点**:
- ✅ 最小改动
- ✅ 复用现有代码
- ✅ 向后兼容

**实现步骤**:

1. **扩展 ResourceTiming 类型** (5 分钟)
   ```typescript
   // src/types/metrics.ts
   export interface DetailedResourceTiming {
     // ... (见上面的设计)
   }
   ```

2. **增强 collectResourceTiming 方法** (30 分钟)
   ```typescript
   // src/core/collector.ts
   async collectDetailedResourceTiming(): Promise<DetailedResourceTiming[]> {
     return await this.page.evaluate(() => {
       return performance.getEntriesByType('resource').map((entry) => {
         const r = entry as PerformanceResourceTiming;
         return {
           url: r.name,
           type: r.initiatorType,
           protocol: r.nextHopProtocol,
           startTime: r.fetchStart,
           endTime: r.responseEnd,
           duration: r.duration,
           dnsTime: r.domainLookupEnd - r.domainLookupStart,
           tcpTime: r.connectEnd - r.connectStart,
           sslTime: r.secureConnectionStart > 0 
             ? r.connectEnd - r.secureConnectionStart 
             : 0,
           waitTime: r.responseStart - r.requestStart,
           downloadTime: r.responseEnd - r.responseStart,
           transferSize: r.transferSize,
           encodedSize: r.encodedBodySize,
           decodedSize: r.decodedBodySize,
           cached: r.transferSize === 0,
           timestamp: Date.now(),
           workerId: 0, // 由调用者设置
         };
       });
     });
   }
   ```

3. **修改 Worker 收集逻辑** (30 分钟)
   ```typescript
   // src/core/worker.ts
   const resources = await collector.collectDetailedResourceTiming();
   
   // 保存到结果中
   result.resources = resources.map(r => ({
     ...r,
     workerId: this.id,
   }));
   ```

4. **添加导出功能** (1 小时)
   ```typescript
   // src/reporters/resource-exporter.ts
   export class ResourceExporter {
     exportToCSV(results: PagePerformanceDetails[]): string {
       // 导出为 CSV
     }
     
     exportToJSON(results: PagePerformanceDetails[]): string {
       // 导出为 JSON
     }
   }
   ```

**总工作量**: 2-3 小时

---

## 📤 数据导出格式

### 1. JSON 格式

```json
{
  "testInfo": {
    "url": "https://example.com",
    "startTime": "2025-11-12T10:00:00Z",
    "duration": 60,
    "vusers": 10
  },
  "samples": [
    {
      "timestamp": 1699876543210,
      "workerId": 1,
      "url": "https://example.com",
      "success": true,
      "responseTime": 1245.5,
      "resourceCount": 45,
      "totalTransferSize": 2048576,
      "resources": [
        {
          "url": "https://example.com/style.css",
          "type": "css",
          "protocol": "h2",
          "startTime": 10.5,
          "endTime": 125.3,
          "duration": 114.8,
          "dnsTime": 0,
          "tcpTime": 0,
          "sslTime": 0,
          "waitTime": 45.2,
          "downloadTime": 69.6,
          "transferSize": 15234,
          "encodedSize": 15000,
          "decodedSize": 45000,
          "cached": false
        },
        // ... 更多资源
      ]
    }
  ]
}
```

### 2. CSV 格式 (扁平化)

```csv
timestamp,workerId,pageUrl,resourceUrl,type,protocol,startTime,endTime,duration,dnsTime,tcpTime,sslTime,waitTime,downloadTime,transferSize,encodedSize,decodedSize,cached
1699876543210,1,https://example.com,https://example.com/style.css,css,h2,10.5,125.3,114.8,0,0,0,45.2,69.6,15234,15000,45000,false
1699876543210,1,https://example.com,https://example.com/app.js,script,h2,15.2,245.8,230.6,0,0,0,120.5,110.1,125678,120000,350000,false
```

---

## 🎯 使用示例

### 1. CLI 使用

```bash
# 收集资源明细并导出为 JSON
pwperf run --url https://example.com \
  --vusers 10 \
  --duration 60 \
  --export-resources \
  --output resources.json

# 导出为 CSV
pwperf run --url https://example.com \
  --vusers 10 \
  --duration 60 \
  --export-resources \
  --output resources.csv \
  --format csv
```

### 2. 编程使用

```typescript
const runner = new PerformanceRunner({
  url: 'https://example.com',
  vusers: 10,
  duration: 60,
  collectResourceDetails: true,  // 启用资源明细收集
});

const result = await runner.run();

// 导出资源明细
const exporter = new ResourceExporter();
const json = exporter.exportToJSON(result.resourceDetails);
fs.writeFileSync('resources.json', json);
```

---

## ⚠️ 注意事项

### 1. 性能影响

**资源数量**: 一个页面可能有 50-200 个资源  
**数据量**: 每个资源 ~500 字节  
**总数据量**: 60 秒测试，10 VU，每 2 秒采样 = 300 个样本 × 100 资源 × 500 字节 = **15 MB**

**建议**:
- ✅ 默认关闭，通过选项启用
- ✅ 提供采样率选项 (例如每 5 个样本收集一次资源明细)
- ✅ 提供资源过滤选项 (例如只收集 XHR/Fetch)

### 2. 浏览器兼容性

- ✅ Chromium: 完全支持
- ✅ Firefox: 完全支持
- ✅ WebKit: 部分支持 (某些字段可能为 0)

### 3. 跨域资源

跨域资源的某些时间字段可能为 0，除非服务器设置了 `Timing-Allow-Origin` 头。

---

## 📋 实施计划

### Phase 1: 核心功能 (1 天)

- [ ] 扩展 `DetailedResourceTiming` 类型定义
- [ ] 实现 `collectDetailedResourceTiming()` 方法
- [ ] 修改 Worker 收集逻辑
- [ ] 添加到 `RequestResult` 类型

### Phase 2: 导出功能 (0.5 天)

- [ ] 实现 JSON 导出
- [ ] 实现 CSV 导出
- [ ] 添加 CLI 选项

### Phase 3: 优化和文档 (0.5 天)

- [ ] 添加采样率选项
- [ ] 添加资源过滤选项
- [ ] 编写文档
- [ ] 添加示例

**总计**: 2 天

---

## ✅ 结论

**可行性**: ✅ **完全可行**

**理由**:
1. ✅ Playwright 提供完整的 Performance API
2. ✅ 所有需求字段都可以获取
3. ✅ 现有代码已有基础，只需扩展
4. ✅ 实现简单，工作量小

**建议**:
- 优先实现 JSON 导出 (最灵活)
- 提供 CSV 导出 (便于 Excel 分析)
- 默认关闭，避免性能影响
- 提供过滤选项，减少数据量

**下一步**: 等待确认后开始实施 🚀

