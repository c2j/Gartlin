/*主应用组件*/

import React, { useState, useEffect, useCallback } from 'react';
import { RealtimeMetrics } from './components/Dashboard/RealtimeMetrics';
import { ConcurrentChart } from './components/RealtimeChart/ConcurrentChart';
import { ResponseTimeChart } from './components/RealtimeChart/ResponseTimeChart';
import { TPSChart } from './components/RealtimeChart/TPSChart';
import { TestConfigForm, type TestConfig } from './components/TestConfig/TestConfigForm';
import { TestHistory } from './components/TestHistory/TestHistory';
import { useWebSocket } from './hooks/useWebSocket';
import type { RealtimeData } from './types/metrics';
import { PlayCircle, StopCircle, History } from 'lucide-react';

function App() {
  const [testData, setTestData] = useState<RealtimeData[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [currentTestId, setCurrentTestId] = useState<string | null>(null);
  const [showConfigForm, setShowConfigForm] = useState(true);
  const [showHistory, setShowHistory] = useState(false);

  // 默认测试配置
  const defaultConfig: TestConfig = {
    name: '性能测试',
    url: 'https://example.com',
    vusers: 10,
    duration: 60,
    sampling_interval: 2,
    headless: true,
    timeout: 30,
    ramp_up_time: 10
  };

  const handleMessage = useCallback((data: RealtimeData) => {
    setTestData((prev) => [...prev.slice(-99), data]); // 保持最近 100 个数据点
  }, []);

  const handleOpen = useCallback(() => {
    console.log('WebSocket connected');
  }, []);

  const handleClose = useCallback(() => {
    console.log('WebSocket disconnected');
  }, []);

  const handleError = useCallback((error: any) => {
    console.error('WebSocket error:', error);
  }, []);

  const { status, sendMessage } = useWebSocket(
    'ws://localhost:8000/ws/test-001',
    {
      onMessage: handleMessage,
      onOpen: handleOpen,
      onClose: handleClose,
      onError: handleError
    }
  );

  console.log('[DEBUG] WebSocket status:', status);

  const startTestWithConfig = async (config: TestConfig) => {
    console.log('[FRONTEND] startTestWithConfig called with:', config);
    console.log('[FRONTEND] WebSocket status:', status);

    const testId = `test-${Date.now()}`;
    setCurrentTestId(testId);
    setIsRunning(true);
    setShowConfigForm(false);
    setTestData([]);

    const message = {
      type: 'start_test',
      data: config
    };
    console.log('[FRONTEND] Sending message:', message);

    try {
      const sent = await sendMessage(message);
      console.log('[FRONTEND] sendMessage result:', sent);
      if (sent) {
        console.log('[FRONTEND] 消息发送成功！');
      } else {
        console.error('[FRONTEND] 消息发送失败！');
      }
    } catch (error) {
      console.error('[FRONTEND] Error sending message:', error);
    }
  };

  const quickStart = () => {
    startTestWithConfig(defaultConfig);
  };

  const stopTest = () => {
    sendMessage({
      type: 'stop_test'
    });
    setIsRunning(false);
    setShowConfigForm(true);
  };

  const resetTest = () => {
    setIsRunning(false);
    setCurrentTestId(null);
    setTestData([]);
    setShowConfigForm(true);
  };

  const showForm = () => {
    setShowConfigForm(true);
  };

  const showHistoryView = () => {
    setShowHistory(true);
  };

  const hideHistoryView = () => {
    setShowHistory(false);
  };

  if (showHistory) {
    return <TestHistory onBack={hideHistoryView} />;
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900">
              加特林（Gartlin）Web控制台
            </h1>
            <div className="flex space-x-3">
              <button
                onClick={showHistoryView}
                className="inline-flex items-center px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
              >
                <History className="w-5 h-5 mr-2" />
                测试历史
              </button>
              {isRunning ? (
                <button
                  onClick={stopTest}
                  className="inline-flex items-center px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
                >
                  <StopCircle className="w-5 h-5 mr-2" />
                  停止测试
                </button>
              ) : testData.length > 0 ? (
                <>
                  <button
                    onClick={resetTest}
                    className="inline-flex items-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                  >
                    <PlayCircle className="w-5 h-5 mr-2" />
                    新建测试
                  </button>
                  <button
                    onClick={quickStart}
                    className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    <PlayCircle className="w-5 h-5 mr-2" />
                    快速启动
                  </button>
                </>
              ) : (
                <button
                  onClick={quickStart}
                  className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  <PlayCircle className="w-5 h-5 mr-2" />
                  快速启动
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Status Bar */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3">
          <div className="flex items-center space-x-6">
            <div className="flex items-center">
              <div className={`w-2 h-2 rounded-full mr-2 ${
                status === 'open' ? 'bg-green-500' : 'bg-gray-300'
              }`}></div>
              <span className="text-sm text-gray-600">
                WebSocket: {status}
              </span>
            </div>
            {testData.length > 0 && (
              <>
                <div className="text-sm text-gray-600">
                  状态: {isRunning ? '运行中' : '已停止'}
                </div>
                <div className="text-sm text-gray-600">
                  已运行: {testData[testData.length - 1]?.elapsed.toFixed(0) || 0} 秒
                </div>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Test Config Form */}
        {showConfigForm && !isRunning && (
          <TestConfigForm onSubmit={startTestWithConfig} isRunning={isRunning} />
        )}

        {/* Realtime Metrics Dashboard */}
        {testData.length > 0 && (
          <RealtimeMetrics data={testData[testData.length - 1]} loading={!isRunning} />
        )}

        {/* Charts */}
        {testData.length > 0 && (
          <div className="grid grid-cols-1 gap-6 mt-6">
            <ConcurrentChart data={testData} />
            <ResponseTimeChart data={testData} />
            <TPSChart data={testData} />
          </div>
        )}

        {/* Empty State / Waiting State */}
        {testData.length === 0 && !showConfigForm && (
          <div className="text-center py-12">
            <div className="text-gray-400 text-lg mb-4">
              等待测试数据...
            </div>
            <p className="text-gray-500 mb-6">
              测试正在启动，请稍候
            </p>
            <button
              onClick={showForm}
              className="inline-flex items-center px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
            >
              显示配置表单
            </button>
          </div>
        )}

        {/* Quick Start Guide */}
        {testData.length === 0 && showConfigForm && (
          <div className="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
            <div className="flex">
              <div className="ml-3">
                <h3 className="text-sm font-semibold text-blue-900 mb-2">
                  🎯 两种启动方式
                </h3>
                <ul className="text-sm text-blue-700 space-y-1">
                  <li>• <strong>方式一</strong>：在此表单中修改测试参数 → 点击下方"开始测试"按钮</li>
                  <li>• <strong>方式二</strong>：直接点击右上角"快速启动"按钮（使用默认配置）</li>
                </ul>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
