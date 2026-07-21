/**
 * 文档上传组件
 * 支持拖拽上传 + 点击上传
 */
import React, { useState } from 'react';
import { Upload, Button, message, Modal } from 'antd';
import { InboxOutlined, UploadOutlined } from '@ant-design/icons';
import type { UploadProps } from 'antd';
import { uploadDocument } from '../services/knowledge';

const { Dragger } = Upload;

interface DocumentUploadProps {
  onSuccess: () => void; // 上传成功后的回调（刷新列表）
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({ onSuccess }) => {
  const [open, setOpen] = useState(false);
  const [uploading, setUploading] = useState(false);

  const handleUpload: UploadProps['customRequest'] = async (options) => {
    const { file, onSuccess: onUploadSuccess, onError } = options as any;

    setUploading(true);
    try {
      const doc = await uploadDocument(file as File);

      if (doc.status === 'error') {
        message.error(`处理失败: ${doc.error_message || '未知错误'}`);
        onError?.(new Error(doc.error_message || '处理失败'));
      } else {
        message.success(`"${doc.filename}" 上传成功，已切成 ${doc.chunk_count} 个片段`);
        onUploadSuccess?.(doc, file);
        onSuccess();
        setOpen(false);
      }
    } catch (err: any) {
      const detail = err.response?.data?.detail || '上传失败';
      message.error(detail);
      onError?.(err);
    } finally {
      setUploading(false);
    }
  };

  return (
    <>
      <Button type="primary" icon={<UploadOutlined />} onClick={() => setOpen(true)}>
        上传文档
      </Button>

      <Modal
        title="上传知识库文档"
        open={open}
        onCancel={() => setOpen(false)}
        footer={null}
        width={560}
      >
        <p style={{ color: '#666', marginBottom: 16 }}>
          支持 PDF、Word (.docx)、Markdown、TXT、CSV 格式。
          上传后系统将自动解析、切片并向量化存储。
        </p>

        <Dragger
          name="file"
          multiple={false}
          customRequest={handleUpload}
          accept=".pdf,.docx,.md,.txt,.csv"
          disabled={uploading}
          showUploadList={false}
        >
          <p className="ant-upload-drag-icon">
            <InboxOutlined />
          </p>
          <p className="ant-upload-text">点击或拖拽文件到此区域上传</p>
          <p className="ant-upload-hint" style={{ color: '#999' }}>
            {uploading ? '正在上传并处理中，请稍候...' : '单个文件上传，上传后自动解析'}
          </p>
        </Dragger>
      </Modal>
    </>
  );
};

export default DocumentUpload;
