/**
 * 认证相关 API 调用
 */
import api from './api';

export interface LoginParams {
  username: string;
  password: string;
}

export interface RegisterParams {
  username: string;
  password: string;
}

export interface ChangePasswordParams {
  old_password: string;
  new_password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: number;
  username: string;
  role: string;
}

export interface UserInfo {
  user_id: number;
  username: string;
  role: string;
}

/** 登录 */
export async function login(params: LoginParams): Promise<TokenResponse> {
  const { data } = await api.post('/auth/login', params);
  return data;
}

/** 注册 */
export async function register(params: RegisterParams): Promise<TokenResponse> {
  const { data } = await api.post('/auth/register', params);
  return data;
}

/** 获取当前用户信息 */
export async function getMe(): Promise<UserInfo> {
  const { data } = await api.get('/auth/me');
  return data;
}

/** 修改密码 */
export async function changePassword(params: ChangePasswordParams): Promise<{ message: string }> {
  const { data } = await api.put('/auth/change-password', params);
  return data;
}
