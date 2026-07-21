/**
 * 知识库相关 API 调用
 */
import api from './api';

export interface DocumentItem {
  id: number;
  filename: string;
  file_type: string;
  file_size: number;
  status: 'processing' | 'ready' | 'error';
  chunk_count: number;
  error_message: string | null;
  uploaded_at: string;
}

export interface KnowledgeStats {
  document_count: number;
  chunk_count: number;
}

/** 上传文档 */
export async function uploadDocument(file: File): Promise<DocumentItem> {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await api.post('/knowledge/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000, // 上传+处理可能需要较长时间
  });
  return data;
}

/** 获取文档列表 */
export async function getDocuments(): Promise<DocumentItem[]> {
  const { data } = await api.get('/knowledge/documents');
  return data;
}

/** 删除文档 */
export async function deleteDocument(id: number): Promise<{ message: string }> {
  const { data } = await api.delete(`/knowledge/documents/${id}`);
  return data;
}

/** 获取知识库统计 */
export async function getKnowledgeStats(): Promise<KnowledgeStats> {
  const { data } = await api.get('/knowledge/stats');
  return data;
}

/** 格式化文件大小 */
export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / 1024 / 1024).toFixed(2) + ' MB';
}

/** 状态映射 */
export const statusMap: Record<string, { color: string; text: string }> = {
  processing: { color: 'processing', text: '处理中' },
  ready: { color: 'success', text: '已就绪' },
  error: { color: 'error', text: '处理失败' },
};
