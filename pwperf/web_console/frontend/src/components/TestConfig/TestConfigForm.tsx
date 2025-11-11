/* 测试配置表单组件 */

import React, { useState } from 'react';
import { Settings, Globe, Users, Clock, Monitor, FileText } from 'lucide-react';

export interface TestConfig {
  name: string;
  url: string;
  vusers: number;
  duration: number;
  sampling_interval: number;
  headless: boolean;
  timeout: number;
  ramp_up_time: number;
}

interface TestConfigFormProps {
  onSubmit: (config: TestConfig) => void;
  isRunning: boolean;
}

export function TestConfigForm({ onSubmit, isRunning }: TestConfigFormProps) {
  const [config, setConfig] = useState<TestConfig>({
    name: '性能测试',
    url: 'https://example.com',
    vusers: 10,
    duration: 60,
    sampling_interval: 2,
    headless: true,
    timeout: 30,
    ramp_up_time: 10
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!config.url.trim()) {
      newErrors.url = '请输入测试地址';
    } else if (!/^https?:\/\//.test(config.url)) {
      newErrors.url = '请输入有效的 URL（以 http:// 或 https:// 开头）';
    }

    if (config.vusers < 1) {
      newErrors.vusers = '并发用户数必须大于 0';
    } else if (config.vusers > 1000) {
      newErrors.vusers = '并发用户数不能超过 1000';
    }

    if (config.duration < 10) {
      newErrors.duration = '测试持续时间不能少于 10 秒';
    } else if (config.duration > 3600) {
      newErrors.duration = '测试持续时间不能超过 1 小时';
    }

    if (config.sampling_interval < 1) {
      newErrors.sampling_interval = '采样间隔必须大于 0';
    } else if (config.sampling_interval > 60) {
      newErrors.sampling_interval = '采样间隔不能超过 60 秒';
    }

    if (config.timeout < 5) {
      newErrors.timeout = '请求超时时间不能少于 5 秒';
    } else if (config.timeout > 300) {
      newErrors.timeout = '请求超时时间不能超过 300 秒';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (validateForm()) {
      onSubmit(config);
    }
  };

  const handleChange = (field: keyof TestConfig, value: string | number | boolean) => {
    setConfig(prev => ({ ...prev, [field]: value }));
    // 清除对应字段的错误
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }));
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
      <div className="flex items-center mb-4">
        <Settings className="w-5 h-5 text-blue-600 mr-2" />
        <h2 className="text-lg font-semibold text-gray-900">测试配置</h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* 测试名称 */}
        <div>
          <label className="flex items-center text-sm font-medium text-gray-700 mb-2">
            <FileText className="w-4 h-4 mr-1" />
            测试名称
          </label>
          <input
            type="text"
            value={config.name}
            onChange={(e) => handleChange('name', e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            placeholder="输入测试名称"
            disabled={isRunning}
          />
        </div>

        {/* 测试地址 */}
        <div>
          <label className="flex items-center text-sm font-medium text-gray-700 mb-2">
            <Globe className="w-4 h-4 mr-1" />
            测试地址 *
          </label>
          <input
            type="url"
            value={config.url}
            onChange={(e) => handleChange('url', e.target.value)}
            className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
              errors.url ? 'border-red-500' : 'border-gray-300'
            }`}
            placeholder="https://example.com"
            disabled={isRunning}
          />
          {errors.url && <p className="mt-1 text-sm text-red-600">{errors.url}</p>}
        </div>

        {/* 并发用户数 */}
        <div>
          <label className="flex items-center text-sm font-medium text-gray-700 mb-2">
            <Users className="w-4 h-4 mr-1" />
            并发用户数 *
          </label>
          <input
            type="number"
            value={config.vusers}
            onChange={(e) => handleChange('vusers', parseInt(e.target.value) || 0)}
            className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
              errors.vusers ? 'border-red-500' : 'border-gray-300'
            }`}
            min="1"
            max="1000"
            disabled={isRunning}
          />
          {errors.vusers && <p className="mt-1 text-sm text-red-600">{errors.vusers}</p>}
        </div>

        {/* 测试持续时间 */}
        <div>
          <label className="flex items-center text-sm font-medium text-gray-700 mb-2">
            <Clock className="w-4 h-4 mr-1" />
            测试持续时间（秒） *
          </label>
          <input
            type="number"
            value={config.duration}
            onChange={(e) => handleChange('duration', parseInt(e.target.value) || 0)}
            className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
              errors.duration ? 'border-red-500' : 'border-gray-300'
            }`}
            min="10"
            max="3600"
            disabled={isRunning}
          />
          {errors.duration && <p className="mt-1 text-sm text-red-600">{errors.duration}</p>}
        </div>

        {/* 高级配置 */}
        <div className="border-t pt-4">
          <h3 className="text-sm font-medium text-gray-700 mb-3 flex items-center">
            <Monitor className="w-4 h-4 mr-1" />
            高级配置
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* 采样间隔 */}
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                采样间隔（秒）
              </label>
              <input
                type="number"
                value={config.sampling_interval}
                onChange={(e) => handleChange('sampling_interval', parseInt(e.target.value) || 1)}
                className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
                  errors.sampling_interval ? 'border-red-500' : 'border-gray-300'
                }`}
                min="1"
                max="60"
                disabled={isRunning}
              />
              {errors.sampling_interval && <p className="mt-1 text-sm text-red-600">{errors.sampling_interval}</p>}
            </div>

            {/* 请求超时 */}
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                请求超时（秒）
              </label>
              <input
                type="number"
                value={config.timeout}
                onChange={(e) => handleChange('timeout', parseInt(e.target.value) || 0)}
                className={`w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
                  errors.timeout ? 'border-red-500' : 'border-gray-300'
                }`}
                min="5"
                max="300"
                disabled={isRunning}
              />
              {errors.timeout && <p className="mt-1 text-sm text-red-600">{errors.timeout}</p>}
            </div>

            {/* 渐进增加时间 */}
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                渐进增加时间（秒）
              </label>
              <input
                type="number"
                value={config.ramp_up_time}
                onChange={(e) => handleChange('ramp_up_time', parseInt(e.target.value) || 0)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                min="0"
                max={config.duration}
                disabled={isRunning}
              />
              <p className="mt-1 text-xs text-gray-500">
                逐步增加到目标并发数，0 表示立即达到目标
              </p>
            </div>

            {/* 无头模式 */}
            <div className="flex items-center">
              <input
                type="checkbox"
                id="headless"
                checked={config.headless}
                onChange={(e) => handleChange('headless', e.target.checked)}
                className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                disabled={isRunning}
              />
              <label htmlFor="headless" className="ml-2 text-sm font-medium text-gray-700">
                无头模式（后台运行）
              </label>
            </div>
          </div>
        </div>

        {/* 提示信息 */}
        <div className="bg-blue-50 border-l-4 border-blue-500 p-3 rounded">
          <p className="text-sm text-blue-700">
            💡 <strong>提示：</strong>
            测试将立即开始，请确保测试地址可以访问。建议先用少量并发数进行测试。
          </p>
        </div>

        {/* 提交按钮 */}
        <div className="pt-4">
          <button
            type="submit"
            disabled={isRunning}
            className="w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
          >
            {isRunning ? '测试进行中...' : '🚀 开始测试'}
          </button>
        </div>
      </form>
    </div>
  );
}
