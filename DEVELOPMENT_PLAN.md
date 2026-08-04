# AI Research Assistant — 完整开发路线图

> 基于 RAG + Agent 的智能论文研究助手
>
> 技术栈：Python + LangChain + FastAPI + Vue 3 + FAISS + 阿里云百炼

---

## 目录

- [总览](#总览)
- [技术选型确认](#技术选型确认)
- [V1.0 —— 最小可用版本（MVP）](#v10--最小可用版本mvp)
- [V1.1 —— 产品化](#v11--产品化)
- [V1.2 —— RAG 增强](#v12--rag-增强)
- [V1.3 —— RAG 效果评估](#v13--rag-效果评估)
- [V2.0 —— AI 论文分析](#v20--ai-论文分析)
- [V3.0 —— Agent 智能研究助手](#v30--agent-智能研究助手)
- [最终项目架构](#最终项目架构)

---

## 总览

```text
V1.0  MVP ──── 把 RAG 管道跑通
 │    PDF上传 → 解析 → 切分 → Embedding → FAISS → 问答
 │
V1.1  产品化 ── 变成真正能用的产品
 │    多文档管理 + 引用溯源 + 多轮对话 + 页码定位
 │
V1.2  RAG增强 ─ 体现 RAG 工程能力
 │    Query Rewrite + BM25 + Hybrid Search + Rerank
 │
V1.3  研究评估 ─ 体现 AI 研究和实验能力
 │    Chunk Size / Top-K / Embedding / 检索方式 实验 + 评估指标
 │
V2.0  论文分析 ─ 成为真正的论文研究助手
 │    论文摘要 + 方法提取 + 实验分析 + 多论文对比
 │
V3.0  Agent ─── 成为完整的 AI Agent 项目
      Agent + Tool Calling + RAG + 论文分析 + 网页搜索
```

---

## 技术选型确认

| 决策项 | 选择 | 说明 |
|--------|------|------|
| LLM 提供商 | 阿里云百炼 (DashScope) | OpenAI 兼容接口，base_url: `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| LLM 模型 | `qwen-plus` → `qwen-max` | qwen-plus 用于日常，qwen-max 用于复杂分析 |
| Embedding | `qwen3.7-text-embedding` | 千问 Embedding API，支持中英文 |
| RAG 框架 | LangChain | 统一使用 LangChain 生态组件 |
| PDF 解析 | PyMuPDF (fitz) | 元数据提取好，中文 PDF 支持好 |
| 向量数据库 | FAISS (V1.0) → Chroma/Milvus (后续) | 渐进式升级 |
| 关键词检索 | BM25 (rank-bm25) | V1.2 引入 |
| 重排序 | bge-reranker 系列 | V1.2 引入 |
| 后端 | FastAPI | 异步支持 + 自动文档 |
| 前端 | Vue 3 + TypeScript + Vite | 用户有 Vue 经验 |
| 部署 | Docker + Docker Compose | 一键启动 |

---

## V1.0 —— 最小可用版本（MVP）

### 目标

> **先让系统真正跑起来。**
>
> 用户上传 PDF → 系统解析/切分/向量化 → 用户提问 → RAG 回答

### 功能清单

| 编号 | 功能 | 说明 |
|------|------|------|
| F1.1 | PDF 上传 | 单文件上传，支持拖拽 |
| F1.2 | PDF 解析 | 提取文本、页码、标题、作者、元数据 |
| F1.3 | 文本切分 | RecursiveCharacterTextSplitter，chunk_size=1000, overlap=200 |
| F1.4 | Embedding | qwen3.7-text-embedding 向量化 |
| F1.5 | FAISS 索引 | 单文档一个索引，持久化到磁盘 |
| F1.6 | RAG 问答 | 检索 top-4 chunks → 构建 prompt → LLM 生成回答 |
| F1.7 | 文档管理 | 文档列表、查看详情、删除 |

### 技术实现要点

**后端核心文件**：
```
backend/
├── main.py                    # FastAPI 入口
├── config.py                  # pydantic-settings 配置
├── routers/
│   ├── health.py              # 健康检查
│   ├── documents.py           # 文档 CRUD API
│   └── qa.py                  # RAG 问答 API
├── services/
│   ├── pdf_parser.py          # PyMuPDFLoader 封装
│   ├── chunker.py             # RecursiveCharacterTextSplitter
│   ├── embedder.py            # OpenAIEmbeddings → DashScope
│   ├── vector_store.py        # FAISS CRUD
│   ├── retriever.py           # 检索 + 结果合并
│   └── rag_engine.py          # RAG 编排器
├── models/
│   ├── document.py            # 文档模型
│   ├── qa.py                  # 问答模型
│   └── common.py              # 通用模型
├── core/
│   ├── llm_client.py          # LLM 客户端
│   ├── exceptions.py          # 异常处理
│   └── dependencies.py        # 依赖注入
├── prompts/
│   └── rag_prompts.py         # RAG Prompt 模板
└── data/
    ├── uploads/               # 上传的 PDF
    └── faiss_indexes/         # FAISS 索引
```

**前端核心页面**：
- `HomeView.vue` — 首页介绍
- `UploadView.vue` — PDF 上传 + 文档列表
- `QAView.vue` — RAG 问答对话

**API 接口**：

| 方法 | 路径 | 功能 |
|------|------|------|
| `GET` | `/api/v1/health` | 健康检查 |
| `POST` | `/api/v1/documents/upload` | 上传 PDF → 自动处理 |
| `GET` | `/api/v1/documents` | 文档列表 |
| `GET` | `/api/v1/documents/{id}` | 文档详情 |
| `DELETE` | `/api/v1/documents/{id}` | 删除文档 |
| `POST` | `/api/v1/qa/ask` | RAG 问答 |

**RAG Prompt 模板**：

```
System: 你是一个AI论文研究助手。请仅根据提供的论文上下文回答问题。
        如果上下文信息不足，请明确说明。引用时标注 [来源: 文件名, 第N页]。

User:   使用以下论文上下文回答问题。
        上下文：{context}
        问题：{question}
        回答（请标注引用来源）：
```

**切分配置（中文优化）**：
- chunk_size: 1000
- chunk_overlap: 200
- 分隔符: `["\n\n", "\n", "。", "，", " ", ""]`

### 验证标准

- [ ] 上传一篇中文 PDF → 列表显示状态为 "已索引"
- [ ] 提问"这篇论文的主要贡献是什么？" → 返回带引用的回答
- [ ] 回答中引用格式：`[来源: xxx.pdf, 第N页]`
- [ ] 删除文档 → 文档和索引都被清除
- [ ] `docker compose up` 一键启动完整应用

### 预计文件数：约 46 个

---

## V1.1 —— 产品化

### 目标

> **变成一个真正能用的 AI 应用。**
>
> 完善用户体验，让系统像一个完整的产品而非 Demo。

### 新增功能

| 编号 | 功能 | 说明 |
|------|------|------|
| F2.1 | 多文档同时上传 | 支持批量上传，一次选多个 PDF |
| F2.2 | 知识库管理 | 文档分类、搜索、筛选、排序 |
| F2.3 | 引用溯源 | 回答中点击引用 → 弹窗展示原文段落 |
| F2.4 | 页码定位 | 引用精确到页码，前端高亮显示 |
| F2.5 | 多轮对话 | 支持对话历史，理解上下文追问 |
| F2.6 | 对话历史管理 | 新建对话、切换对话、删除对话 |
| F2.7 | 上传进度 | 实时显示上传和索引进度 |
| F2.8 | 错误处理 | 友好的错误提示（文件过大、格式不支持等） |

### 技术实现要点

**引用溯源系统**：

```text
LLM 回答中的引用标记
        ↓
[来源: attention_is_all_you_need.pdf, 第3页]
        ↓
前端解析引用标记 → 点击弹出原文框
        ↓
从 FAISS docstore 中检索原始 chunk 文本
        ↓
展示原文段落（高亮相关句子）
```

新增 API：
- `GET /api/v1/documents/{id}/page/{page}` — 获取指定页的原文
- `GET /api/v1/documents/{id}/chunk/{chunk_id}` — 获取指定 chunk 的原文

**多轮对话设计**：

```text
对话 = 一组消息
每条消息: { role: "user"|"assistant", content, citations, timestamp }

每次请求时，将最近 N 轮对话历史 + 当前问题一起发给 LLM。

Prompt 结构：
  System Prompt（固定）
  + 历史对话摘要（最近 5 轮）
  + 当前检索到的上下文
  + 用户当前问题
```

新增数据模型：
- `Conversation` — 对话会话
- `Message` — 对话消息
- 对话存储在 SQLite（本地文件数据库，免安装）

**新增依赖**：
- `sqlite3`（Python 内置）或 `sqlmodel` — 对话存储
- 前端：对话列表组件、引用弹窗组件

### 新增/修改文件

```
backend/
├── models/
│   └── conversation.py         # [新增] 对话模型
├── routers/
│   └── conversations.py        # [新增] 对话 API
├── services/
│   └── conversation_service.py # [新增] 对话管理
├── data/
│   └── conversations.db        # [新增] SQLite 数据库

frontend/src/
├── views/
│   └── ConversationsView.vue   # [新增] 对话历史页
├── components/
│   ├── chat/
│   │   ├── CitationModal.vue   # [新增] 引用弹窗
│   │   └── ConversationList.vue # [新增] 对话列表
│   └── upload/
│       └── BatchUploader.vue   # [新增] 批量上传
├── stores/
│   └── conversation.ts         # [新增] 对话状态
```

### 验证标准

- [ ] 一次上传 5 篇 PDF → 全部成功索引
- [ ] 提问 → 回答中引用可点击 → 弹窗显示 PDF 原文
- [ ] 追问"能详细说一下第二点吗？" → LLM 理解上下文并回答
- [ ] 新建对话 → 切换对话 → 历史消息保留
- [ ] 删除对话 → 消息清除

---

## V1.2 —— RAG 增强

### 目标

> **体现 RAG 工程能力。**
>
> 引入工业级 RAG 优化技术：查询重写、混合检索、重排序。

### 新增功能

| 编号 | 功能 | 说明 |
|------|------|------|
| F3.1 | Query Rewrite | 查询重写：将用户口语化问题改写为检索友好的查询 |
| F3.2 | BM25 关键词检索 | 基于词频的关键词检索，与向量检索互补 |
| F3.3 | Hybrid Search | 向量检索 + BM25 结果融合（RRF 算法） |
| F3.4 | Reranker | 对检索结果重排序，提升相关性 |
| F3.5 | 检索方式切换 | 前端可选择：仅向量 / 仅BM25 / 混合 / 混合+Rerank |

### 技术实现要点

**1. Query Rewrite（查询重写）**：

```text
用户原始问题："这篇文章到底讲了啥？"
        ↓
LLM 改写（专用 Prompt）
        ↓
改写后查询："这篇论文的研究内容、核心贡献和主要方法"
        ↓
用改写后的查询去检索
```

实现：
- 新增 `services/query_rewriter.py`
- 使用 LLM 进行查询改写（轻量 Prompt，低 temperature）
- 可选：HyDE（生成假设文档再检索）

**2. BM25 关键词检索**：

```text
PDF 文本 → 分词（jieba 中文分词）→ 建立 BM25 索引（每个文档一个索引）
用户问题 → 分词 → BM25 检索 → 返回 Top-K 结果
```

实现：
- 新增 `services/bm25_retriever.py`
- 使用 `rank-bm25` 库
- 中文分词：`jieba`
- 每个文档维护一个 BM25 索引（pickle 持久化）

**3. Hybrid Search（混合检索）**：

```text
用户问题 ─┬→ 向量检索（FAISS）  → Top-K1 结果
          │                       │
          └→ BM25 检索           → Top-K2 结果
                                  │
                    ┌─────────────┘
                    ▼
              RRF 融合（Reciprocal Rank Fusion）
                    │
                    ▼
              融合后的 Top-K 结果
```

RRF 公式：
```
RRF_score(d) = Σ 1 / (k + rank_i(d))
# k = 60（常数），rank_i(d) 是文档 d 在第 i 个检索器中的排名
```

**4. Reranker（重排序）**：

```text
检索结果（Top-20）
        ↓
Reranker Model（bge-reranker-base / bge-reranker-v2-m3）
        ↓
重排序后的 Top-K 结果（更精准）
```

实现：
- 新增 `services/reranker.py`
- 使用 `BAAI/bge-reranker-v2-m3`（支持中英文）
- 本地部署或通过 API 调用

**检索流程对比（V1.0 vs V1.2）**：

```text
V1.0:  用户问题 → 向量检索 → Top-4 → LLM

V1.2:  用户问题 → Query Rewrite → 混合检索(向量+BM25)
          → RRF 融合 → Reranker 重排序 → Top-K → LLM
```

### 新增文件

```
backend/
├── services/
│   ├── query_rewriter.py       # [新增] 查询重写
│   ├── bm25_retriever.py       # [新增] BM25 检索
│   ├── hybrid_retriever.py     # [新增] 混合检索 + RRF
│   └── reranker.py             # [新增] 重排序
├── config.py                   # [修改] 新增检索策略配置

backend/data/
└── bm25_indexes/               # [新增] BM25 索引
```

### 验证标准

- [ ] 查询重写：输入"这文章说啥"→ 改写为"论文的研究内容与核心贡献"
- [ ] BM25 检索：关键词"Transformer"能召回相关段落（即使语义向量不匹配）
- [ ] 混合检索：向量 + BM25 结果融合后，Top-3 召回率 > 单一检索
- [ ] Rerank：重排序后，第一位结果的相关性 > 未重排序的第一位
- [ ] 前端可切换检索方式并看到不同的检索结果

---

## V1.3 —— RAG 效果评估

### 目标

> **体现 AI 研究和实验能力。**
>
> 建立评估体系，系统性地测试不同参数对 RAG 效果的影响。

### 新增功能

| 编号 | 功能 | 说明 |
|------|------|------|
| F4.1 | 测试集管理 | 上传/编辑测试集（Question + Ground Truth + Relevant Docs） |
| F4.2 | Chunk Size 实验 | 对比 500 / 1000 / 1500 的效果 |
| F4.3 | Top-K 实验 | 对比 3 / 5 / 10 的效果 |
| F4.4 | 检索方式实验 | 对比 Vector / BM25 / Hybrid / Hybrid+Rerank |
| F4.5 | Embedding 模型对比 | 对比不同 Embedding 模型的效果 |
| F4.6 | 评估指标 | 检索准确率、回答正确率、相关性、Groundedness、响应时间 |
| F4.7 | 实验报告 | Pandas 数据分析 + Matplotlib 可视化 + 自动生成报告 |

### 技术实现要点

**评估指标体系**：

| 指标 | 计算方式 | 说明 |
|------|----------|------|
| 检索准确率 (Recall@K) | 检索到的相关文档 / 总相关文档 | 检索质量 |
| 检索精确率 (Precision@K) | 检索到的相关文档 / 检索到的总文档 | 检索精确度 |
| MRR | Mean Reciprocal Rank | 第一个相关文档的排名 |
| 回答正确率 | LLM 回答 vs Ground Truth 的语义相似度 | 端到端效果 |
| 回答相关性 | 回答是否与问题相关（LLM 评判） | 回答质量 |
| Groundedness | 回答中的声明是否能被检索文档支撑 | 幻觉检测 |
| 响应时间 | 从提问到回答的耗时 | 性能指标 |

**实验设计**：

```text
测试集（JSON 格式）:
[
  {
    "question": "Transformer的核心创新是什么？",
    "ground_truth": "Self-Attention机制和Multi-Head Attention...",
    "relevant_docs": ["doc_1_chunk_3", "doc_1_chunk_7"]
  },
  ...
]
```

```text
实验矩阵：
┌────────────┬──────────┬───────┬────────────┬──────────────┐
│ 实验编号     │ Chunk Size │ Top-K │ 检索方式     │ Embedding    │
├────────────┼──────────┼───────┼────────────┼──────────────┤
│ E1         │ 500        │ 4     │ Vector      │ qwen3.7      │
│ E2         │ 1000       │ 4     │ Vector      │ qwen3.7      │
│ E3         │ 1500       │ 4     │ Vector      │ qwen3.7      │
│ E4         │ 1000       │ 3     │ Vector      │ qwen3.7      │
│ E5         │ 1000       │ 5     │ Vector      │ qwen3.7      │
│ E6         │ 1000       │ 10    │ Vector      │ qwen3.7      │
│ E7         │ 1000       │ 4     │ BM25        │ —            │
│ E8         │ 1000       │ 4     │ Hybrid      │ qwen3.7      │
│ E9         │ 1000       │ 4     │ Hyb+Rerank  │ qwen3.7      │
└────────────┴──────────┴───────┴────────────┴──────────────┘
```

**评估报告生成**：

```text
运行实验
    ↓
Pandas DataFrame（记录每次实验的指标）
    ↓
Matplotlib 可视化（柱状图、折线图、雷达图）
    ↓
自动生成 Markdown 实验报告
    ↓
前端实验报告页面展示
```

### 新增文件

```
backend/
├── services/
│   └── evaluator.py            # [新增] 评估引擎
├── routers/
│   ├── experiments.py          # [新增] 实验管理 API
│   └── evaluation.py           # [新增] 评估运行 API
├── models/
│   ├── experiment.py           # [新增] 实验模型
│   └── evaluation.py           # [新增] 评估指标模型
├── data/
│   └── test_sets/              # [新增] 测试集存储

backend/notebooks/               # [新增] 实验分析 Notebook
├── chunk_size_experiment.ipynb
├── top_k_experiment.ipynb
├── retrieval_method_experiment.ipynb
└── embedding_comparison.ipynb

frontend/src/
├── views/
│   └── EvaluationView.vue      # [新增] 评估实验页面
├── components/
│   └── evaluation/
│       ├── ExperimentRunner.vue  # 实验运行面板
│       ├── MetricsChart.vue      # 指标图表
│       └── ReportViewer.vue      # 报告查看器
```

### 验证标准

- [ ] 上传测试集 → 跑完所有实验 → 生成对比表格
- [ ] 柱状图展示不同 Chunk Size 的 Recall@K
- [ ] 折线图展示不同 Top-K 的 Precision
- [ ] 雷达图对比 4 种检索方式的多维指标
- [ ] 自动生成包含所有图表的 Markdown 实验报告

---

## V2.0 —— AI 论文分析

### 目标

> **真正成为论文研究助手。**
>
> 自动对论文进行结构化分析，提取关键信息。

### 新增功能

| 编号 | 功能 | 说明 |
|------|------|------|
| F5.1 | 论文摘要生成 | 自动生成论文的结构化摘要 |
| F5.2 | 研究背景提取 | 识别论文的研究背景和动机 |
| F5.3 | 研究问题识别 | 提取论文要解决的核心问题 |
| F5.4 | 核心贡献总结 | 总结论文的主要贡献 |
| F5.5 | 方法总结 | 提取和总结研究方法 |
| F5.6 | 实验设计分析 | 分析实验设置（数据集、Baseline、指标） |
| F5.7 | 实验结果提取 | 提取关键实验结果和数据 |
| F5.8 | 局限性分析 | 识别论文自述的局限性 |
| F5.9 | 未来方向提取 | 提取论文提出的未来工作 |
| F5.10 | 多论文对比 | 选择多篇论文 → 表格对比 → 综合分析 |

### 技术实现要点

**论文分析 Prompt 设计**：

每篇论文的分析通过一组结构化的 Prompt 完成。核心思路是分步骤、分维度地让 LLM 分析论文全文。

```text
论文全文（通过 RAG 检索完整论文内容）
        ↓
┌───────────────────────────────────────┐
│ 分析维度 1：论文摘要（1个 Prompt）       │
│ 分析维度 2：研究背景（1个 Prompt）       │
│ 分析维度 3：研究问题（1个 Prompt）       │
│ 分析维度 4：核心贡献（1个 Prompt）       │
│ 分析维度 5：方法总结（1个 Prompt）       │
│ 分析维度 6：实验设计（1个 Prompt）       │
│ 分析维度 7：实验结果（1个 Prompt）       │
│ 分析维度 8：局限性（1个 Prompt）         │
│ 分析维度 9：未来方向（1个 Prompt）       │
└───────────────────────────────────────┘
        ↓
结构化 JSON 输出
        ↓
前端论文分析报告页
```

**示例 Prompt（研究方法提取）**：

```
你是AI论文分析专家。请阅读以下论文内容，提取并总结研究方法。

论文内容：
{paper_full_text}

请按以下格式输出：
1. 方法名称：
2. 方法类型（理论/实验/工程/...）：
3. 核心思路（3-5句话）：
4. 关键公式/算法（如有）：
5. 与已有方法的区别：
6. 方法创新点：
```

**多论文对比**：

```text
Paper A                   Paper B                   Paper C
   │                         │                         │
   └─────────────┬───────────┴─────────────┬───────────┘
                 │                         │
                 ▼                         ▼
        分别提取各论文的：          生成对比分析报告
        - 研究问题                  │
        - 方法                    ┌─ 对比表格
        - 数据集                  │
        - 实验结果                ├─ 优势分析
        - 优势/局限               │
                                  └─ 综合分析
```

对比表格：

| 维度 | Paper A | Paper B | Paper C |
|------|---------|---------|---------|
| 研究问题 | ... | ... | ... |
| 方法 | ... | ... | ... |
| 数据集 | ... | ... | ... |
| 实验结果 | ... | ... | ... |
| 优势 | ... | ... | ... |
| 局限 | ... | ... | ... |

**技术挑战**：

- **长文本处理**：论文全文往往超过 LLM 上下文窗口。需要分段处理再合并结果。
- **信息对齐**：多论文对比时，需要 LLM 在不同论文间找到可比较的对应信息。
- **结构化输出**：使用 LangChain 的 `with_structured_output()` 确保 JSON 格式一致。

**长文本处理策略**：

```text
论文全文（可能 10K+ tokens）
        ↓
分段（按章节切分）
        ↓
每段独立分析（Map）
        ↓
合并分析结果（Reduce）
        ↓
最终结构化输出
```

LangChain 实现：`load_summarize_chain` 或自定义 Map-Reduce Chain。

### 新增文件

```
backend/
├── services/
│   ├── paper_analyzer.py       # [新增] 论文分析服务（9个维度）
│   ├── paper_comparator.py     # [新增] 多论文对比服务
│   └── long_text_processor.py  # [新增] 长文本 Map-Reduce 处理
├── routers/
│   ├── analysis.py             # [新增] 论文分析 API
│   └── comparison.py           # [新增] 论文对比 API
├── models/
│   ├── analysis.py             # [新增] 分析结果模型
│   └── comparison.py           # [新增] 对比结果模型
├── prompts/
│   ├── analysis_prompts.py     # [新增] 9个分析维度 Prompt
│   └── comparison_prompts.py   # [新增] 对比分析 Prompt

frontend/src/
├── views/
│   ├── PaperAnalysisView.vue   # [新增] 论文分析页
│   └── PaperCompareView.vue    # [新增] 多论文对比页
├── components/
│   └── analysis/
│       ├── AnalysisReport.vue       # 分析报告展示
│       ├── AnalysisDimension.vue    # 单个分析维度
│       └── ComparisonTable.vue      # 对比表格
```

### 新增 API

| 方法 | 路径 | 功能 |
|------|------|------|
| `POST` | `/api/v1/analysis/{doc_id}/summarize` | 生成论文摘要 |
| `POST` | `/api/v1/analysis/{doc_id}/full` | 完整9维度分析 |
| `POST` | `/api/v1/analysis/{doc_id}/dimension/{name}` | 单个维度分析 |
| `GET` | `/api/v1/analysis/{doc_id}/report` | 获取已有分析报告 |
| `POST` | `/api/v1/comparison/compare` | 多论文对比 |
| `GET` | `/api/v1/comparison/{compare_id}` | 获取对比结果 |

### 验证标准

- [ ] 上传一篇论文 → 点击"完整分析"→ 生成9个维度的分析报告
- [ ] 分析报告中每个维度有结构化的内容（不是空洞的概括）
- [ ] 选3篇论文 → 点击"对比分析"→ 生成对比表格 + 综合分析
- [ ] 对比表格中的信息准确对应到各论文的实际内容

---

## V3.0 —— Agent 智能研究助手

### 目标

> **成为完整的 AI Agent 项目。**
>
> Agent 自主判断任务、选择工具、执行多步骤研究任务。

### 新增功能

| 编号 | 功能 | 说明 |
|------|------|------|
| F6.1 | Agent 核心引擎 | 基于 LangChain Agent / LangGraph 的任务规划与执行 |
| F6.2 | Tool 1: 论文知识库搜索 | Agent 调用 FAISS 检索论文 |
| F6.3 | Tool 2: 论文摘要工具 | Agent 调用论文摘要生成 |
| F6.4 | Tool 3: 论文对比工具 | Agent 调用多论文对比 |
| F6.5 | Tool 4: 网页搜索工具 | Agent 搜索互联网补充信息 |
| F6.6 | Tool 5: 数据分析工具 | Agent 调用 Python 代码执行数据分析 |
| F6.7 | Agent 对话界面 | 用户与 Agent 对话，Agent 自主规划并执行 |

### 技术实现要点

**Agent 架构**：

```text
用户任务："帮我分析Transformer和RNN的区别，并结合我的论文库给出结论"
        │
        ▼
    ┌──────────────────────┐
    │   Agent (LangGraph)  │
    │                      │
    │  1. 理解任务          │
    │  2. 制定执行计划      │
    │  3. 选择工具          │
    │  4. 执行              │
    │  5. 评估结果          │
    │  6. 迭代/完成         │
    └──────────────────────┘
        │
        ├──→ Tool: 论文知识库搜索 → "搜索Transformer相关论文"
        ├──→ Tool: 论文知识库搜索 → "搜索RNN相关论文"
        ├──→ Tool: 论文摘要     → "生成Transformer论文摘要"
        ├──→ Tool: 论文摘要     → "生成RNN论文摘要"
        ├──→ Tool: 论文对比     → "对比Transformer和RNN论文"
        ├──→ Tool: 网页搜索     → "搜索最新的Transformer vs RNN研究"
        └──→ 最终：综合分析报告
```

**Agent 技术选型**：

| 方案 | 说明 |
|------|------|
| LangChain Agent (ReAct) | 经典 ReAct 模式，适合入门 |
| LangGraph | 更灵活的状态图，适合复杂流程（推荐） |

推荐使用 **LangGraph**，因为：
- 支持复杂的分支和循环逻辑
- 可以在节点间传递状态
- 天然支持多步骤执行
- 便于调试和可视化

**LangGraph Agent 设计**：

```python
# Agent 状态图
StateGraph(AgentState)
  ├── agent_node        # LLM 推理：决定下一步做什么
  ├── tool_node         # 执行工具调用
  ├── should_continue   # 条件边：是否继续还是结束
  └── END
```

```text
START → agent_node → should_continue?
                         ├── tool_node → agent_node (循环)
                         └── END
```

**5 个 Tool 定义**：

```python
# Tool 1: 论文知识库搜索
@tool
def search_papers(query: str, top_k: int = 5) -> str:
    """在已上传的论文知识库中搜索相关内容。"""
    ...

# Tool 2: 论文摘要
@tool
def summarize_paper(document_id: str) -> str:
    """获取指定论文的摘要。"""
    ...

# Tool 3: 论文对比
@tool
def compare_papers(document_ids: List[str], aspects: List[str]) -> str:
    """对比多篇论文在指定维度上的异同。"""
    ...

# Tool 4: 网页搜索
@tool
def web_search(query: str) -> str:
    """搜索互联网获取最新信息。"""
    ...

# Tool 5: 数据分析
@tool
def run_data_analysis(code: str, data_context: str) -> str:
    """执行 Python 代码进行数据分析，返回结果。"""
    ...
```

**Agent 对话示例**：

```text
用户：帮我分析一下，在我的论文库中，
     Transformer架构相比传统RNN有哪些优势？

Agent 思考过程（前端可见）：
  1. 任务分析：需要对Transformer和RNN进行对比分析
  2. 计划：
     - 搜索论文库中关于Transformer的论文
     - 搜索论文库中关于RNN的论文
     - 对比两者的优劣势
  3. 开始执行...

Agent 执行过程：
  ✓ 检索到3篇Transformer相关论文
  ✓ 检索到2篇RNN相关论文
  ✓ 生成对比分析...

Agent 最终回答：
  根据你的论文库中的论文，Transformer相比RNN的优势包括：
  1. 并行计算能力（来源：[Attention Is All You Need, 第2页]）
  2. 长距离依赖建模（来源：[Transformer-XL, 第5页]）
  3. ...
```

### 新增文件

```
backend/
├── services/
│   └── agent_service.py        # [新增] Agent 核心服务
├── agents/
│   ├── __init__.py
│   ├── research_agent.py       # [新增] 研究助手 Agent 定义
│   ├── tools.py                # [新增] 5个 Tool 定义
│   ├── state.py                # [新增] Agent 状态定义
│   └── graph.py                # [新增] LangGraph 状态图
├── routers/
│   └── agent.py                # [新增] Agent 对话 API

frontend/src/
├── views/
│   └── AgentView.vue           # [新增] Agent 对话页面
├── components/
│   └── agent/
│       ├── AgentChatPanel.vue       # Agent 对话面板
│       ├── AgentThinkingSteps.vue   # Agent 思考步骤展示
│       ├── ToolCallDisplay.vue      # 工具调用展示
│       └── AgentProgressBar.vue     # 执行进度条
```

### 新增 API

| 方法 | 路径 | 功能 |
|------|------|------|
| `POST` | `/api/v1/agent/chat` | 与 Agent 对话（同步） |
| `POST` | `/api/v1/agent/chat-stream` | 与 Agent 对话（SSE 流式，推荐） |
| `GET` | `/api/v1/agent/tools` | 获取可用 Tool 列表 |
| `GET` | `/api/v1/agent/conversations` | Agent 对话列表 |

### 验证标准

- [ ] 输入"搜索论文库中关于GAN的论文"→ Agent 调用知识库搜索 Tool → 返回搜索结果
- [ ] 输入"总结这篇论文" → Agent 调用论文摘要 Tool → 返回结构化摘要
- [ ] 输入"对比论文A和论文B的方法" → Agent 规划多步 → 依次调用搜索、摘要、对比 → 输出对比报告
- [ ] Agent 思考过程在前端可见（"正在搜索论文库..." → "正在生成摘要..." → "正在对比..."）
- [ ] Agent 在信息不足时主动调用网页搜索 Tool 补充信息

---

## 最终项目架构

```text
                        Vue 3 + TypeScript 前端
                                │
                ┌───────────────┼───────────────┐
                │               │               │
           知识库管理        AI 对话          论文分析
          (文档上传/管理)   (RAG问答/Agent)   (分析/对比/评估)
                │               │               │
                └───────────────┼───────────────┘
                                │
                           FastAPI 后端
                                │
                ┌───────────────┼───────────────┐
                │               │               │
            RAG 模块         Agent 模块       分析模块
         ┌──────┴──────┐  ┌────┴────┐   ┌─────┴─────┐
         │ Query Rewrite│  │ 论文搜索  │   │ 论文摘要    │
         │ Hybrid Search│  │ 论文摘要  │   │ 方法提取    │
         │ Reranker     │  │ 论文对比  │   │ 实验分析    │
         │ FAISS + BM25 │  │ 网页搜索  │   │ 多论文对比  │
         └──────┬───────┘  │ 数据分析  │   │ RAG评估     │
                │          └────┬────┘   └─────┬─────┘
                └───────────────┼───────────────┘
                                │
                           LLM API 层
                     (阿里云百炼 / qwen系列)
```

---

## 版本依赖关系

```text
V1.0 (MVP)
  └── V1.1 (产品化) ── 依赖 V1.0 的 RAG 管道
        └── V1.2 (RAG增强) ── 依赖 V1.1 的多文档管理
              └── V1.3 (评估系统) ── 依赖 V1.2 的多种检索方式
                    └── V2.0 (论文分析) ── 依赖 V1.1 的引用溯源
                          └── V3.0 (Agent) ── 依赖 V2.0 的分析能力
```

**每个版本都是可独立交付的产品**，后续版本在前一版本基础上增量添加功能。

---

## 开发总文件数估算

| 版本 | 新增文件（约） | 累计文件 |
|------|---------------|----------|
| V1.0 | 46 | 46 |
| V1.1 | 12 | 58 |
| V1.2 | 8 | 66 |
| V1.3 | 12 | 78 |
| V2.0 | 14 | 92 |
| V3.0 | 12 | 104 |

---

## 技术栈总结

### AI 层
- Python + LangChain + LangGraph
- 阿里云百炼 API（qwen-plus / qwen-max）
- Prompt Engineering + Tool Calling
- RAG + Agent

### 检索层
- FAISS（向量检索）
- BM25（关键词检索）
- Hybrid Search + RRF（混合检索）
- bge-reranker（重排序）
- qwen3.7-text-embedding（Embedding）

### 后端层
- FastAPI（异步 Web 框架）
- Pydantic（数据校验）
- SQLite / SQLModel（对话存储）

### 数据处理层
- Pandas + NumPy（实验数据分析）
- Matplotlib（可视化）

### 前端层
- Vue 3 + TypeScript + Vite
- Pinia（状态管理）
- Vue Router（路由）
- Axios（HTTP 客户端）

### 工程化层
- Git（版本管理）
- Docker + Docker Compose（容器化部署）
