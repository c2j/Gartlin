# Pwperf Docker 使用指南

本文档说明如何使用 Docker 运行 Pwperf 性能测试工具。

## 📋 目录

- [Dockerfile 构建](#dockerfile-构建)
- [使用 Docker 运行](#使用-docker-运行)
- [使用 Docker Compose 运行](#使用-docker-compose-运行)
- [示例](#示例)
- [注意事项](#注意事项)

---

## 🐳 Dockerfile 构建

### 构建镜像

```bash
docker build -t pwperf:latest .
```

这将创建一个包含完整运行环境的 Docker 镜像，包括：
- Python 3.12
- Playwright 1.55.0
- Chromium、Firefox、WebKit 浏览器
- 所有必要的系统依赖

### 镜像大小

最终镜像大小约为 **1.5-2 GB**，包含所有浏览器和依赖。

---

## 🚀 使用 Docker 运行

### 基础用法

```bash
# 运行默认测试（见 docker-compose.yml 中的 command 配置）
docker run --rm pwperf:latest

# 指定参数
docker run --rm pwperf:latest -u 10 -d 300 --url https://example.com

# 挂载卷保存报告
docker run --rm -v $(pwd)/reports:/app/reports pwperf:latest \
  -u 10 -d 300 --url https://example.com --output=html
```

### 常用参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `-u` | 虚拟用户数 | `-u 20` |
| `-d` | 测试时长（秒） | `-d 300` |
| `--url` | 测试 URL | `--url https://example.com` |
| `--output` | 输出格式 | `--output=html` |
| `-v` | 挂载卷 | `-v $(pwd)/reports:/app/reports` |
| `--rm` | 容器退出后自动删除 | `--rm` |

### 完整示例

```bash
# 运行 10 个用户，持续 5 分钟测试
docker run --rm \
  -v $(pwd)/reports:/app/reports \
  pwperf:latest \
  -u 10 \
  -d 300 \
  --url https://example.com \
  --output=html \
  --output-file=/app/reports/report.html
```

---

## 🎭 使用 Docker Compose 运行

### 基础命令

```bash
# 运行默认测试（来自 docker-compose.yml）
docker-compose run pwperf

# 运行快速测试
docker-compose run pwperf-quick

# 运行压测
docker-compose run pwperf-stress

# 指定自定义参数（覆盖 docker-compose.yml 中的 command）
docker-compose run --rm pwperf -u 5 -d 60 --url https://example.com --verbose
```

### 创建 reports 目录

```bash
mkdir -p reports test-results
```

---

## 📝 示例

### 示例 1：快速性能检查

```bash
# 使用 Docker Compose
docker-compose run --rm pwperf-quick
```

### 示例 2：生成 HTML 报告

```bash
docker run --rm \
  -v $(pwd)/reports:/app/reports \
  pwperf:latest \
  -u 10 \
  -d 120 \
  --url https://example.com \
  --output=html \
  --output-file=/app/reports/performance_report.html
```

### 示例 3：JSON 格式输出

```bash
docker run --rm \
  -v $(pwd)/reports:/app/reports \
  pwperf:latest \
  -u 20 \
  -d 300 \
  --url https://example.com \
  --output=json \
  --output-file=/app/reports/metrics.json
```

### 示例 4：压测

```bash
docker run --rm \
  -v $(pwd)/reports:/app/reports \
  pwperf:latest \
  -u 50 \
  -d 600 \
  --url https://example.com \
  --output=html
```

### 示例 5：多 URL 测试

```bash
# 测试生产环境
docker run --rm pwperf:latest \
  -u 10 -d 300 --url https://prod.example.com

# 测试预发环境
docker run --rm pwperf:latest \
  -u 10 -d 300 --url https://staging.example.com
```

---

## ⚙️ 高级配置

### 资源限制

在 `docker-compose.yml` 中调整资源限制：

```yaml
deploy:
  resources:
    limits:
      cpus: '8'      # 限制 CPU
      memory: 8G     # 限制内存
    reservations:
      cpus: '2'
      memory: 2G
```

### 环境变量

```bash
# 设置 Python 环境变量
docker run --rm \
  -e PYTHONUNBUFFERED=1 \
  pwperf:latest -u 10 -d 300 --url https://example.com
```

### 网络模式

如果需要访问本地网络服务：

```bash
docker run --rm --network host pwperf:latest \
  -u 10 -d 300 --url http://localhost:8080
```

---

## 🔍 故障排除

### 问题 1：权限错误

**错误：** `Permission denied`

**解决：**

```bash
# 方法 1：使用 --user 参数
docker run --rm --user $(id -u):$(id -g) pwperf:latest ...

# 方法 2：修改目录权限
chmod 777 reports
```

### 问题 2：内存不足

**错误：** `Container killed`

**解决：**

```bash
# 增加内存限制
docker run --rm -m 8G pwperf:latest -u 50 -d 600 --url https://example.com
```

### 问题 3：网络超时

**错误：** `Timeout error`

**解决：**

```bash
# 增加超时时间
docker run --rm pwperf:latest -u 10 -d 300 --url https://example.com --verbose
```

### 问题 4：浏览器启动失败

**错误：** `Browser closed`

**解决：**

```bash
# 使用 --no-sandbox 参数（仅在 Docker 中安全）
docker run --rm pwperf:latest -u 10 -d 300 --url https://example.com
```

---

## 📊 性能建议

### VU 数量与资源

| VU 数 | 建议内存 | 建议 CPU |
|-------|----------|----------|
| 1-10 | 2 GB | 2 核 |
| 10-30 | 4 GB | 4 核 |
| 30-50 | 8 GB | 8 核 |
| 50+ | 16 GB+ | 16 核+ |

### 容器资源配置

```yaml
services:
  pwperf:
    deploy:
      resources:
        limits:
          cpus: '8'
          memory: 8G
```

---

## 🎯 最佳实践

1. **使用 `--rm`** - 容器退出后自动删除，避免堆积
2. **挂载卷** - 将报告保存到宿主机
3. **限制资源** - 防止容器占用过多系统资源
4. **使用 Docker Compose** - 便于管理配置
5. **设置超时** - 生产环境建议设置合理的超时时间
6. **监控资源** - 使用 `docker stats` 监控容器资源使用

```bash
# 监控运行中的容器
docker stats

# 查看容器日志
docker logs <container_id>
```

---

## 📚 相关文档

- [Docker 官方文档](https://docs.docker.com/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
- [Playwright Docker 指南](https://playwright.dev/python/docs/docker)
- [Pwperf README](README.md)

---

## ❓ FAQ

**Q: 镜像很大（2GB）？**

A: 是的，镜像包含完整浏览器和系统依赖。可考虑使用多阶段构建优化镜像大小。

**Q: 可以在 CI/CD 中使用吗？**

A: 可以！在 GitHub Actions、GitLab CI、Jenkins 中都可以使用。

**Q: 支持非 Linux 平台吗？**

A: 支持，Docker 提供了跨平台支持。

**Q: 可以使用自己的浏览器吗？**

A: 可以修改 Dockerfile，不安装默认浏览器，自行安装。

---

**祝您使用愉快！** 🎉
