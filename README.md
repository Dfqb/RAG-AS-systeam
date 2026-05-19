# 基于 RAG 的企业知识库问答系统

本项目是一个基于 RAG（Retrieval-Augmented Generation，检索增强生成）的企业知识库问答系统，适合作为个人项目、课程项目或简历项目展示。系统围绕企业内部文档构建知识库，完成文档解析、文本切分、向量化入库、语义检索、Prompt 组装、答案生成和引用来源返回。

项目默认提供本地可运行的 Hash Embedding 与抽取式回答兜底逻辑；安装完整依赖并配置大模型 API 后，可扩展为真实的 LLM 问答服务。

## 功能特性

- 支持 PDF、Markdown、TXT 文档解析。
- 支持 chunk size 和 overlap 配置，便于优化切分策略。
- 支持 Top-k 检索与相似度阈值过滤。
- 支持 FAISS 向量检索，未安装 FAISS 时自动回退到 NumPy 相似度检索。
- 支持返回来源文件、页码、chunk 编号、相似度分数和原文片段。
- 支持 FastAPI 封装问答接口，方便前端或业务系统调用。
- 支持测试集评测，统计答案关键词命中率、引用来源命中率和平均响应时间。
- 预留 OpenAI Embedding 与 Chat API 接入能力。

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 后端接口 | FastAPI、Uvicorn |
| 文档解析 | pypdf、Markdown/TXT 原文读取 |
| 文本切分 | 自定义文本切分器 |
| 向量表示 | Hash Embedding、OpenAI Embedding 可选 |
| 向量检索 | FAISS、NumPy 回退 |
| 答案生成 | 抽取式回答、OpenAI Chat API 可选 |
| 配置管理 | pydantic-settings、`.env` |
| 评测 | JSONL 测试集、脚本化指标统计 |

## 目录结构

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
docs/                     项目文档
```

## 快速开始

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python scripts/ingest.py --docs data/docs
uvicorn app.main:app --reload
```

服务启动后访问：

- API 文档：`http://127.0.0.1:8000/docs`
- 健康检查：`GET /health`
- 文档导入：`POST /api/v1/ingest`
- 问答接口：`POST /api/v1/qa`
- 检索接口：`POST /api/v1/search`

## 示例请求

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/api/v1/qa `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"企业知识库支持哪些文档格式？","top_k":3,"score_threshold":0.15}'
```

## 评测

```powershell
python scripts/evaluate.py --testset data/testset/questions.jsonl
```

评测输出示例：

```json
{
  "cases": 5,
  "keyword_hit_rate": 0.8,
  "source_hit_rate": 0.8,
  "avg_latency_ms": 2.4
}
```

## 文档

- 项目说明文档：[docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- 开发文档：[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)

## 后续优化方向

- 接入 LangChain 或 LlamaIndex 的标准 RAG Chain。
- 增加文档增量更新和索引删除能力。
- 增加前端页面展示答案和引用来源。
- 引入重排模型提升引用准确性。
- 增加用户权限控制，实现部门级知识库隔离。
