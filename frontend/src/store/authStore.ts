/**
 * 认证状态管理（Zustand）
 * 全局存储当前用户信息和 Token
 */
import { create } from 'zustand';

interface User {
  user_id: number;
  username: string;
  role: string;
}

interface AuthState {
  user: User | null;
  token: string | null;
  isLoggedIn: boolean;
  isAdmin: boolean;

  /** 登录/注册成功后保存信息 */
  setAuth: (user: User, token: string) => void;
  /** 退出登录 */
  logout: () => void;
  /** 从 localStorage 恢复登录状态（应用初始化时调用） */
  restore: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isLoggedIn: false,
  isAdmin: false,

  setAuth: (user, token) => {
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(user));
    set({
      user,
      token,
      isLoggedIn: true,
      isAdmin: user.role === 'admin',
    });
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    set({
      user: null,
      token: null,
      isLoggedIn: false,
      isAdmin: false,
    });
  },

  restore: () => {
    const token = localStorage.getItem('token');
    const userStr = localStorage.getItem('user');
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr);
        set({
          user,
          token,
          isLoggedIn: true,
          isAdmin: user.role === 'admin',
        });
      } catch {
        localStorage.removeItem('token');
      }
    }
  },
}));
