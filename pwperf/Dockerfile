# 使用官方 Playwright Python 镜像作为基础镜像
# 该镜像已预装 Python 和所有必要的系统依赖
FROM mcr.microsoft.com/playwright/python:v1.55.0-jammy

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# 先复制依赖文件
COPY requirements.txt pyproject.toml ./

# 安装项目依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目源代码
COPY . .

# 安装项目本身（可编辑模式）
RUN pip install -e .

# 安装 Playwright 浏览器（Chromium、Firefox、WebKit）
# 使用 playwright install 命令安装所有浏览器
RUN playwright install chromium --with-deps
RUN playwright install firefox --with-deps
RUN playwright install webkit --with-deps

# 创建非 root 用户（安全最佳实践）
RUN groupadd -r pwperf && useradd -r -g pwperf pwperf
RUN chown -R pwperf:pwperf /app
USER pwperf

# 设置入口点
ENTRYPOINT ["pwperf"]

# 默认命令显示帮助
CMD ["--help"]
