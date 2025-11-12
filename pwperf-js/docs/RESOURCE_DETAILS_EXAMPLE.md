# 资源明细数据示例

## 📊 完整数据示例

### 1. JSON 格式输出

```json
{
  "testInfo": {
    "testName": "Example.com Performance Test",
    "url": "https://example.com",
    "startTime": "2025-11-12T10:00:00.000Z",
    "endTime": "2025-11-12T10:01:00.000Z",
    "duration": 60000,
    "config": {
      "vusers": 10,
      "samplingInterval": 2,
      "browser": "chromium",
      "headless": true
    }
  },
  "summary": {
    "totalSamples": 300,
    "validSamples": 295,
    "failedSamples": 5,
    "successRate": 0.983,
    "avgResponseTime": 1245.5,
    "totalResources": 13500,
    "avgResourcesPerPage": 45,
    "totalTransferSize": 614400000
  },
  "samples": [
    {
      "sampleId": 1,
      "timestamp": 1699876543210,
      "workerId": 1,
      "url": "https://example.com",
      "success": true,
      "statusCode": 200,
      
      "pageMetrics": {
        "responseTime": 1245.5,
        "serverResponseTime": 125.3,
        "domContentLoaded": 856.2,
        "loadTime": 1120.8,
        "finishTime": 1245.5,
        "fcp": 450.2,
        "lcp": 980.5,
        "tti": 1856.2,
        "cls": 0.05
      },
      
      "resourceSummary": {
        "totalCount": 45,
        "totalTransferSize": 2048576,
        "totalEncodedSize": 1950000,
        "totalDecodedSize": 5800000,
        "cachedCount": 12,
        "byType": {
          "document": 1,
          "script": 15,
          "css": 5,
          "img": 18,
          "xmlhttprequest": 4,
          "fetch": 2
        }
      },
      
      "resources": [
        {
          "url": "https://example.com/",
          "type": "document",
          "protocol": "h2",
          "startTime": 0,
          "endTime": 125.3,
          "duration": 125.3,
          "timing": {
            "dnsTime": 15.2,
            "tcpTime": 25.8,
            "sslTime": 35.5,
            "waitTime": 45.2,
            "downloadTime": 3.6
          },
          "size": {
            "transferSize": 15234,
            "encodedSize": 15000,
            "decodedSize": 45000
          },
          "cached": false,
          "compression": 0.33
        },
        {
          "url": "https://example.com/static/css/main.css",
          "type": "css",
          "protocol": "h2",
          "startTime": 130.5,
          "endTime": 245.3,
          "duration": 114.8,
          "timing": {
            "dnsTime": 0,
            "tcpTime": 0,
            "sslTime": 0,
            "waitTime": 45.2,
            "downloadTime": 69.6
          },
          "size": {
            "transferSize": 25678,
            "encodedSize": 25000,
            "decodedSize": 85000
          },
          "cached": false,
          "compression": 0.29
        },
        {
          "url": "https://example.com/static/js/app.js",
          "type": "script",
          "protocol": "h2",
          "startTime": 135.2,
          "endTime": 365.8,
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
        },
        {
          "url": "https://cdn.example.com/jquery.min.js",
          "type": "script",
          "protocol": "h2",
          "startTime": 250.5,
          "endTime": 255.2,
          "duration": 4.7,
          "timing": {
            "dnsTime": 0,
            "tcpTime": 0,
            "sslTime": 0,
            "waitTime": 0,
            "downloadTime": 0
          },
          "size": {
            "transferSize": 0,
            "encodedSize": 0,
            "decodedSize": 95000
          },
          "cached": true,
          "compression": 0
        },
        {
          "url": "https://example.com/api/user/profile",
          "type": "xmlhttprequest",
          "protocol": "h2",
          "startTime": 500.2,
          "endTime": 685.5,
          "duration": 185.3,
          "timing": {
            "dnsTime": 0,
            "tcpTime": 0,
            "sslTime": 0,
            "waitTime": 175.2,
            "downloadTime": 10.1
          },
          "size": {
            "transferSize": 2456,
            "encodedSize": 2400,
            "decodedSize": 8500
          },
          "cached": false,
          "compression": 0.28
        },
        {
          "url": "https://example.com/images/logo.png",
          "type": "img",
          "protocol": "h2",
          "startTime": 300.8,
          "endTime": 425.6,
          "duration": 124.8,
          "timing": {
            "dnsTime": 0,
            "tcpTime": 0,
            "sslTime": 0,
            "waitTime": 45.5,
            "downloadTime": 79.3
          },
          "size": {
            "transferSize": 45678,
            "encodedSize": 45000,
            "decodedSize": 45000
          },
          "cached": false,
          "compression": 1.0
        }
      ]
    }
  ]
}
```

