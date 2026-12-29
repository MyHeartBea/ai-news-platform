/**
 * API配置文件
 * 包含API基础URL和AI问答功能所需的API参数
 */

// API基础URL配置
export const apiConfig = {
  // 后端API基础URL：留空时请求发到当前源，由 vite.config.js 的 /api 代理转发到 127.0.0.1:8000
  // 需要直连别的地址时，再改成 'http://127.0.0.1:8000' 或在 .env.local 里配 VITE_API_BASE_URL
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '',
}

// AI问答已改为走后端 /api/ai/chat，大模型密钥保存在服务端，不再在前端配置
