/*并发数变化图表组件*/

import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import type { RealtimeData } from '../../types/metrics';

interface ConcurrentChartProps {
  data: RealtimeData[];
}

export function ConcurrentChart({ data }: ConcurrentChartProps) {
  const chartData = data.map((item) => ({
    time: item.elapsed.toFixed(0),
    currentVU: item.concurrentMetrics.currentVU,
    activeConnections: item.concurrentMetrics.activeConnections
  }));

  return (
    <div className="bg-white p-4 rounded-lg shadow-sm">
      <h3 className="text-lg font-semibold mb-4">并发数变化</h3>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="time"
            label={{ value: '时间 (秒)', position: 'insideBottom', offset: -5 }}
          />
          <YAxis label={{ value: '用户数', angle: -90, position: 'insideLeft' }} />
          <Tooltip
            formatter={(value: number) => [`${value}`, '']}
            labelFormatter={(label) => `时间: ${label}s`}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="currentVU"
            stroke="#3b82f6"
            name="当前 VU"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="activeConnections"
            stroke="#10b981"
            name="活跃连接"
            dot={false}
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
