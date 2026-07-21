/**
 * 测试 store/authStore.ts — 认证状态管理
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { useAuthStore } from '../store/authStore';

// 辅助函数：获取 store 的初始状态
const getStore = () => useAuthStore.getState();

describe('authStore', () => {
  beforeEach(() => {
    // 每个测试前清理 localStorage 和重置 store
    localStorage.clear();
    useAuthStore.setState({
      user: null,
      token: null,
      isLoggedIn: false,
      isAdmin: false,
    });
  });

  describe('初始状态', () => {
    it('未登录时 user/token 为 null', () => {
      const state = getStore();
      expect(state.user).toBeNull();
      expect(state.token).toBeNull();
      expect(state.isLoggedIn).toBe(false);
      expect(state.isAdmin).toBe(false);
    });
  });

  describe('setAuth', () => {
    it('设置普通用户认证信息', () => {
      const store = getStore();
      store.setAuth(
        { user_id: 1, username: 'test', role: 'user' },
        'test-token-123',
      );

      const state = getStore();
      expect(state.user).toEqual({ user_id: 1, username: 'test', role: 'user' });
      expect(state.token).toBe('test-token-123');
      expect(state.isLoggedIn).toBe(true);
      expect(state.isAdmin).toBe(false);
    });

    it('设置管理员认证信息', () => {
      const store = getStore();
      store.setAuth(
        { user_id: 1, username: 'admin', role: 'admin' },
        'admin-token',
      );

      const state = getStore();
      expect(state.isLoggedIn).toBe(true);
      expect(state.isAdmin).toBe(true);
    });

    it('持久化到 localStorage', () => {
      const store = getStore();
      store.setAuth(
        { user_id: 2, username: 'persist', role: 'user' },
        'persist-token',
      );

      expect(localStorage.getItem('token')).toBe('persist-token');
      const savedUser = JSON.parse(localStorage.getItem('user')!);
      expect(savedUser.username).toBe('persist');
    });
  });

  describe('logout', () => {
    it('清除认证状态', () => {
      // 先登录
      getStore().setAuth(
        { user_id: 1, username: 'test', role: 'user' },
        'token',
      );

      // 退出
      getStore().logout();

      const state = getStore();
      expect(state.user).toBeNull();
      expect(state.token).toBeNull();
      expect(state.isLoggedIn).toBe(false);
      expect(state.isAdmin).toBe(false);
    });

    it('清除 localStorage', () => {
      getStore().setAuth({ user_id: 1, username: 'test', role: 'user' }, 'token');
      getStore().logout();

      expect(localStorage.getItem('token')).toBeNull();
      expect(localStorage.getItem('user')).toBeNull();
    });
  });

  describe('restore', () => {
    it('从 localStorage 恢复登录状态', () => {
      localStorage.setItem('token', 'restored-token');
      localStorage.setItem('user', JSON.stringify({
        user_id: 3,
        username: 'restored',
        role: 'admin',
      }));

      getStore().restore();

      const state = getStore();
      expect(state.token).toBe('restored-token');
      expect(state.user?.username).toBe('restored');
      expect(state.isLoggedIn).toBe(true);
      expect(state.isAdmin).toBe(true);
    });

    it('无 localStorage 时保持未登录', () => {
      getStore().restore();

      const state = getStore();
      expect(state.isLoggedIn).toBe(false);
      expect(state.user).toBeNull();
    });
  });
});
