/** 文档处理状态 */
export type DocumentStatus = "processing" | "indexed" | "error";

/** 文档信息 */
export interface DocumentInfo {
  document_id: string;
  filename: string;
  pages: number;
  size_bytes: number;
  chunks_count: number;
  status: DocumentStatus;
  title?: string;
  author?: string;
  created_at: string;
}

/** 文档详情 */
export interface DocumentDetail extends DocumentInfo {
  metadata: Record<string, unknown>;
}

/** 上传进度回调 */
export type UploadProgressCallback = (percentage: number) => void;
