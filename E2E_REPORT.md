# Axima 端到端示范报告 / End-to-End Demo Report

> 可复现命令：`python scripts/e2e_demo.py`（纯标准库，零外部依赖、零 API key）。全部数字真实运行得出。

## 流程 / Pipeline
一段真实 coding session（本轮 Axima 打包/CI 工作的 12 条真实消息摘录）→ 压缩到 budget=6 条 → 对照 3 种外部 baseline → 量度 4 项指标。

| 方法 | 说明 |
| --- | --- |
| no-compression | 原始 12 条，不压缩 |
| truncate-head | 直接截断：保留前 6 条（最常见 naive 做法） |
| naive-summary | 每条取首句，再取前 6 条 |
| axima-flux | 真实加载 `axima-compress/FluxCompressor`（双通道保留+去重+撤销检测） |

## 真实结果（budget=6，原始 206 token）
```
engine     = axima-compress/FluxCompressor
commitment = 0427744c69f8f8af64c3accc011a4c5c4fe9dd088e347e89b1caefde1e1979c3
```

| 方法 | 保留条数 | token | 省 token | 信息保真 | 关键信息留存 |
| --- | --- | --- | --- | --- | --- |
| no-compression | 12 | 206 | 0.0000 | 1.0000 | 1.0000 |
| truncate-head | 6 | 100 | 0.5146 | 0.6293 | 0.5000 |
| naive-summary | 6 | 80 | 0.6117 | 0.5187 | 0.3750 |
| axima-flux | 6 | 100 | 0.5146 | **0.6401** | 0.5000 |

## 诚实解读（限制）
- **信息保真**：axima-flux 0.6401 高于直接截断 0.6293 与朴素摘要 0.5187，说明同样压到 6 条时 Flux 保留的信息单元最多；定义是「信息单元覆盖」，非语义理解。
- **省 token**：axima-flux 与直接截断同为 51.46%（都保留 6 条），朴素摘要更省但保真最低——这是真实的取舍，不夸大 Flux 的压缩率优势。
- **关键信息留存**：8 个探针（决定/错误码/路径/commit 等）在 Flux 下留存 0.5000，与直接截断持平、高于朴素摘要 0.3750；并非 1.0，如实呈现。
- **不调外部 LLM**：零成本、可复现、无需 API key。「喂模型后答案质素」用**关键信息留存率**作为可验证代理，不虚构「模型正确率」。`scripts/e2e_demo.py` 提供 `hook_candidate(context, question, model_call)` 供接入真实模型扩展。
- **语料规模**：12 条真实消息、单一 budget，属可复现示范，非学术级 benchmark；更大语料与多 budget 见 `axima-suite` / `axima-benchmark`。
