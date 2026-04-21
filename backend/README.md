# 后端（Backend）

该目录用于承载 API、检索编排（retrieval orchestration）、权限校验和异步任务。

建议模块：

- `app/api`：HTTP 接口
- `app/auth`：鉴权与角色映射
- `app/rag`：检索（retrieval）+ 生成（generation）流水线
- `app/jobs`：文档入库任务
- `tests`：后端测试
