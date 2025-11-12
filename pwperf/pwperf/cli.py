"""CLI 命令行入口"""
import click
import sys
import os
from .runner import PerformanceRunner


@click.command()
@click.option(
    '-u', '--vusers',
    type=int,
    default=1,
    help='虚拟用户数 (1-50)'
)
@click.option(
    '-d', '--duration',
    type=int,
    required=True,
    help='测试时长（秒）'
)
@click.option(
    '--url',
    required=True,
    help='测试页面URL'
)
@click.option(
    '-i', '--sampling-interval',
    type=int,
    default=2,
    help='采样间隔（秒，默认2）'
)
@click.option(
    '-t', '--timeout',
    type=int,
    default=30,
    help='页面加载超时时间（秒，默认30）'
)
@click.option(
    '--headless/--no-headless',
    default=True,
    help='无头模式运行（默认True）'
)
@click.option(
    '--output',
    type=click.Choice(['html', 'json', 'pdf']),
    default='html',
    help='输出格式'
)
@click.option(
    '-o', '--output-file',
    type=str,
    default=None,
    help='输出文件路径（可选）'
)
@click.option(
    '--trace',
    is_flag=True,
    help='启用 trace 模式'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='详细日志输出'
)
@click.option(
    '--no-tui',
    is_flag=True,
    help='禁用 TUI 实时显示'
)
@click.option(
    '--fps',
    type=int,
    default=16,
    help='TUI 渲染帧率（默认 16）'
)
@click.option(
    '--disable-color',
    is_flag=True,
    help='禁用颜色输出'
)
def cli(vusers, duration, url, sampling_interval, timeout, headless, output, output_file, trace, verbose, no_tui, fps, disable_color):
    """Playwright 前端性能测试工具

    示例:
        pwperf run -u 10 -d 60 --url https://example.com
        pwperf run -u 20 -d 300 --url https://example.com -o report.html
        pwperf run -u 5 -d 120 --url https://example.com --output=json -o metrics.json
    """
    # 参数验证
    if not (1 <= vusers <= 50):
        click.echo("错误: VU 数量必须在 1-50 之间", err=True)
        sys.exit(1)

    if not (30 <= duration <= 3600):
        click.echo("错误: 测试时长必须在 30-3600 秒之间", err=True)
        sys.exit(1)

    if not (1 <= sampling_interval <= 60):
        click.echo("错误: 采样间隔必须在 1-60 秒之间", err=True)
        sys.exit(1)

    if not (5 <= timeout <= 120):
        click.echo("错误: 超时时间必须在 5-120 秒之间", err=True)
        sys.exit(1)

    if not url.startswith(('http://', 'https://')):
        click.echo("错误: URL 必须以 http:// 或 https:// 开头", err=True)
        sys.exit(1)

    # 确定输出文件路径
    if output_file is None:
        if output == 'html':
            output_file = 'report.html'
        elif output == 'json':
            output_file = 'metrics.json'
        elif output == 'pdf':
            output_file = 'report.pdf'

    # 检测是否启用 TUI
    enable_tui = not no_tui and sys.stdout.isatty() and not verbose

    # 显示配置信息
    if not enable_tui:
        click.echo("\n" + "=" * 60)
        click.secho("Pwperf 性能测试启动", fg='green')
        click.echo("=" * 60)
        click.echo(f"URL: {url}")
        click.echo(f"虚拟用户: {vusers}")
        click.echo(f"测试时长: {duration} 秒")
        click.echo(f"采样间隔: {sampling_interval} 秒")
        click.echo(f"超时时间: {timeout} 秒")
        click.echo(f"输出格式: {output}")
        click.echo(f"输出文件: {output_file}")
        click.echo(f"无头模式: {headless}")
        click.echo("=" * 60 + "\n")

    try:
        # 执行测试
        runner = PerformanceRunner(
            url=url,
            vusers=vusers,
            duration=duration,
            sampling_interval=sampling_interval,
            timeout=timeout,
            headless=headless,
            trace_enabled=trace,
            verbose=verbose,
            enable_tui=enable_tui,
            tui_fps=fps,
            disable_color=disable_color
        )

        result = runner.run()

        # 生成报告
        from .reporter import HTMLReporter, JSONReporter, PDFReporter

        if output == 'html':
            reporter = HTMLReporter(template_dir=os.path.join(os.path.dirname(__file__), 'templates'))
            reporter.generate(result, output_file)
            click.secho(f"\n✓ HTML 报告已生成: {output_file}", fg='green')
        elif output == 'json':
            JSONReporter.generate(result, output_file)
            click.secho(f"\n✓ JSON 报告已生成: {output_file}", fg='green')
        elif output == 'pdf':
            # 先生成 HTML，再转换为 PDF
            temp_html = output_file.replace('.pdf', '.html')
            reporter = HTMLReporter(template_dir=os.path.join(os.path.dirname(__file__), 'templates'))
            reporter.generate(result, temp_html)
            PDFReporter.generate(temp_html, output_file)
            os.remove(temp_html)  # 删除临时 HTML 文件
            click.secho(f"\n✓ PDF 报告已生成: {output_file}", fg='green')

        # 显示结果摘要
        click.echo("\n" + "=" * 60)
        click.secho("测试结果摘要", fg='green')
        click.echo("=" * 60)
        click.echo(f"总采样数: {result['summary']['total_samples']}")
        click.echo(f"  - 完全成功: {result['summary']['valid_samples']} ({result['summary']['success_rate']:.2%})")

        # 显示部分成功和失败的样本
        if result['summary']['partial_samples'] > 0:
            click.secho(f"  - 部分成功: {result['summary']['partial_samples']} ({result['summary']['partial_success_rate']:.2%})", fg='yellow')

        if result['summary']['failed_samples'] > 0:
            click.secho(f"  - 完全失败: {result['summary']['failed_samples']} ({result['summary']['failure_rate']:.2%})", fg='red')

        if result['summary']['reload_timeout_samples'] > 0:
            click.secho(f"  - Reload 超时: {result['summary']['reload_timeout_samples']}", fg='yellow')

        for metric_name, stats in result['metrics'].items():
            click.echo(f"\n{metric_name}:")
            click.echo(f"  P50: {stats['p50']:.2f} ms")
            click.echo(f"  P90: {stats['p90']:.2f} ms")
            click.echo(f"  P95: {stats['p95']:.2f} ms")
            click.echo(f"  平均: {stats['mean']:.2f} ms")

        # 阈值检查
        if result.get('threshold_alerts'):
            click.secho("\n" + "!" * 60, fg='red')
            click.secho("⚠  阈值告警:", fg='red')
            for alert in result['threshold_alerts']:
                click.secho(f"  - {alert}", fg='red')
            click.secho("!" * 60, fg='red')
            click.secho("\n测试未通过阈值检查 (退出码 2)", fg='red')
            sys.exit(2)

        click.echo("\n" + "=" * 60)
        click.secho("✓ 测试完成", fg='green')
        click.echo("=" * 60 + "\n")

    except Exception as e:
        click.secho(f"\n错误: {str(e)}", fg='red', err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    cli()
