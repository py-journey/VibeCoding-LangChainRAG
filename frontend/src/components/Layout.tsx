/**
 * 应用整体布局
 * 左侧菜单导航 + 右侧内容区域
 */
import React from 'react';
import { Layout as AntLayout, Menu, Button, Typography, Avatar } from 'antd';
import {
  MessageOutlined,
  FileTextOutlined,
  UserOutlined,
  LogoutOutlined,
  SettingOutlined,
} from '@ant-design/icons';
import { useNavigate, useLocation, Outlet } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

const { Sider, Content, Header } = AntLayout;
const { Text } = Typography;

const AppLayout: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, isAdmin, logout } = useAuthStore();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // 菜单项
  const menuItems = [
    {
      key: '/chat',
      icon: <MessageOutlined />,
      label: '知识库问答',
    },
    {
      key: '/profile',
      icon: <SettingOutlined />,
      label: '个人中心',
    },
  ];

  // 管理员才显示知识库管理菜单
  if (isAdmin) {
    menuItems.splice(1, 0, {
      key: '/admin/knowledge',
      icon: <FileTextOutlined />,
      label: '知识库管理',
    });
  }

  // 当前选中的菜单键
  const selectedKey = menuItems
    .map((m) => m.key)
    .find((k) => location.pathname.startsWith(k)) || '/chat';

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      {/* ──── 左侧菜单栏 ──── */}
      <Sider
        breakpoint="lg"
        collapsedWidth="60"
        theme="dark"
        width={220}
      >
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#fff',
            fontSize: 18,
            fontWeight: 'bold',
            borderBottom: '1px solid rgba(255,255,255,0.1)',
          }}
        >
          🛒 电商RAG问答
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>

      {/* ──── 右侧内容区 ──── */}
      <AntLayout>
        {/* 顶部栏 */}
        <Header
          style={{
            background: '#fff',
            padding: '0 24px',
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            borderBottom: '1px solid #f0f0f0',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <Avatar icon={<UserOutlined />} />
            <Text strong>{user?.username}</Text>
            <Text type="secondary" style={{ fontSize: 12 }}>
              ({user?.role === 'admin' ? '管理员' : '用户'})
            </Text>
            <Button
              type="text"
              icon={<LogoutOutlined />}
              onClick={handleLogout}
              danger
            >
              退出
            </Button>
          </div>
        </Header>

        {/* 页面内容 */}
        <Content style={{ margin: 16, padding: 24, background: '#fff', borderRadius: 8 }}>
          <Outlet />
        </Content>
      </AntLayout>
    </AntLayout>
  );
};

export default AppLayout;
