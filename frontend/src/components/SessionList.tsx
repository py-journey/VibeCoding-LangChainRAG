/**
 * 会话列表侧栏组件
 * 支持：创建、切换、重命名、删除会话
 */
import React, { useState, useEffect, useCallback } from 'react';
import { List, Button, Input, Popconfirm, message, Typography, Modal, Badge } from 'antd';
import {
  PlusOutlined,
  MessageOutlined,
  DeleteOutlined,
  EditOutlined,
} from '@ant-design/icons';
import {
  getSessions,
  createSession,
  deleteSession,
  renameSession,
  type SessionItem,
} from '../services/session';

const { Text } = Typography;

interface SessionListProps {
  activeId: number | null;
  onSelect: (session: SessionItem) => void;
  onRefresh: () => void; // 通知父组件刷新当前会话
}

const SessionList: React.FC<SessionListProps> = ({ activeId, onSelect, onRefresh }) => {
  const [sessions, setSessions] = useState<SessionItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [renameModal, setRenameModal] = useState<{ id: number; title: string } | null>(null);
  const [newTitle, setNewTitle] = useState('');

  // 加载会话列表
  const fetchSessions = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getSessions();
      setSessions(data);
    } catch {
      message.error('加载会话列表失败');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]);

  // 暴露 refreshSessions 方法供父组件调用
  useEffect(() => {
    (window as any).__refreshSessions = fetchSessions;
    return () => { delete (window as any).__refreshSessions; };
  }, [fetchSessions]);

  // 创建新会话
  const handleCreate = async () => {
    try {
      const session = await createSession();
      setSessions((prev) => [session, ...prev]);
      onSelect(session);
    } catch {
      message.error('创建会话失败');
    }
  };

  // 删除会话
  const handleDelete = async (id: number) => {
    try {
      await deleteSession(id);
      setSessions((prev) => prev.filter((s) => s.id !== id));
      if (activeId === id) {
        onRefresh();
      }
      message.success('会话已删除');
    } catch {
      message.error('删除失败');
    }
  };

  // 重命名会话
  const handleRename = async () => {
    if (!renameModal || !newTitle.trim()) return;
    try {
      await renameSession(renameModal.id, newTitle.trim());
      setSessions((prev) =>
        prev.map((s) => (s.id === renameModal.id ? { ...s, title: newTitle.trim() } : s)),
      );
      setRenameModal(null);
      message.success('已重命名');
    } catch {
      message.error('重命名失败');
    }
  };

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* 新建会话按钮 */}
      <Button
        type="primary"
        icon={<PlusOutlined />}
        onClick={handleCreate}
        style={{ margin: '12px 12px 8px' }}
      >
        新建会话
      </Button>

      {/* 会话列表 */}
      <div style={{ flex: 1, overflowY: 'auto' }}>
        <List
          loading={loading}
          dataSource={sessions}
          locale={{ emptyText: '暂无会话' }}
          renderItem={(item) => (
            <List.Item
              onClick={() => onSelect(item)}
              style={{
                cursor: 'pointer',
                padding: '10px 16px',
                background: activeId === item.id ? '#e6f0ff' : 'transparent',
                borderLeft: activeId === item.id ? '3px solid #667eea' : '3px solid transparent',
                transition: 'all 0.2s',
              }}
              actions={[
                <EditOutlined
                  key="edit"
                  style={{ fontSize: 12, color: '#999' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    setRenameModal({ id: item.id, title: item.title });
                    setNewTitle(item.title);
                  }}
                />,
                <Popconfirm
                  key="del"
                  title="确认删除此会话？"
                  onConfirm={(e) => {
                    e?.stopPropagation();
                    handleDelete(item.id);
                  }}
                  onCancel={(e) => e?.stopPropagation()}
                  okText="删除"
                  cancelText="取消"
                >
                  <DeleteOutlined
                    style={{ fontSize: 12, color: '#ff4d4f' }}
                    onClick={(e) => e.stopPropagation()}
                  />
                </Popconfirm>,
              ]}
            >
              <List.Item.Meta
                avatar={<MessageOutlined style={{ color: '#667eea' }} />}
                title={
                  <Text
                    ellipsis
                    style={{
                      fontSize: 13,
                      fontWeight: activeId === item.id ? 600 : 400,
                    }}
                  >
                    {item.title}
                  </Text>
                }
                description={
                  <Text type="secondary" style={{ fontSize: 11 }}>
                    {item.message_count} 条消息
                  </Text>
                }
              />
            </List.Item>
          )}
        />
      </div>

      {/* 重命名弹窗 */}
      <Modal
        title="重命名会话"
        open={!!renameModal}
        onOk={handleRename}
        onCancel={() => setRenameModal(null)}
        okText="确认"
        cancelText="取消"
      >
        <Input
          value={newTitle}
          onChange={(e) => setNewTitle(e.target.value)}
          onPressEnter={handleRename}
          placeholder="输入新名称"
          maxLength={50}
        />
      </Modal>
    </div>
  );
};

export default SessionList;
