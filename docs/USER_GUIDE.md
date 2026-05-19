# 企业知识库问答系统说明文档

## 1. 项目简介

本项目实现了一个基于 RAG 的企业知识库问答系统。系统可以将企业内部的 PDF、Markdown、TXT 文档导入知识库，通过向量检索找到与用户问题相关的文档片段，再结合 Prompt 或本地抽取式逻辑生成答案，并返回答案引用来源。

该项目适合用于课程设计、个人项目展示、简历项目和大模型应用集成练习。项目重点体现从文档到问答接口的完整链路，而不是只停留在概念层面。

## 2. 系统能力

### 2.1 文档处理

系统支持读取以下文件类型：

- `.pdf`
- `.md`
- `.markdown`
- `.txt`

文档解析后会保留来源文件、页码、文件类型、chunk 编号等元数据，为后续答案追溯提供依据。

### 2.2 文本切分

系统使用固定长度加重叠窗口的方式切分文本。默认配置为：

- `CHUNK_SIZE=800`
- `CHUNK_OVERLAP=120`

较大的 chunk 可以保留更多上下文，较小的 chunk 更容易命中细节。项目提供评测脚本，便于根据错误样例不断调整切分策略。

### 2.3 向量化与检索

系统默认使用本地 Hash Embedding，优点是不依赖外部 API，安装少量依赖后即可运行。向量检索优先使用 FAISS；如果环境没有安装 FAISS，会自动使用 NumPy 点积相似度进行检索。

检索参数包括：

- `top_k`：返回最相关的前 K 个文档片段。
- `score_threshold`：过滤相似度低于阈值的片段。

### 2.4 答案生成

系统默认使用抽取式回答：从检索结果中选择与问题最相关的句子组成答案。这样即使没有大模型 API，也可以完成可演示的问答链路。

如果需要接入真实大模型，可以在 `.env` 中配置：

```text
LLM_PROVIDER=openai
EMBEDDING_PROVIDER=openai
OPENAI_API_KEY=你的 API Key
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

## 3. 环境准备

建议使用 Python 3.10 或更高版本。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

如果只是运行导入和评测脚本，项目中已经提供轻量兜底逻辑；但启动 FastAPI 服务时仍建议安装完整依赖。

## 4. 构建知识库索引

将企业文档放入 `data/docs/` 目录后执行：

```powershell
python scripts/ingest.py --docs data/docs
```

执行成功后会在 `storage/index/` 下生成索引文件。该目录属于运行生成物，已在 `.gitignore` 中忽略。

## 5. 启动服务

```powershell
uvicorn app.main:app --reload
```

默认服务地址：

```text
http://127.0.0.1:8000
```

可以访问 Swagger API 文档：

```text
http://127.0.0.1:8000/docs
```

## 6. API 使用说明

### 6.1 健康检查

```http
GET /health
```

返回服务状态和索引目录。

### 6.2 文档导入

```http
POST /api/v1/ingest
```

请求示例：

```json
{
  "docs_dir": "data/docs",
  "rebuild": true
}
```

响应示例：

```json
{
  "documents": 2,
  "chunks": 2,
  "index_dir": "storage/index"
}
```

### 6.3 知识库问答

```http
POST /api/v1/qa
```

请求示例：

```json
{
  "question": "企业知识库支持哪些文档格式？",
  "top_k": 3,
  "score_threshold": 0.15
}
```

响应示例：

```json
{
  "answer": "根据知识库资料：企业知识库问答系统用于将企业内部 PDF、Markdown 和 TXT 文档转化为可检索的知识库。",
  "sources": [
    {
      "source": "data/docs/product_handbook.md",
      "page": null,
      "chunk_id": "product_handbook.md:0:0",
      "score": 0.3624,
      "content": "..."
    }
  ],
  "latency_ms": 2
}
```

### 6.4 语义检索

```http
POST /api/v1/search
```

该接口只返回检索结果，不生成最终答案，适合调试 Top-k、阈值和切分策略。

## 7. 评测说明

测试集文件位于：

```text
data/testset/questions.jsonl
```

每一行是一个 JSON 对象：

```json
{
  "question": "企业知识库支持哪些文档格式？",
  "expected_keywords": ["PDF", "Markdown", "TXT"],
  "expected_sources": ["product_handbook.md"]
}
```

运行评测：

```powershell
python scripts/evaluate.py --testset data/testset/questions.jsonl
```

评测指标包括：

- `keyword_hit_rate`：答案关键词命中率。
- `source_hit_rate`：引用来源命中率。
- `avg_latency_ms`：平均响应时间。

## 8. 配置说明

核心配置位于 `.env`：

```text
APP_NAME=RAG Enterprise QA
DOCS_DIR=data/docs
INDEX_DIR=storage/index
VECTOR_BACKEND=faiss
EMBEDDING_PROVIDER=hash
LLM_PROVIDER=extractive
CHUNK_SIZE=800
CHUNK_OVERLAP=120
DEFAULT_TOP_K=5
DEFAULT_SCORE_THRESHOLD=0.2
```

说明：

- `VECTOR_BACKEND`：当前支持 `faiss`，未安装 FAISS 时自动回退。
- `EMBEDDING_PROVIDER`：默认 `hash`，可配置为 `openai`。
- `LLM_PROVIDER`：默认 `extractive`，可配置为 `openai`。
- `DEFAULT_TOP_K`：默认检索数量。
- `DEFAULT_SCORE_THRESHOLD`：默认相似度阈值。

## 9. 常见问题

### 9.1 为什么不用大模型也能回答？

系统默认使用抽取式回答作为兜底方案，会从检索到的文本片段中挑选相关句子组成答案。这样可以在没有 API Key 的环境中完成演示。

### 9.2 为什么答案可能不够自然？

默认抽取式回答更强调可追溯和可运行。如果希望答案更自然，可以配置 OpenAI Chat API，让模型基于检索上下文生成答案。

### 9.3 为什么 `storage/` 不提交到 Git？

`storage/` 是向量索引生成目录，属于运行时产物。不同机器、不同文档和不同 Embedding 模型生成的索引都可能不同，因此默认不纳入版本管理。

## 10. 后续扩展

- 增加前端页面，展示问答、引用来源和检索分数。
- 接入 LangChain 或 LlamaIndex，替换自定义 RAG 流程。
- 增加文档增量更新、删除和重建索引功能。
- 增加用户登录和权限控制。
- 接入重排模型，提高多文档问答场景下的引用准确性。
