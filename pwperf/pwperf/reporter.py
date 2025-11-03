"""报告生成器"""
import json
import os
from datetime import datetime
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class HTMLReporter:
    """HTML 报告生成器"""

    def __init__(self, template_dir: str):
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def generate(self, result: Dict[str, Any], output_path: str) -> None:
        """生成 HTML 报告

        Args:
            result: 测试结果
            output_path: 输出文件路径
        """
        template = self.env.get_template('report.html')

        # 生成图表数据
        charts = self._generate_charts(result['samples'])

        # 渲染 HTML
        html = template.render(
            result=result,
            charts=charts,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            format_metric_name=StatsCalculator.format_metric_name
        )

        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

    def _generate_charts(self, samples: list) -> str:
        """生成图表的 HTML

        Args:
            samples: 样本数据

        Returns:
            图表的 HTML 字符串
        """
        if not samples:
            return ""

        # 为了性能，对数据进行抽样（最多保留 500 个点）
        step = max(1, len(samples) // 500)
        samples_subset = samples[::step]

        # 提取数据
        timestamps = [(s['timestamp'] - samples[0]['timestamp']) / 1000 for s in samples_subset]  # 转换为秒
        fcp_values = [s.get('fcp', 0) for s in samples_subset]
        lcp_values = [s.get('lcp', 0) for s in samples_subset]
        tti_values = [s.get('tti', 0) for s in samples_subset]
        dcl_values = [s.get('domContentLoaded', 0) for s in samples_subset]
        load_values = [s.get('load', 0) for s in samples_subset]

        # 创建子图
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=(
                '首次内容绘制 (FCP)', '最大内容绘制 (LCP)',
                '可交互时间 (TTI)', 'DOM 内容加载 (DCL)',
                '页面加载 (Load)', 'JS 堆内存'
            ),
            vertical_spacing=0.08,
            specs=[[{}, {}], [{}, {}], [{"colspan": 2}, None]]
        )

        # 添加曲线
        fig.add_trace(go.Scatter(x=timestamps, y=fcp_values, name='FCP', line=dict(color='#1f77b4')), row=1, col=1)
        fig.add_trace(go.Scatter(x=timestamps, y=lcp_values, name='LCP', line=dict(color='#ff7f0e')), row=1, col=2)
        fig.add_trace(go.Scatter(x=timestamps, y=tti_values, name='TTI', line=dict(color='#2ca02c')), row=2, col=1)
        fig.add_trace(go.Scatter(x=timestamps, y=dcl_values, name='DCL', line=dict(color='#d62728')), row=2, col=2)
        fig.add_trace(go.Scatter(x=timestamps, y=load_values, name='Load', line=dict(color='#9467bd')), row=2, col=2)

        # 更新布局
        fig.update_layout(
            height=900,
            showlegend=False,
            title_text="性能指标趋势图",
            title_x=0.5,
            font=dict(size=12)
        )

        # 更新 x 轴标签
        for i in range(1, 4):
            for j in range(1, 3):
                fig.update_xaxes(title_text="时间 (秒)", row=i, col=j)

        # 更新 y 轴标签
        fig.update_yaxes(title_text="时间 (ms)", row=1, col=1)
        fig.update_yaxes(title_text="时间 (ms)", row=1, col=2)
        fig.update_yaxes(title_text="时间 (ms)", row=2, col=1)
        fig.update_yaxes(title_text="时间 (ms)", row=2, col=2)
        fig.update_yaxes(title_text="时间 (ms)", row=2, col=2)

        # 生成 HTML
        return fig.to_html(
            full_html=False,
            div_id="performance-charts"
        )


class JSONReporter:
    """JSON 报告生成器"""

    @staticmethod
    def generate(result: Dict[str, Any], output_path: str) -> None:
        """生成 JSON 报告

        Args:
            result: 测试结果
            output_path: 输出文件路径
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)


class PDFReporter:
    """PDF 报告生成器"""

    @staticmethod
    def generate(html_path: str, pdf_path: str) -> None:
        """将 HTML 报告转换为 PDF

        Args:
            html_path: HTML 文件路径
            pdf_path: 输出 PDF 路径
        """
        try:
            from weasyprint import HTML, CSS
            HTML(filename=html_path).write_pdf(pdf_path)
        except ImportError:
            raise ImportError("需要安装 weasyprint: pip install weasyprint")


# 为了在 HTMLReporter 中使用，需要导入 StatsCalculator
from .stats import StatsCalculator
