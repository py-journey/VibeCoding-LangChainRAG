/**
 * 应用根组件 — 路由配置
 * 包含：公开路由（登录/注册）、受保护路由（需登录）、管理员路由
 */
import React, { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider, App as AntApp } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import { useAuthStore } from './store/authStore';

// 页面
import LoginPage from './pages/Login';
import RegisterPage from './pages/Register';
import ChatPage from './pages/Chat';
import AdminKBPage from './pages/AdminKB';
import ProfilePage from './pages/Profile';

// 布局
import AppLayout from './components/Layout';

/**
 * 路由守卫组件：未登录 → 跳转登录页
 */
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isLoggedIn } = useAuthStore();
  if (!isLoggedIn) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

/**
 * 管理员路由守卫：非管理员 → 跳转问答页
 */
const AdminRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isLoggedIn, isAdmin } = useAuthStore();
  if (!isLoggedIn) {
    return <Navigate to="/login" replace />;
  }
  if (!isAdmin) {
    return <Navigate to="/chat" replace />;
  }
  return <>{children}</>;
};

/**
 * 公开路由守卫：已登录 → 跳转问答页（防止重复登录）
 */
const PublicRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isLoggedIn } = useAuthStore();
  if (isLoggedIn) {
    return <Navigate to="/chat" replace />;
  }
  return <>{children}</>;
};

const App: React.FC = () => {
  const { restore } = useAuthStore();

  // 应用初始化时从 localStorage 恢复登录状态
  useEffect(() => {
    restore();
  }, []);

  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#667eea',
          borderRadius: 6,
        },
      }}
    >
      <AntApp>
        <BrowserRouter>
          <Routes>
            {/* 公开路由 */}
            <Route path="/login" element={
              <PublicRoute><LoginPage /></PublicRoute>
            } />
            <Route path="/register" element={
              <PublicRoute><RegisterPage /></PublicRoute>
            } />

            {/* 受保护路由（需登录） */}
            <Route element={
              <ProtectedRoute><AppLayout /></ProtectedRoute>
            }>
              <Route path="/chat" element={<ChatPage />} />
              <Route path="/profile" element={<ProfilePage />} />

              {/* 管理员路由 */}
              <Route path="/admin/knowledge" element={
                <AdminRoute><AdminKBPage /></AdminRoute>
              } />
            </Route>

            {/* 默认跳转 */}
            <Route path="*" element={<Navigate to="/chat" replace />} />
          </Routes>
        </BrowserRouter>
      </AntApp>
    </ConfigProvider>
  );
};

export default App;
