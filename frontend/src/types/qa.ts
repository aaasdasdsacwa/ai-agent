/** 引用来源 */
export interface Citation {
  text: string;
  source: string;
  page: number;
}

/** 单条对话消息 */
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  timestamp: string;
}

/** 问答请求 */
export interface QARequest {
  question: string;
  document_ids?: string[];
}

/** 问答响应 */
export interface QAResponse {
  answer: string;
  citations: Citation[];
}