---

## 📋 CSV 格式输出

### 页面级 CSV (page_metrics.csv)

```csv
sampleId,timestamp,workerId,url,success,statusCode,responseTime,serverResponseTime,domContentLoaded,loadTime,finishTime,fcp,lcp,tti,cls,resourceCount,totalTransferSize,cachedCount
1,1699876543210,1,https://example.com,true,200,1245.5,125.3,856.2,1120.8,1245.5,450.2,980.5,1856.2,0.05,45,2048576,12
2,1699876545210,1,https://example.com,true,200,1156.8,118.5,802.3,1050.2,1156.8,425.8,920.3,1802.3,0.03,45,2048576,15
3,1699876547210,2,https://example.com,true,200,1298.2,135.8,920.5,1180.6,1298.2,485.6,1050.2,1920.5,0.08,45,2048576,10
```

### 资源级 CSV (resource_details.csv)

```csv
sampleId,timestamp,workerId,pageUrl,resourceUrl,type,protocol,startTime,endTime,duration,dnsTime,tcpTime,sslTime,waitTime,downloadTime,transferSize,encodedSize,decodedSize,cached,compression
1,1699876543210,1,https://example.com,https://example.com/,document,h2,0,125.3,125.3,15.2,25.8,35.5,45.2,3.6,15234,15000,45000,false,0.33
1,1699876543210,1,https://example.com,https://example.com/static/css/main.css,css,h2,130.5,245.3,114.8,0,0,0,45.2,69.6,25678,25000,85000,false,0.29
1,1699876543210,1,https://example.com,https://example.com/static/js/app.js,script,h2,135.2,365.8,230.6,0,0,0,120.5,110.1,125678,120000,350000,false,0.34
1,1699876543210,1,https://example.com,https://cdn.example.com/jquery.min.js,script,h2,250.5,255.2,4.7,0,0,0,0,0,0,0,95000,true,0
1,1699876543210,1,https://example.com,https://example.com/api/user/profile,xmlhttprequest,h2,500.2,685.5,185.3,0,0,0,175.2,10.1,2456,2400,8500,false,0.28
1,1699876543210,1,https://example.com,https://example.com/images/logo.png,img,h2,300.8,425.6,124.8,0,0,0,45.5,79.3,45678,45000,45000,false,1.0
```

---

## 📊 数据分析示例

### 1. 按资源类型统计

```sql
-- 使用 SQLite 分析 CSV 数据
SELECT 
  type,
  COUNT(*) as count,
  AVG(duration) as avg_duration,
  AVG(waitTime) as avg_wait_time,
  SUM(transferSize) as total_size,
  SUM(CASE WHEN cached THEN 1 ELSE 0 END) as cached_count
FROM resource_details
GROUP BY type
ORDER BY total_size DESC;
```

**结果**:
```
type              count  avg_duration  avg_wait_time  total_size  cached_count
script            15     180.5         85.2           1250000     5
img               18     95.3          40.5           820000      8
css               5      110.2         45.8           128000      2
xmlhttprequest    4      165.8         150.2          9800        0
fetch             2      145.5         120.5          5600        0
document          1      125.3         45.2           15234       0
```

### 2. 性能瓶颈分析

```javascript
// 找出加载时间最长的 10 个资源
const slowestResources = resources
  .sort((a, b) => b.duration - a.duration)
  .slice(0, 10)
  .map(r => ({
    url: r.url,
    type: r.type,
    duration: r.duration,
    waitTime: r.waitTime,
    downloadTime: r.downloadTime,
  }));

console.table(slowestResources);
```

