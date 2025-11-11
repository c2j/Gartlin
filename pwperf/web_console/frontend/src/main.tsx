import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

// 临时禁用 StrictMode 以测试 WebSocket 修复
// 在生产环境中可以重新启用
// import { StrictMode } from 'react'

createRoot(document.getElementById('root')!).render(
  // <StrictMode>
    <App />
  // </StrictMode>,
)
