# 评测（Evaluation）

该目录用于维护离线评测资产与脚本。

建议产物：

- `dataset/qa_pairs.jsonl`：50+ 条实验室精选问答样本
- `scripts/run_eval.py`：批量回放与评分脚本
- `reports/*.md`：周度质量报告

核心指标：

- 检索召回率（retrieval recall@k）
- 答案可用性（answer usefulness）
- 引用支撑率（citation support rate）
- 拒答正确率（refusal correctness）
