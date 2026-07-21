/**
 * 知识库问答页面（主页面）
 * 支持：多会话管理、历史恢复、流式问答、引用展示
 */
import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Layout, Input, Button, Typography, Empty, message as antMsg } from 'antd';
import { SendOutlined, MessageOutlined } from '@ant-design/icons';
import { askStream, type ChatMessage, type Citation, type StreamEvent } from '../services/chat';
import { getMessages, messagesToChatMessages, type SessionItem } from '../services/session';
import MessageBubble from '../components/MessageBubble';
import SessionList from '../components/SessionList';

const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;
const { Sider, Content } = Layout;

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingContent, setStreamingContent] = useState('');
  const [activeSession, setActiveSession] = useState<SessionItem | null>(null);
  const [sessionId, setSessionId] = useState<number | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // 自动滚动到底部
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingContent, scrollToBottom]);

  // 切换会话：加载历史消息
  const handleSelectSession = async (session: SessionItem) => {
    if (session.id === sessionId) return;
    setActiveSession(session);
    setSessionId(session.id);
    setMessages([]);
    setStreamingContent('');

    try {
      const msgs = await getMessages(session.id);
      setMessages(messagesToChatMessages(msgs));
    } catch {
      antMsg.error('加载消息历史失败');
    }
  };

  // 刷新当前会话面板（删除后重置）
  const handleRefreshCurrent = () => {
    setActiveSession(null);
    setSessionId(null);
    setMessages([]);
  };

  // 发送消息
  const handleSend = async () => {
    const question = inputValue.trim();
    if (!question || isStreaming) return;

    // 添加用户消息
    const userMsg: ChatMessage = { role: 'human', content: question };
    setMessages((prev) => [...prev, userMsg]);
    setInputValue('');
    setIsStreaming(true);
    setStreamingContent('');

    const history = [...messages];

    let aiContent = '';
    let aiCitations: Citation[] | undefined;
    let newSessionId = sessionId;

    askStream(
      question,
      history,
      // onEvent
      (event: StreamEvent) => {
        if (event.type === 'citations') {
          aiCitations = event.data;
        } else if (event.type === 'answer') {
          aiContent += event.content;
          setStreamingContent(aiContent);
        }
      },
      // onDone - 后端可能返回新的 session_id
      (sessionIdFromServer?: number) => {
        if (sessionIdFromServer && !newSessionId) {
          newSessionId = sessionIdFromServer;
          setSessionId(newSessionId);
        }
        const aiMsg: ChatMessage = { role: 'ai', content: aiContent, citations: aiCitations };
        setMessages((prev) => [...prev, aiMsg]);
        setStreamingContent('');
        setIsStreaming(false);
        // 刷新会话列表
        (window as any).__refreshSessions?.();
      },
      // onError
      (error: string) => {
        antMsg.error('问答出错: ' + error);
        if (aiContent) {
          setMessages((prev) => [...prev, {
            role: 'ai',
            content: aiContent + '\n\n[回答中断: ' + error + ']',
            citations: aiCitations,
          }]);
        }
        setStreamingContent('');
        setIsStreaming(false);
        (window as any).__refreshSessions?.();
      },
      newSessionId, // pass session_id to API
    );
  };

  // 键盘快捷键
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <Layout style={{ height: 'calc(100vh - 140px)', background: '#fff' }}>
      {/* 左侧会话列表 */}
      <Sider
        width={260}
        style={{
          background: '#fafafa',
          borderRight: '1px solid #f0f0f0',
          overflow: 'hidden',
        }}
      >
        <SessionList
          activeId={sessionId}
          onSelect={handleSelectSession}
          onRefresh={handleRefreshCurrent}
        />
      </Sider>

      {/* 右侧聊天区域 */}
      <Content style={{ display: 'flex', flexDirection: 'column', paddingLeft: 16 }}>
        {/* 标题栏 */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <div>
            <Title level={5} style={{ marginBottom: 2 }}>
              <MessageOutlined /> {activeSession ? activeSession.title : '知识库问答'}
            </Title>
            {activeSession && (
              <Text type="secondary" style={{ fontSize: 12 }}>
                会话中，AI 将基于知识库商品信息为您解答
              </Text>
            )}
          </div>
        </div>

        {/* 消息区域 */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '12px 0',
            border: '1px solid #f0f0f0',
            borderRadius: 8,
            background: '#fafafa',
            marginBottom: 12,
          }}
        >
          {messages.length === 0 && !isStreaming && (
            <div style={{ textAlign: 'center', paddingTop: 60 }}>
              <Empty
                image={<MessageOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />}
                description={
                  <div>
                    <p style={{ fontSize: 15, color: '#999' }}>
                      {activeSession ? '暂无消息，开始对话吧' : '点击左侧「新建会话」或直接输入问题开始'}
                    </p>
                    {!isStreaming && (
                      <div style={{ marginTop: 8 }}>
                        {['iPhone 15 Pro Max 有什么特点？', '推荐一款降噪耳机'].map((q) => (
                          <Button
                            key={q}
                            type="dashed"
                            size="small"
                            style={{ margin: '2px 4px' }}
                            onClick={() => setInputValue(q)}
                          >
                            {q}
                          </Button>
                        ))}
                      </div>
                    )}
                  </div>
                }
              />
            </div>
          )}

          <div style={{ padding: '0 16px' }}>
            {messages.map((msg, idx) => (
              <MessageBubble key={idx} message={msg} />
            ))}

            {isStreaming && streamingContent && (
              <MessageBubble
                message={{ role: 'ai', content: streamingContent }}
                isStreaming={true}
              />
            )}

            {isStreaming && !streamingContent && (
              <div style={{ textAlign: 'center', padding: 16 }}>
                <Text type="secondary">正在检索知识库并生成回答...</Text>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* 输入区域 */}
        <div style={{ display: 'flex', gap: 10 }}>
          <TextArea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入商品问题，Enter 发送，Shift+Enter 换行..."
            autoSize={{ minRows: 2, maxRows: 6 }}
            disabled={isStreaming}
            style={{ flex: 1, borderRadius: 8 }}
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={isStreaming}
            disabled={!inputValue.trim()}
            style={{ height: 'auto', minHeight: 48, borderRadius: 8, minWidth: 76 }}
          >
            发送
          </Button>
        </div>
      </Content>
    </Layout>
  );
};

export default ChatPage;