**输出**:
```
┌─────┬──────────────────────────────────────┬──────────┬──────────┬──────────┬──────────────┐
│ idx │ url                                  │ type     │ duration │ waitTime │ downloadTime │
├─────┼──────────────────────────────────────┼──────────┼──────────┼──────────┼──────────────┤
│ 0   │ /static/js/app.js                    │ script   │ 230.6    │ 120.5    │ 110.1        │
│ 1   │ /api/user/profile                    │ xhr      │ 185.3    │ 175.2    │ 10.1         │
│ 2   │ /static/js/vendor.js                 │ script   │ 175.8    │ 95.5     │ 80.3         │
│ 3   │ /images/hero.jpg                     │ img      │ 165.2    │ 55.8     │ 109.4        │
│ 4   │ /static/css/main.css                 │ css      │ 114.8    │ 45.2     │ 69.6         │
└─────┴──────────────────────────────────────┴──────────┴──────────┴──────────┴──────────────┘
```

### 3. 缓存效率分析

```javascript
// 计算缓存命中率
const cacheStats = {
  total: resources.length,
  cached: resources.filter(r => r.cached).length,
  notCached: resources.filter(r => !r.cached).length,
  hitRate: resources.filter(r => r.cached).length / resources.length,
  savedBytes: resources
    .filter(r => r.cached)
    .reduce((sum, r) => sum + r.decodedSize, 0),
};

console.log('Cache Statistics:', cacheStats);
```

**输出**:
```json
{
  "total": 45,
  "cached": 12,
  "notCached": 33,
  "hitRate": 0.267,
  "savedBytes": 1140000
}
```

---

## 🔍 实际应用场景

### 场景 1: 性能优化建议

```javascript
// 分析并生成优化建议
function analyzePerformance(resources) {
  const suggestions = [];
  
  // 1. 检查未压缩的资源
  resources.forEach(r => {
    if (r.compression > 0.8 && r.type !== 'img') {
      suggestions.push({
        type: 'compression',
        resource: r.url,
        message: `资源未压缩或压缩率低 (${(r.compression * 100).toFixed(0)}%)`,
        savings: r.decodedSize - r.encodedSize,
      });
    }
  });
  
  // 2. 检查大文件
  resources.forEach(r => {
    if (r.transferSize > 100000) {
      suggestions.push({
        type: 'large-file',
        resource: r.url,
        message: `文件过大 (${(r.transferSize / 1024).toFixed(0)} KB)`,
        size: r.transferSize,
      });
    }
  });
  
  // 3. 检查慢速资源
  resources.forEach(r => {
    if (r.waitTime > 200) {
      suggestions.push({
        type: 'slow-server',
        resource: r.url,
        message: `服务器响应慢 (${r.waitTime.toFixed(0)} ms)`,
        waitTime: r.waitTime,
      });
    }
  });
  
  return suggestions;
}
```

### 场景 2: 与其他工具集成

```javascript
// 导出为 Lighthouse 兼容格式
function exportToLighthouseFormat(samples) {
  return {
    audits: {
      'network-requests': {
        details: {
          items: samples.flatMap(s => s.resources.map(r => ({
            url: r.url,
            resourceType: r.type,
            transferSize: r.transferSize,
            resourceSize: r.decodedSize,
            startTime: r.startTime,
            endTime: r.endTime,
            protocol: r.protocol,
          }))),
        },
      },
    },
  };
}
```

---

## 📈 可视化示例

### 1. 瀑布图数据

```javascript
// 生成瀑布图所需的数据
const waterfallData = resources.map(r => ({
  name: r.url.split('/').pop(),
  type: r.type,
  start: r.startTime,
  dns: r.timing.dnsTime,
  tcp: r.timing.tcpTime,
  ssl: r.timing.sslTime,
  wait: r.timing.waitTime,
  download: r.timing.downloadTime,
  total: r.duration,
}));
```

### 2. 饼图数据 (按类型分组)

```javascript
const pieData = Object.entries(
  resources.reduce((acc, r) => {
    acc[r.type] = (acc[r.type] || 0) + r.transferSize;
    return acc;
  }, {})
).map(([type, size]) => ({
  name: type,
  value: size,
}));
```

---

**文档版本**: V1.0  
**创建日期**: 2025-11-12  
**相关文档**: `RESOURCE_DETAILS_FEASIBILITY.md`

