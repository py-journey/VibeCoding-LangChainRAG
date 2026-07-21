/**
 * 会话管理 API
 */
import api from './api';
import type { ChatMessage } from './chat';

export interface SessionItem {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface MessageItem {
  id: number;
  role: string;
  content: string;
  citations: string | null;
  created_at: string;
}

/** 创建新会话 */
export async function createSession(title?: string): Promise<SessionItem> {
  const { data } = await api.post('/sessions', { title: title || '新对话' });
  return data;
}

/** 获取会话列表 */
export async function getSessions(): Promise<SessionItem[]> {
  const { data } = await api.get('/sessions');
  return data;
}

/** 获取会话消息 */
export async function getMessages(sessionId: number): Promise<MessageItem[]> {
  const { data } = await api.get(`/sessions/${sessionId}/messages`);
  return data;
}

/** 删除会话 */
export async function deleteSession(id: number): Promise<void> {
  await api.delete(`/sessions/${id}`);
}

/** 重命名会话 */
export async function renameSession(id: number, title: string): Promise<SessionItem> {
  const { data } = await api.put(`/sessions/${id}/rename`, { title });
  return data;
}

/** 将 API 消息格式转为聊天消息格式 */
export function messagesToChatMessages(messages: MessageItem[]): ChatMessage[] {
  return messages.map((m) => ({
    role: (m.role === 'human' ? 'human' : 'ai') as 'human' | 'ai',
    content: m.content,
    citations: m.citations ? JSON.parse(m.citations) : undefined,
  }));
}
