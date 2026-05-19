# 基于 RAG 的企业知识库问答系统开发文档

## 1. 项目目标

本项目实现一个面向企业内部文档的知识库问答系统。系统支持导入 PDF、Markdown、TXT 文档，将文档解析为文本后进行切分、向量化、索引构建和语义检索，并通过大模型或本地抽取式兜底逻辑生成带引用来源的答案。

核心能力：

- 文档解析：支持 `.pdf`、`.md`、`.markdown`、`.txt`。
- 文本切分：按固定窗口和重叠长度切分，保留文档来源、页码、块编号等元数据。
- 向量入库：默认使用本地哈希 Embedding，支持扩展 OpenAI Embedding；向量库优先使用 FAISS，可配置 Chroma。
- 语义检索：支持 Top-k 和相似度阈值过滤。
- 答案生成：默认使用抽取式回答，配置 OpenAI 后可使用 LLM API。
- 引用返回：每个答案返回命中的文档片段和来源信息。
- 接口封装：通过 FastAPI 提供文档导入、问答、检索和健康检查接口。
- 评测闭环：维护测试集，从答案准确性、引用正确性和响应速度评估系统表现。

## 2. 技术选型

| 模块 | 技术 |
| --- | --- |
| Web API | FastAPI、Uvicorn |
| 文档解析 | pypdf、Markdown/TXT 原文读取 |
| 文本切分 | 自定义递归式切分器 |
| Embedding | 本地 HashEmbedding、可扩展 OpenAI Embedding |
| 向量库 | FAISS，Chroma 预留配置 |
| LLM | 本地抽取式回答、OpenAI Chat API 可选 |
| 配置 | pydantic-settings、`.env` |
| 评测 | JSONL 测试集、脚本化指标统计 |

## 3. 系统架构

```mermaid
flowchart LR
    A["企业文档 PDF/Markdown/TXT"] --> B["DocumentLoader 文档解析"]
    B --> C["TextSplitter 文本切分"]
    C --> D["Embedding 向量化"]
    D --> E["VectorStore FAISS/Chroma"]
    F["用户问题"] --> G["Retriever Top-k + 阈值过滤"]
    E --> G
    G --> H["Prompt Builder"]
    H --> I["Answer Generator"]
    I --> J["答案 + 引用来源"]
```

## 4. 目录结构

```text
app/
  main.py                 FastAPI 应用入口
  api/v1/routes.py        API 路由
  core/config.py          配置读取
  models/schemas.py       请求与响应模型
  rag/
    document_loader.py    文档解析
    splitter.py           文本切分
    embeddings.py         Embedding 实现
    vector_store.py       向量索引与检索
    generator.py          答案生成
    service.py            RAG 编排服务
scripts/
  ingest.py               命令行导入文档
  evaluate.py             测试集评测
data/docs/                示例知识库文档
data/testset/             问答评测集
storage/index/            向量索引输出目录
```

## 5. 核心流程设计

### 5.1 文档导入

1. 扫描知识库目录。
2. 解析 PDF、Markdown、TXT 文档。
3. 为每个文档保留来源路径、页码、文档类型等元数据。
4. 将长文本切分为 chunk。
5. 为每个 chunk 生成 embedding。
6. 写入向量索引，并保存 chunk 元数据。

### 5.2 问答流程

1. 接收用户问题、Top-k 和相似度阈值。
2. 对问题向量化。
3. 在向量库中检索候选片段。
4. 使用阈值过滤低相关片段。
5. 将片段组装为 Prompt 上下文。
6. 生成答案。
7. 返回答案、引用来源、检索耗时和生成耗时。

### 5.3 Prompt 原则

Prompt 约束模型只基于检索上下文回答，无法从上下文得出时明确说明不知道，并要求在答案中优先给出可追溯信息。系统返回结构化引用，前端或业务系统可展示来源文档、页码和原文片段。

## 6. API 设计

### 6.1 健康检查

`GET /health`

返回服务状态和已加载索引状态。

### 6.2 文档导入

`POST /api/v1/ingest`

请求：

```json
{
  "docs_dir": "data/docs",
  "rebuild": true
}
```

响应：

```json
{
  "documents": 3,
  "chunks": 18,
  "index_dir": "storage/index"
}
```

### 6.3 问答

`POST /api/v1/qa`

请求：

```json
{
  "question": "企业知识库支持哪些文档格式？",
  "top_k": 5,
  "score_threshold": 0.2
}
```

响应：

```json
{
  "answer": "系统支持 PDF、Markdown 和 TXT 文档。",
  "sources": [
    {
      "source": "data/docs/product_handbook.md",
      "page": null,
      "chunk_id": "product_handbook.md:0",
      "score": 0.71,
      "content": "..."
    }
  ],
  "latency_ms": 35
}
```

## 7. 评测方案

测试集位于 `data/testset/questions.jsonl`，每行包含：

- `question`：问题。
- `expected_keywords`：答案应覆盖的关键词。
- `expected_sources`：期望引用来源。

运行：

```powershell
python scripts/evaluate.py --testset data/testset/questions.jsonl
```

评测指标：

- 答案关键词命中率。
- 引用来源命中率。
- 平均响应时间。

## 8. 可扩展方向

- 接入 LangChain 或 LlamaIndex 的标准 DocumentLoader、Retriever 和 Chain。
- 增加用户权限控制，让不同部门只能检索授权文档。
- 将索引构建改为异步任务，支持大规模文档增量更新。
- 增加前端页面，展示答案、引用、检索分数和原文片段。
- 引入重排模型，提高长文档、多文档场景的引用准确性。
