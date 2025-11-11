import React, { useState, useEffect } from 'react';
import { History, Clock, CheckCircle, XCircle, PlayCircle, BarChart3, Table, Download } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts';

interface TestRecord {
  id: string;
  name: string;
  url: string;
  vusers: number;
  duration: number;
  status: 'running' | 'completed' | 'stopped';
  start_time: string;
  end_time: string | null;
  summary: any;
}

interface TestHistoryProps {
  onBack: () => void;
}

export function TestHistory({ onBack }: TestHistoryProps) {
  const [tests, setTests] = useState<TestRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'table' | 'chart'>('table');

  useEffect(() => {
    fetchTestHistory();
  }, []);

  const fetchTestHistory = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/api/tests/history');
      const data = await response.json();
      if (data.success) {
        setTests(data.data);
      } else {
        setError('获取测试历史失败');
      }
    } catch (err) {
      setError('网络错误');
      console.error('Failed to fetch test history:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'stopped':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'running':
        return <PlayCircle className="w-5 h-5 text-blue-500" />;
      default:
        return <Clock className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return '已完成';
      case 'stopped':
        return '已停止';
      case 'running':
        return '运行中';
      default:
        return '未知';
    }
  };

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return mins > 0 ? `${mins}分${secs}秒` : `${secs}秒`;
  };

  // 准备图表数据
  const getChartData = () => {
    return tests.map((test, index) => ({
      name: test.name?.substring(0, 10) || `Test-${index + 1}`,
      vusers: test.vusers,
      avgResponseTime: test.summary?.avg_response_time || 0,
      successRate: test.summary?.success_rate || 0,
      tps: test.summary?.tps || 0
    }));
  };

  // 导出数据
  const exportData = () => {
    const dataToExport = tests.map((test) => ({
      '测试ID': test.id,
      '测试名称': test.name || '未命名测试',
      '测试地址': test.url,
      '并发用户数': test.vusers,
      '持续时间(秒)': test.duration,
      '状态': getStatusText(test.status),
      '开始时间': new Date(test.start_time).toLocaleString('zh-CN'),
      '结束时间': test.end_time ? new Date(test.end_time).toLocaleString('zh-CN') : 'N/A',
      '总请求数': test.summary?.total_requests || 0,
      '成功请求数': test.summary?.successful_requests || 0,
      '失败请求数': test.summary?.failed_requests || 0,
      '成功率(%)': test.summary?.success_rate || 0,
      '平均响应时间(ms)': test.summary?.avg_response_time || 0,
      'P50响应时间(ms)': test.summary?.p50_response_time || 0,
      'P90响应时间(ms)': test.summary?.p90_response_time || 0,
      'P95响应时间(ms)': test.summary?.p95_response_time || 0,
      'P99响应时间(ms)': test.summary?.p99_response_time || 0,
      'TPS': test.summary?.tps || 0
    }));

    // 导出为 CSV
    const csvHeaders = Object.keys(dataToExport[0] || {});
    const csvRows = [
      csvHeaders.join(','),
      ...dataToExport.map((row) =>
        csvHeaders.map((header) => `"${row[header as keyof typeof row]}"`).join(',')
      )
    ];
    const csvContent = csvRows.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `test-history-${new Date().toISOString().split('T')[0]}.csv`;
    link.click();

    // 同时导出 JSON 格式
    const jsonContent = JSON.stringify(dataToExport, null, 2);
    const jsonBlob = new Blob([jsonContent], { type: 'application/json' });
    const jsonLink = document.createElement('a');
    jsonLink.href = URL.createObjectURL(jsonBlob);
    jsonLink.download = `test-history-${new Date().toISOString().split('T')[0]}.json`;
    jsonLink.click();
  };

  // 查看测试详情
  const viewTestDetails = (test: TestRecord) => {
    // 创建详情窗口
    const detailWindow = window.open('', '_blank', 'width=800,height=600,scrollbars=yes');
    if (!detailWindow) return;

    const summary = test.summary || {};
    const html = `
      <!DOCTYPE html>
      <html lang="zh-CN">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>测试详情 - ${test.name || test.id}</title>
        <style>
          body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
          }
          .container {
            max-width: 1000px;
            margin: 0 auto;
          }
          .header {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
          }
          .header h1 {
            margin: 0 0 10px 0;
            font-size: 24px;
          }
          .meta {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin-top: 15px;
          }
          .meta-item {
            display: flex;
            flex-direction: column;
          }
          .meta-label {
            font-size: 12px;
            color: #666;
            margin-bottom: 4px;
          }
          .meta-value {
            font-size: 14px;
            font-weight: 500;
            color: #333;
          }
          .section {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
          }
          .section h2 {
            margin: 0 0 15px 0;
            font-size: 18px;
            border-bottom: 2px solid #3b82f6;
            padding-bottom: 8px;
          }
          .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
          }
          .metric-card {
            padding: 12px;
            background: #f8f9fa;
            border-radius: 6px;
            border-left: 4px solid #3b82f6;
          }
          .metric-label {
            font-size: 12px;
            color: #666;
            margin-bottom: 4px;
          }
          .metric-value {
            font-size: 20px;
            font-weight: 600;
            color: #333;
          }
          .metric-unit {
            font-size: 14px;
            color: #999;
            margin-left: 4px;
          }
          table {
            width: 100%;
            border-collapse: collapse;
          }
          th, td {
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #e5e7eb;
          }
          th {
            background: #f3f4f6;
            font-weight: 600;
            color: #374151;
          }
          .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 500;
          }
          .status-completed {
            background: #d1fae5;
            color: #065f46;
          }
          .status-running {
            background: #dbeafe;
            color: #1e40af;
          }
          .status-stopped {
            background: #fee2e2;
            color: #991b1b;
          }
          .close-btn {
            position: fixed;
            top: 20px;
            right: 20px;
            background: #3b82f6;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
          }
          .close-btn:hover {
            background: #2563eb;
          }
          @media print {
            .close-btn {
              display: none;
            }
            body {
              background: white;
            }
          }
        </style>
      </head>
      <body>
        <button class="close-btn" onclick="window.close()">关闭</button>
        <div class="container">
          <div class="header">
            <h1>${test.name || '未命名测试'}</h1>
            <div class="status-badge status-${test.status}">
              ${getStatusText(test.status)}
            </div>
            <div class="meta">
              <div class="meta-item">
                <div class="meta-label">测试ID</div>
                <div class="meta-value">${test.id}</div>
              </div>
              <div class="meta-item">
                <div class="meta-label">测试地址</div>
                <div class="meta-value">${test.url}</div>
              </div>
              <div class="meta-item">
                <div class="meta-label">并发用户数</div>
                <div class="meta-value">${test.vusers} VUs</div>
              </div>
              <div class="meta-item">
                <div class="meta-label">持续时间</div>
                <div class="meta-value">${formatDuration(test.duration)}</div>
              </div>
              <div class="meta-item">
                <div class="meta-label">开始时间</div>
                <div class="meta-value">${new Date(test.start_time).toLocaleString('zh-CN')}</div>
              </div>
              <div class="meta-item">
                <div class="meta-label">结束时间</div>
                <div class="meta-value">${test.end_time ? new Date(test.end_time).toLocaleString('zh-CN') : 'N/A'}</div>
              </div>
            </div>
          </div>

          <div class="section">
            <h2>📊 请求统计</h2>
            <div class="metrics-grid">
              <div class="metric-card">
                <div class="metric-label">总请求数</div>
                <div class="metric-value">${summary.total_requests || 0}<span class="metric-unit">次</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">成功请求数</div>
                <div class="metric-value">${summary.successful_requests || 0}<span class="metric-unit">次</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">失败请求数</div>
                <div class="metric-value">${summary.failed_requests || 0}<span class="metric-unit">次</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">成功率</div>
                <div class="metric-value">${summary.success_rate || 0}<span class="metric-unit">%</span></div>
              </div>
            </div>
          </div>

          <div class="section">
            <h2>⏱️ 响应时间</h2>
            <div class="metrics-grid">
              <div class="metric-card">
                <div class="metric-label">平均响应时间</div>
                <div class="metric-value">${summary.avg_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">最小响应时间</div>
                <div class="metric-value">${summary.min_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">最大响应时间</div>
                <div class="metric-value">${summary.max_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">P50 响应时间</div>
                <div class="metric-value">${summary.p50_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">P90 响应时间</div>
                <div class="metric-value">${summary.p90_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">P95 响应时间</div>
                <div class="metric-value">${summary.p95_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">P99 响应时间</div>
                <div class="metric-value">${summary.p99_response_time || 0}<span class="metric-unit">ms</span></div>
              </div>
            </div>
          </div>

          <div class="section">
            <h2>🚀 吞吐量</h2>
            <div class="metrics-grid">
              <div class="metric-card">
                <div class="metric-label">TPS (每秒事务数)</div>
                <div class="metric-value">${summary.tps || 0}<span class="metric-unit">次/秒</span></div>
              </div>
              <div class="metric-card">
                <div class="metric-label">错误率</div>
                <div class="metric-value">${summary.errors_per_sec || 0}<span class="metric-unit">次/秒</span></div>
              </div>
            </div>
          </div>
        </div>
      </body>
      </html>
    `;

    detailWindow.document.write(html);
    detailWindow.document.close();
  };

  // 下载测试详情
  const downloadTestDetails = async (testId: string) => {
    try {
      // 提示用户选择格式
      const format = window.prompt('请选择下载格式 (csv/json):', 'csv');
      if (!format) return;

      const validFormats = ['csv', 'json'];
      if (!validFormats.includes(format.toLowerCase())) {
        alert('无效的格式，请输入 csv 或 json');
        return;
      }

      // 发送下载请求
      const response = await fetch(`http://localhost:8000/api/tests/${testId}/download?format=${format}`);

      if (!response.ok) {
        throw new Error('下载失败');
      }

      // 获取blob数据
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${testId}-details.${format.toLowerCase()}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

      console.log(`✅ 成功下载 ${testId} 的详细数据 (${format.toUpperCase()})`);
    } catch (error) {
      console.error('下载失败:', error);
      alert('下载失败，请稍后重试');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 p-6">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center mb-6">
            <button
              onClick={onBack}
              className="mr-4 text-blue-600 hover:text-blue-700"
            >
              ← 返回
            </button>
            <h1 className="text-2xl font-bold text-gray-900">测试历史</h1>
          </div>
          <div className="text-center py-12">
            <div className="text-gray-500">加载中...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-100 p-6">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center mb-6">
            <button
              onClick={onBack}
              className="mr-4 text-blue-600 hover:text-blue-700"
            >
              ← 返回
            </button>
            <h1 className="text-2xl font-bold text-gray-900">测试历史</h1>
          </div>
          <div className="text-center py-12">
            <div className="text-red-500">{error}</div>
            <button
              onClick={fetchTestHistory}
              className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              重试
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center mb-6">
          <button
            onClick={onBack}
            className="mr-4 text-blue-600 hover:text-blue-700 transition-colors"
          >
            ← 返回
          </button>
          <History className="w-6 h-6 text-blue-600 mr-2" />
          <h1 className="text-2xl font-bold text-gray-900">测试历史</h1>
        </div>

        {tests.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm border p-12 text-center">
            <History className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <div className="text-gray-500 text-lg mb-2">暂无测试记录</div>
            <div className="text-gray-400">开始您的第一次性能测试吧！</div>
          </div>
        ) : (
          <>
            {/* View Mode Toggle */}
            <div className="bg-white rounded-lg shadow-sm border p-4 mb-6">
              <div className="flex items-center justify-between">
                <div className="flex space-x-2">
                  <button
                    onClick={() => setViewMode('table')}
                    className={`flex items-center px-4 py-2 rounded-lg transition-colors ${
                      viewMode === 'table'
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    <Table className="w-4 h-4 mr-2" />
                    表格视图
                  </button>
                  <button
                    onClick={() => setViewMode('chart')}
                    className={`flex items-center px-4 py-2 rounded-lg transition-colors ${
                      viewMode === 'chart'
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    <BarChart3 className="w-4 h-4 mr-2" />
                    图表视图
                  </button>
                </div>
                <button
                  onClick={() => exportData()}
                  className="flex items-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                >
                  <Download className="w-4 h-4 mr-2" />
                  导出数据
                </button>
              </div>
            </div>

            {/* Table View */}
            {viewMode === 'table' && (
              <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        状态
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        测试名称
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        测试地址
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        并发数
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        持续时间
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        开始时间
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        操作
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {tests.map((test) => (
                      <tr key={test.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            {getStatusIcon(test.status)}
                            <span className="ml-2 text-sm text-gray-900">
                              {getStatusText(test.status)}
                            </span>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-medium text-gray-900">
                            {test.name || '未命名测试'}
                          </div>
                          <div className="text-sm text-gray-500">{test.id}</div>
                        </td>
                        <td className="px-6 py-4">
                          <div className="text-sm text-gray-900 max-w-xs truncate">
                            {test.url}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm text-gray-900">{test.vusers} VUs</div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm text-gray-900">
                            {formatDuration(test.duration)}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm text-gray-900">
                            {new Date(test.start_time).toLocaleString('zh-CN')}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm">
                          {test.status === 'completed' && (
                            <div className="flex space-x-3">
                              <button
                                onClick={() => viewTestDetails(test)}
                                className="text-blue-600 hover:text-blue-700"
                              >
                                查看详情
                              </button>
                              <button
                                onClick={() => downloadTestDetails(test.id)}
                                className="text-green-600 hover:text-green-700"
                              >
                                下载详情
                              </button>
                            </div>
                          )}
                          {test.status === 'running' && (
                            <span className="text-blue-600">进行中</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Chart View */}
            {viewMode === 'chart' && (
              <div className="space-y-6">
                {/* Performance Overview Chart */}
                <div className="bg-white rounded-lg shadow-sm border p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">性能概览</h3>
                  <div className="h-80">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={getChartData()}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Bar dataKey="vusers" fill="#3b82f6" name="并发用户数" />
                        <Bar dataKey="avgResponseTime" fill="#10b981" name="平均响应时间(ms)" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Success Rate Chart */}
                <div className="bg-white rounded-lg shadow-sm border p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">成功率趋势</h3>
                  <div className="h-80">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={getChartData()}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Line
                          type="monotone"
                          dataKey="successRate"
                          stroke="#10b981"
                          name="成功率(%)"
                          strokeWidth={2}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Summary Stats */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="bg-white rounded-lg shadow-sm border p-6">
                    <div className="text-sm font-medium text-gray-500 mb-2">总测试次数</div>
                    <div className="text-3xl font-bold text-gray-900">{tests.length}</div>
                  </div>
                  <div className="bg-white rounded-lg shadow-sm border p-6">
                    <div className="text-sm font-medium text-gray-500 mb-2">平均并发数</div>
                    <div className="text-3xl font-bold text-gray-900">
                      {Math.round(tests.reduce((sum, t) => sum + t.vusers, 0) / tests.length)}
                    </div>
                  </div>
                  <div className="bg-white rounded-lg shadow-sm border p-6">
                    <div className="text-sm font-medium text-gray-500 mb-2">平均成功率</div>
                    <div className="text-3xl font-bold text-gray-900">
                      {Math.round(
                        tests.reduce((sum, t) => sum + (t.summary?.success_rate || 0), 0) / tests.length
                      )}%
                    </div>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
