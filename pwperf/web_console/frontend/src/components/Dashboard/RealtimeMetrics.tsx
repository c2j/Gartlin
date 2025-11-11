/*实时指标仪表盘组件*/

import React from 'react';
import { MetricCard } from './MetricCard';
import { Users, Clock, Zap } from 'lucide-react';
import type { RealtimeData } from '../../types/metrics';

interface RealtimeMetricsProps {
  data?: RealtimeData;
  loading?: boolean;
}

export function RealtimeMetrics({ data, loading }: RealtimeMetricsProps) {
  if (loading || !data) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        {[1, 2, 3].map((i) => (
          <div key={i} className="border border-gray-200 p-4 rounded-lg animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-1/2 mb-4"></div>
            <div className="h-8 bg-gray-200 rounded w-3/4"></div>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <MetricCard
        title="并发用户"
        value={data.concurrentMetrics.currentVU}
        unit="个"
        trend={data.concurrentMetrics.trend}
        icon={<Users className="w-5 h-5" />}
        color="blue"
      />
      <MetricCard
        title="P90 响应时间"
        value={data.responseTimeMetrics.p90}
        unit="ms"
        trend={data.responseTimeMetrics.trend}
        icon={<Clock className="w-5 h-5" />}
        color="green"
      />
      <MetricCard
        title="TPS"
        value={data.tpsMetrics.current}
        unit="样本/秒"
        trend={data.tpsMetrics.trend}
        icon={<Zap className="w-5 h-5" />}
        color="purple"
      />
    </div>
  );
}
