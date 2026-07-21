/**
 * 消息气泡组件
 * 支持：用户消息、AI 消息、引用展示、流式输出标记
 */
import React from 'react';
import { Avatar, Typography, Spin } from 'antd';
import { UserOutlined, RobotOutlined } from '@ant-design/icons';
import type { ChatMessage } from '../services/chat';
import CitationCard from './CitationCard';

const { Paragraph } = Typography;

interface MessageBubbleProps {
  message: ChatMessage;
  isStreaming?: boolean; // 是否正在流式输出中
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message, isStreaming }) => {
  const isHuman = message.role === 'human';

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: isHuman ? 'row-reverse' : 'row',
        marginBottom: 20,
        gap: 12,
      }}
    >
      {/* 头像 */}
      <Avatar
        icon={isHuman ? <UserOutlined /> : <RobotOutlined />}
        style={{
          backgroundColor: isHuman ? '#667eea' : '#52c41a',
          flexShrink: 0,
        }}
      />

      {/* 消息内容 */}
      <div
        style={{
          maxWidth: '75%',
          padding: '12px 16px',
          borderRadius: 12,
          backgroundColor: isHuman ? '#e6f0ff' : '#f5f5f5',
          borderTopRightRadius: isHuman ? 4 : 12,
          borderTopLeftRadius: isHuman ? 12 : 4,
        }}
      >
        {/* 消息文本 */}
        <Paragraph style={{ margin: 0, whiteSpace: 'pre-wrap', wordBreak: 'break-word', fontSize: 14 }}>
          {message.content}
          {isStreaming && <Spin size="small" style={{ marginLeft: 8 }} />}
        </Paragraph>

        {/* AI 消息的引用来源 */}
        {!isHuman && message.citations && message.citations.length > 0 && !isStreaming && (
          <CitationCard citations={message.citations} />
        )}
      </div>
    </div>
  );
};

export default MessageBubble;
