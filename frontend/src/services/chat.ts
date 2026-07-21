/**
 * 问答 API（SSE 流式）
 * 使用 fetch + ReadableStream 处理 SSE 流式响应
 */

const API_BASE = 'http://localhost:8000/api/v1';

export interface Citation {
  index: number;
  content: string;
  filename: string;
  score: number | null;
}

export interface ChatMessage {
  role: 'human' | 'ai';
  content: string;
  citations?: Citation[];
}

export type StreamEvent =
  | { type: 'citations'; data: Citation[] }
  | { type: 'answer'; content: string }
  | { type: 'done'; session_id?: number }
  | { type: 'error'; message: string };

/**
 * 流式问答调用
 * @param question 用户问题
 * @param history 对话历史
 * @param onEvent 事件回调
 * @param onDone 完成回调（会传递后端返回的 session_id）
 * @param onError 错误回调
 * @param sessionId 会话 ID（可选）
 */
export async function askStream(
  question: string,
  history: ChatMessage[],
  onEvent: (event: StreamEvent) => void,
  onDone: (sessionId?: number) => void,
  onError: (error: string) => void,
  sessionId?: number | null,
): Promise<void> {
  const token = localStorage.getItem('token');

  try {
    const body: any = {
      question,
      history: history.map((m) => ({ role: m.role, content: m.content })),
    };
    if (sessionId) {
      body.session_id = sessionId;
    }

    const response = await fetch(`${API_BASE}/chat/ask`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      onError((errData as any).detail || `请求失败 (${response.status})`);
      return;
    }

    // 解析 SSE 流
    const reader = response.body?.getReader();
    if (!reader) {
      onError('浏览器不支持流式响应');
      return;
    }

    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line.startsWith('event: ')) {
          const eventType = line.slice(7).trim();
          const dataLine = lines[i + 1]?.trim();
          if (dataLine?.startsWith('data: ')) {
            const data = JSON.parse(dataLine.slice(6));
            switch (eventType) {
              case 'citations':
                onEvent({ type: 'citations', data });
                break;
              case 'answer':
                onEvent({ type: 'answer', content: data.content });
                break;
              case 'done':
                onDone(data.session_id);
                return;
              case 'error':
                onError(data.message);
                return;
            }
            i++;
          }
        }
      }
    }

    onDone();
  } catch (err: any) {
    onError(err.message || '网络请求失败');
  }
}
