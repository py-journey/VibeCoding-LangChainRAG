/**
 * 知识库管理页面（仅管理员可见）
 * 支持：上传文档、查看列表、删除文档、知识库统计
 */
import React, { useEffect, useState, useCallback } from 'react';
import {
  Typography,
  Table,
  Tag,
  Button,
  Space,
  Popconfirm,
  message,
  Card,
  Statistic,
  Row,
  Col,
} from 'antd';
import {
  FileTextOutlined,
  DeleteOutlined,
  ReloadOutlined,
  DatabaseOutlined,
  FileOutlined,
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import type { DocumentItem, KnowledgeStats } from '../services/knowledge';
import {
  getDocuments,
  deleteDocument,
  getKnowledgeStats,
  formatFileSize,
  statusMap,
} from '../services/knowledge';
import DocumentUpload from '../components/DocumentUpload';

const { Title, Paragraph } = Typography;

const AdminKBPage: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [stats, setStats] = useState<KnowledgeStats>({ document_count: 0, chunk_count: 0 });
  const [loading, setLoading] = useState(false);

  // 加载数据
  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const [docs, st] = await Promise.all([getDocuments(), getKnowledgeStats()]);
      setDocuments(docs);
      setStats(st);
    } catch (err: any) {
      message.error('加载数据失败: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // 删除文档
  const handleDelete = async (id: number, filename: string) => {
    try {
      await deleteDocument(id);
      message.success(`"${filename}" 已删除`);
      fetchData();
    } catch (err: any) {
      message.error('删除失败: ' + (err.response?.data?.detail || err.message));
    }
  };

  // 表格列定义
  const columns: ColumnsType<DocumentItem> = [
    {
      title: '文件名',
      dataIndex: 'filename',
      key: 'filename',
      ellipsis: true,
      render: (text: string) => <a title={text}>{text}</a>,
    },
    {
      title: '类型',
      dataIndex: 'file_type',
      key: 'file_type',
      width: 80,
      render: (type: string) => <Tag>{type.toUpperCase()}</Tag>,
    },
    {
      title: '大小',
      dataIndex: 'file_size',
      key: 'file_size',
      width: 110,
      render: (size: number) => formatFileSize(size),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => {
        const cfg = statusMap[status] || { color: 'default', text: status };
        return <Tag color={cfg.color}>{cfg.text}</Tag>;
      },
    },
    {
      title: '切片数',
      dataIndex: 'chunk_count',
      key: 'chunk_count',
      width: 80,
      align: 'center',
    },
    {
      title: '上传时间',
      dataIndex: 'uploaded_at',
      key: 'uploaded_at',
      width: 180,
      render: (t: string) => new Date(t).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'action',
      width: 80,
      render: (_, record) => (
        <Popconfirm
          title="确认删除"
          description={`确定删除 "${record.filename}" 吗？将同时清除向量库中的切片数据。`}
          onConfirm={() => handleDelete(record.id, record.filename)}
          okText="删除"
          cancelText="取消"
          okButtonProps={{ danger: true }}
        >
          <Button type="link" danger icon={<DeleteOutlined />} size="small">
            删除
          </Button>
        </Popconfirm>
      ),
    },
  ];

  return (
    <div>
      {/* 标题栏 */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={4} style={{ marginBottom: 4 }}>
            <FileTextOutlined /> 知识库管理
          </Title>
          <Paragraph type="secondary" style={{ marginBottom: 0 }}>
            管理电商商品知识库文档，支持 PDF、Word、Markdown、TXT、CSV 格式
          </Paragraph>
        </div>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData} loading={loading}>
            刷新
          </Button>
          <DocumentUpload onSuccess={fetchData} />
        </Space>
      </div>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="文档总数"
              value={stats.document_count}
              prefix={<FileOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="向量切片总数"
              value={stats.chunk_count}
              prefix={<DatabaseOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="平均切片/文档"
              value={
                stats.document_count > 0
                  ? (stats.chunk_count / stats.document_count).toFixed(1)
                  : '0'
              }
              suffix="个"
            />
          </Card>
        </Col>
      </Row>

      {/* 文档表格 */}
      <Card>
        <Table
          columns={columns}
          dataSource={documents}
          rowKey="id"
          loading={loading}
          locale={{ emptyText: '暂无文档，请点击右上角"上传文档"添加知识库内容' }}
          pagination={{ pageSize: 10, showSizeChanger: true, showTotal: (total) => `共 ${total} 个文档` }}
        />
      </Card>
    </div>
  );
};

export default AdminKBPage;
