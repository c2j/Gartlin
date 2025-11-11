/*响应时间变化图表组件*/

import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import type { RealtimeData } from '../../types/metrics';

interface ResponseTimeChartProps {
  data: RealtimeData[];
}

export function ResponseTimeChart({ data }: ResponseTimeChartProps) {
  const chartData = data.map((item) => ({
    time: item.elapsed.toFixed(0),
    p50: item.responseTimeMetrics.p50,
    p90: item.responseTimeMetrics.p90,
    p95: item.responseTimeMetrics.p95,
    avg: item.responseTimeMetrics.avg
  }));

  return (
    <div className="bg-white p-4 rounded-lg shadow-sm">
      <h3 className="text-lg font-semibold mb-4">响应时间变化</h3>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="time"
            label={{ value: '时间 (秒)', position: 'insideBottom', offset: -5 }}
          />
          <YAxis label={{ value: '时间 (ms)', angle: -90, position: 'insideLeft' }} />
          <Tooltip
            formatter={(value: number) => [`${value.toFixed(2)} ms`, '']}
            labelFormatter={(label) => `时间: ${label}s`}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="p50"
            stroke="#10b981"
            name="P50"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="p90"
            stroke="#3b82f6"
            name="P90"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="p95"
            stroke="#f59e0b"
            name="P95"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="avg"
            stroke="#6366f1"
            name="平均"
            dot={false}
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
