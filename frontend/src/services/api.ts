/**
 * Axios 实例 + 请求/响应拦截器
 * - 自动附带 JWT Token
 * - 401 时自动跳转登录页
 */
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ──── 请求拦截器：自动带上 Token ────
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ──── 响应拦截器：401 自动跳转登录 ────
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token 过期或无效，清除本地信息并跳转登录
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // 不在登录页才跳转，避免死循环
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  },
);

export default api;
