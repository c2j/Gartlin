/*单个指标卡片组件*/

import React from 'react';
import { ArrowUp, ArrowDown, Minus } from 'lucide-react';
import type { Trend } from '../../types/metrics';

interface MetricCardProps {
  title: string;
  value: number | string;
  unit: string;
  trend?: Trend;
  icon?: React.ReactNode;
  color?: 'blue' | 'green' | 'purple' | 'orange';
}

export function MetricCard({ title, value, unit, trend, icon, color = 'blue' }: MetricCardProps) {
  const colorClasses = {
    blue: 'border-blue-500 bg-blue-50',
    green: 'border-green-500 bg-green-50',
    purple: 'border-purple-500 bg-purple-50',
    orange: 'border-orange-500 bg-orange-50'
  };

  const trendIcons = {
    up: <ArrowUp className="w-4 h-4 text-red-500" />,
    down: <ArrowDown className="w-4 h-4 text-green-500" />,
    stable: <Minus className="w-4 h-4 text-gray-500" />
  };

  const formatValue = (val: number | string) => {
    if (typeof val === 'number') {
      return val.toFixed(2);
    }
    return val;
  };

  return (
    <div className={`border-l-4 ${colorClasses[color]} p-4 rounded-lg shadow-sm`}>
      <div className="flex items-center justify-between mb-2">
        <div className="text-sm font-medium text-gray-600">{title}</div>
        {icon && <div className="text-gray-500">{icon}</div>}
      </div>
      <div className="flex items-baseline">
        <div className="text-3xl font-bold text-gray-900">
          {formatValue(value)}
        </div>
        <div className="ml-2 text-sm text-gray-600">{unit}</div>
        {trend && (
          <div className="ml-2">
            {trendIcons[trend]}
          </div>
        )}
      </div>
    </div>
  );
}
