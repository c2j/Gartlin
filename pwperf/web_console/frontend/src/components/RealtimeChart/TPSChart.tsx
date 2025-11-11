/*TPS 变化图表组件*/

import React from 'react';
import { AreaChart, Area, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import type { RealtimeData } from '../../types/metrics';

interface TPSChartProps {
  data: RealtimeData[];
}

export function TPSChart({ data }: TPSChartProps) {
  const chartData = data.map((item) => ({
    time: item.elapsed.toFixed(0),
    current: item.tpsMetrics.current,
    avg: item.tpsMetrics.avg,
    peak: item.tpsMetrics.peak
  }));

  return (
    <div className="bg-white p-4 rounded-lg shadow-sm">
      <h3 className="text-lg font-semibold mb-4">TPS 变化</h3>
      <ResponsiveContainer width="100%" height={250}>
        <AreaChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="time"
            label={{ value: '时间 (秒)', position: 'insideBottom', offset: -5 }}
          />
          <YAxis label={{ value: '样本/秒', angle: -90, position: 'insideLeft' }} />
          <Tooltip
            formatter={(value: number) => [`${value.toFixed(2)}`, '']}
            labelFormatter={(label) => `时间: ${label}s`}
          />
          <Legend />
          <Area
            type="monotone"
            dataKey="current"
            stroke="#8b5cf6"
            fill="#8b5cf6"
            fillOpacity={0.6}
            name="当前 TPS"
          />
          <Line
            type="monotone"
            dataKey="avg"
            stroke="#ec4899"
            name="平均 TPS"
            dot={false}
            strokeWidth={2}
          />
          <Line
            type="monotone"
            dataKey="peak"
            stroke="#f97316"
            name="峰值 TPS"
            dot={false}
            strokeWidth={2}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
