# 技术方案（离线 VPN RAG）

## 技术栈

- Frontend：React + Ant Design
- Backend：FastAPI
- 向量数据库（Vector DB）：Qdrant
- 元数据数据库（Metadata DB）：PostgreSQL
- 队列（Queue）：Redis + Celery
- 模型层（Models）：本地 LLM API + 本地 embedding + reranker

## 数据流

1. 用户上传文档。
2. 异步 worker 解析并切分文本。
3. 将 embedding 向量按 `group_id` 元数据索引入库。
4. 查询链路执行混合检索（hybrid retrieval）+ 重排（rerank）。
5. LLM 基于证据生成简洁回答并返回引用。

## 质量护栏

- 每次检索调用都强制 `group_id` 过滤。
- 置信度低于阈值时执行拒答。
- 阻断长段原文复制。

## API 契约（MVP）

- `POST /api/upload`
- `GET /api/upload/{task_id}`
- `POST /api/chat`
- `GET /api/docs`
- `POST /api/docs/{id}/reindex`
- `DELETE /api/docs/{id}`
