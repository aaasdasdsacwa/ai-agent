/** 分页参数 */
export interface PaginationParams {
  page: number;
  page_size: number;
}

/** 通用错误响应 */
export interface ErrorResponse {
  detail: string;
}
