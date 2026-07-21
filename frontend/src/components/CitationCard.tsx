/**
 * 引用片段卡片 — 在 AI 回答中展示引用的知识库来源
 */
import React from 'react';
import { Card, Typography, Tag, Collapse } from 'antd';
import { FileTextOutlined, LinkOutlined } from '@ant-design/icons';
import type { Citation } from '../services/chat';

const { Text, Paragraph } = Typography;

interface CitationCardProps {
  citations: Citation[];
}

const CitationCard: React.FC<CitationCardProps> = ({ citations }) => {
  if (!citations || citations.length === 0) return null;

  return (
    <div style={{ marginTop: 12 }}>
      <Text type="secondary" style={{ fontSize: 12 }}>
        <LinkOutlined /> 引用来源（{citations.length} 条）
      </Text>

      <Collapse
        size="small"
        ghost
        items={citations.map((c) => ({
          key: String(c.index),
          label: (
            <span style={{ fontSize: 13 }}>
              <Tag color="blue" style={{ marginRight: 6 }}>来源{c.index}</Tag>
              {c.filename}
              {c.score !== null && (
                <Text type="secondary" style={{ fontSize: 11, marginLeft: 6 }}>
                  (相关度: {(c.score * 100).toFixed(0)}%)
                </Text>
              )}
            </span>
          ),
          children: (
            <Paragraph
              ellipsis={{ rows: 3, expandable: true, symbol: '展开' }}
              style={{ fontSize: 13, color: '#555', margin: 0 }}
            >
              <FileTextOutlined style={{ marginRight: 6 }} />
              {c.content}
            </Paragraph>
          ),
        }))}
      />
    </div>
  );
};

export default CitationCard;
