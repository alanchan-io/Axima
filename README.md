> 🧭 **三条独立技术线**：可验证压缩核心 / Agent 生态(`axima-agent-*`) / PrismRT WebGPU 渲染(`axima-rt-*`，已归档)。三线共用品牌但互不依赖、可单独使用；关系说明见 [Axima-DOCS/docs/relations.md](https://github.com/alanchan-io/Axima-DOCS/blob/master/docs/relations.md)，RT 相容性矩阵见 [compatibility.md](https://github.com/alanchan-io/Axima-DOCS/blob/master/docs/compatibility.md)，RT live demo 见 https://alanchan-io.github.io/Axima-RT/ 。
> ▶️ **端到端可跑示范**：[E2E_REPORT.md](E2E_REPORT.md) — 真实 coding session → 压缩 → 对照截断/摘要 baseline，实测省 51.46% token、Flux 保真 0.6401 高于截断 0.6293。

> 📦 **pip 可装 / Installable（namespace package）**：全部 48 个 Python 模块用纯标准库 PEP517 backend 打包（零依赖，连 setuptools 都不需要）。`pip install git+https://github.com/alanchan-io/axima-compress.git` 后 `import axima.compress` 即可用。全部模块共用 `axima` namespace，可同时安装、不撞名、不覆盖——顶层通用名（`mcp.py` / `compress.py` 等兼容 shim）绝不入 wheel，不会与 MCP SDK 或彼此冲突。本地 clone 仍可用顶层 `import compress`（兼容 shim）。
> ✅ **CI**：全部 Python 模块与 RT 模块均带 GitHub Actions CI，自动跑 `test_*.py`；统一生成器见 [scripts/packaging.py](scripts/packaging.py)。

> 📊 **全系列真实测试报告**：[TEST_REPORT.md](TEST_REPORT.md) — 41 模块 / 67 测试文件 / 501 PASS（本轮本地实测部分；全系列 GitHub 共 74 个 axima* 仓库，清单见 [AXIMA_INVENTORY.md](https://github.com/alanchan-io/Axima)），每个模块的执行结果、改变、优点、缺点 + 真实数字。

# Axima

**可驗證的上下文壓縮技術棧 + Agent 生態 + WebGPU 混合渲染引擎**

Axima 是一個開源技術系列，核心是「**可驗證的確定性上下文壓縮**」——零模型、零成本、多輪不漂移，
並圍繞它建構了完整的 Agent 工具鏈與 3D 渲染引擎。

> 主倉庫 / Umbrella repo for all Axima projects.
> 所有技術模組與 Agent 都在下面，附簡要了解。

---

## 一、核心技術 / Core technology

| 技術 | 簡介 | 倉庫 |
|---|---|---|
| **Axima-Flux** | 可驗證上下文壓縮引擎。確定性算法（評分競爭+雙通道+去重+撤銷檢測），零模型、零成本，Compact-Bench 官方數據默認配置下實測 63.1% 細節保留（5888/9330） | [Axima-Flux](https://github.com/alanchan-io/Axima-Flux) |
| **Axima-SPEC** | 跨語言規格書，純文檔零代碼，定義系列行為契約 | [Axima-SPEC](https://github.com/alanchan-io/Axima-SPEC) |
| **Axima-CJK** | CJK 分词与压缩优化：词典分词、字符 n-gram、词频、CJK 占比与切分，供 Flux 压缩调用 | [Axima-CJK](https://github.com/alanchan-io/axima-cjk) |
| **Axima-CLI** | 统一命令行入口：命令注册表、分发、内置 help/list/version、可信目录插件发现 | [Axima-CLI](https://github.com/alanchan-io/axima-cli) |
| **Axima-RAG** | 零成本可验证检索：文档切块、BM25 词频检索、可解释贡献，无需 embedding | [Axima-RAG](https://github.com/alanchan-io/axima-rag) |
| **Axima-COMPRESS** | 统一可验证压缩：统一接口 + 代码库/文档/结构化数据三适配器，保留项可追溯、覆盖率可核对（方向一：压缩扩展到万物） | [Axima-COMPRESS](https://github.com/alanchan-io/axima-compress) |
| **Axima-STANDARD** | 可验证压缩标准：可验证契约、统一评分规范（A/B/C/D）、兼容性检查与合规证书（方向四：标准化护城河） | [Axima-STANDARD](https://github.com/alanchan-io/axima-standard) |
| **Axima-BENCHMARK** | 真实可复现压缩基准：独立计算保真率、不接受自报数字，固定真实语料（实测 11→5、保真度 0.641） | [Axima-BENCHMARK](https://github.com/alanchan-io/axima-benchmark) |
| **Axima-PROOF** | 可验证证据链：sha256 承诺 + 语料/算法指纹 + Merkle 链，让保真率数字可独立复算、防篡改；已接入 CLI/MCP | [Axima-PROOF](https://github.com/alanchan-io/axima-proof) |
| **Axima-COMPRESS-CODE/DOC/DATA** | 方向一三适配器：符号感知代码压缩（保留签名/依赖）、结构感知文档压缩（大纲）、类型保真数据压缩（list 不变 dict 键），均已接入 CLI/MCP | [CODE](https://github.com/alanchan-io/axima-compress-code) · [DOC](https://github.com/alanchan-io/axima-compress-doc) · [DATA](https://github.com/alanchan-io/axima-compress-data) |
| **Axima-STREAM** | 流式可验证压缩：增量处理 + 每次 feed 输出 hash 凭证串成链，篡改历史/状态断链（新方向，已接入 CLI/MCP） | [Axima-STREAM](https://github.com/alanchan-io/axima-stream) |
| **Axima-QUALITY** | 压缩保真度提升：语义去重 + 贪心最大覆盖，真实语料保真度 0.394→0.544（budget=2）等，数字不虚报 | [Axima-QUALITY](https://github.com/alanchan-io/axima-compress-quality) |
| **Axima-KB** | 零成本知识层：实体识别 + 关系抽取 + 三元组图谱 + 图查询，与 RAG 互补（roadmap KB/GRAPH/QUERY） | [Axima-KB](https://github.com/alanchan-io/axima-kb) |
| **Axima-AUDIT** | 可验证审计链：append-only Agent 行为日志 + hash 链，篡改/删除断链（roadmap AUDIT） | [Axima-AUDIT](https://github.com/alanchan-io/axima-audit) |
| **Axima-REVERSIBLE** | 可逆无损压缩：字典+差分+varint，decode(encode)==原文 100% 还原 | [Axima-REVERSIBLE](https://github.com/alanchan-io/axima-reversible) |
| **Axima-CORPUS** | 标准化评测语料集：固定真实语料 + 跨模块对比协议，数字可比可复现 | [Axima-CORPUS](https://github.com/alanchan-io/axima-corpus) |
| **Axima-HIERARCHICAL** | 分层压缩：骨架→要点→细节，budget 控制展开，单调包含 | [Axima-HIERARCHICAL](https://github.com/alanchan-io/axima-hierarchical) |
| **Axima-HARNESS** | 评测 harness 补强：CJK 感知 token 计数 + 可验证评测结果（补 eval_harness 缺口） | [Axima-HARNESS](https://github.com/alanchan-io/axima-agent-harness) |
| **Axima-DS** | 确定性数据结构库：Merkle Tree/Bloom Filter/一致性哈希/HyperLogLog，纯标准库自研 | [Axima-DS](https://github.com/alanchan-io/axima-ds) |
| **Axima-DIFF** | 增量差分协议：Myers 最少编辑脚本 + 可验证 patch，代码/文档版本对比 | [Axima-DIFF](https://github.com/alanchan-io/axima-diff) |
| **Axima-INFO** | 信息论基础：熵/互信息/KL散度/交叉熵，压缩与评测的数学根基 | [Axima-INFO](https://github.com/alanchan-io/axima-info) |
| **Axima-BPE** | BPE 子词切分：从语料学合并规则，encode/decode 无损，精确 token 计数 | [Axima-BPE](https://github.com/alanchan-io/axima-bpe) |
| **Axima-LINALG** | 轻量线性代数：向量/矩阵/余弦相似度/TF-IDF，支撑检索与相似度 | [Axima-LINALG](https://github.com/alanchan-io/axima-linalg) |
| **Axima-OPT** | 优化算法库：梯度下降/模拟退火/遗传算法/贪心+DP，全部对照解析解验证 | [Axima-OPT](https://github.com/alanchan-io/axima-opt) |
| **Axima-COMPILER** | 表达式编译器：词法→AST→字节码→VM，三重可验证（AST/VM/Python eval 一致） | [Axima-COMPILER](https://github.com/alanchan-io/axima-compiler) |
| **Axima-DB** | 最小数据库引擎：B+树索引+表存储+查询+事务+持久化，对照 oracle 验证 | [Axima-DB](https://github.com/alanchan-io/axima-db) |
| **Axima-OS** | 操作系统核心模拟：进程调度(FCFS/SJF/优先级/RR)+内存分配；升级为 Agent 任务调度器 + 上下文预算分配，51 任务真实工作流验证 | [Axima-OS](https://github.com/alanchan-io/axima-os) |
| **Axima-AUTOMATA** | 自动机引擎：DFA/NFA/ε-闭包/子集构造/最小化，反向支撑 compiler lexer | [Axima-AUTOMATA](https://github.com/alanchan-io/axima-automata) |
| **Axima-SUITE** | 端到端可复现基准：真实加载 7 个压缩模块、三轨明示口径计分、两次确定性校验、hash 承诺 + 篡改检测 | [Axima-SUITE](https://github.com/alanchan-io/axima-suite) |
| **Axima-VERIFY** | 通用跨实现等价性差分验证：证伪『声称一致』的双实现（实测 Flux Rust 核心 vs Python fallback 严格一致率 0.0、实质分歧 4 项），自包含零兄弟依赖 | [Axima-VERIFY](https://github.com/alanchan-io/axima-verify) |
| **Axima-WORKFLOW** | 可验证工作流引擎：每步 hash 链凭证 + 失败倒序补偿原子回滚，与 flow/plan/os 分工 | [Axima-WORKFLOW](https://github.com/alanchan-io/axima-workflow) |

---

## 二、Agent 技術（19 個）/ Agent technologies

| 技術 | 簡介 | 倉庫 |
|---|---|---|
| **Axima-Agent** | 主 Agent。三場景（daily/coding/office）獨立 workflow/rules，工具循環、MCP、壓縮、WebUI | [Axima-Agent](https://github.com/alanchan-io/Axima-Agent) |
| **Axima-KIT** | 通用工具與 MCP 插槽，工具註冊表、SSRF 防護、並發調度 | [Axima-KIT](https://github.com/alanchan-io/Axima-KIT) |
| **Axima-WIRE** | 模型 API 統一封裝：格式差異、串流解析、逾時重試、速率限制 | [Axima-WIRE](https://github.com/alanchan-io/Axima-WIRE) |
| **Axima-GUARD** | 隔離、安全與容錯層。路徑沙箱、命令黑名單、權限確認、白名單 | [Axima-GUARD](https://github.com/alanchan-io/Axima-GUARD) |
| **Axima-MEM** | 跨項目長期記憶庫，語義搜索、分層記憶 | [Axima-MEM](https://github.com/alanchan-io/Axima-MEM) |
| **Axima-MAP** | 代碼理解層，讓 Agent 看懂代碼結構與依賴 | [Axima-MAP](https://github.com/alanchan-io/Axima-MAP) |
| **Axima-EVOLVE** | AI 自動進化與 Skill 自創建，從成功軌跡沉澱可複用技能 | [Axima-EVOLVE](https://github.com/alanchan-io/Axima-EVOLVE) |
| **Axima-BENCH** | 可重放軌跡評測，Token/正確率基準，證明 compression 真的有效 | [Axima-BENCH](https://github.com/alanchan-io/Axima-BENCH) |
| **Axima-TRACE** | Agent 執行軌跡記錄：LLM/工具調用、token、耗時、JSONL 導出，供 BENCH/EVOLVE 消費 | [Axima-TRACE](https://github.com/alanchan-io/axima-agent-trace) |
| **Axima-PLAN** | 任務分解與規劃：DAG 步驟、拓撲排序、環檢測、就緒步驟、失敗重試、JSON 持久化 | [Axima-PLAN](https://github.com/alanchan-io/axima-agent-plan) |
| **Axima-PROMPT** | 提示詞管理：版本化、安全變量插值、確定性 A/B 分流、JSON 持久化 | [Axima-PROMPT](https://github.com/alanchan-io/axima-agent-prompt) |
| **Axima-FLOW** | 工作流編排：順序執行、失敗停止、檢查點、斷點續跑；與 PLAN 分工（規劃→執行） | [Axima-FLOW](https://github.com/alanchan-io/axima-agent-flow) |
| **Axima-EVAL** | 在線評估與質量門禁：規則化輸出檢查（長度/關鍵詞/JSON/非空），結構化結果 | [Axima-EVAL](https://github.com/alanchan-io/axima-agent-eval) |
| **Axima-COST** | Token 成本預算控制：模型定價（每 1M token）、用量跟蹤、按模型匯總、預算限額檢查 | [Axima-COST](https://github.com/alanchan-io/axima-agent-cost) |
| **Axima-CACHE** | LLM 響應緩存：確定性 key（sha256）、TTL、內存/文件緩存、純 JSON 無 pickle | [Axima-CACHE](https://github.com/alanchan-io/axima-agent-cache) |
| **Axima-TERM** | CLI 視覺與手感共用庫：Diff 對照、串流打印、進度顯示 | [Axima-TERM](https://github.com/alanchan-io/Axima-TERM) |
| **Axima-SIM** | 物理與數值模擬沙盒 | [Axima-SIM](https://github.com/alanchan-io/Axima-SIM) |
| **Axima-LAB** | 實驗孵化場，新技術原型 | [Axima-LAB](https://github.com/alanchan-io/Axima-LAB) |
| **Axima-DOCS** | 系列總文件與技術誌 | [Axima-DOCS](https://github.com/alanchan-io/Axima-DOCS) |
| **Axima-REDACT** | 确定性脱敏：送 LLM 前脱敏密钥/token/PII，可验证、已接入 CLI/MCP（roadmap 安全治理 REDACT） | [Axima-REDACT](https://github.com/alanchan-io/axima-agent-redact) |

---

## 三、渲染技術 PrismRT（24 個）/ Rendering technologies

主倉庫：[Axima-RT](https://github.com/alanchan-io/Axima-RT) — PrismRT，零依賴 WebGPU 混合光柵+路徑追蹤 3D 渲染庫。

| 技術 | 簡介 |
|---|---|
| axirma-rt-bvh | BVH 加速結構 |
| axirma-rt-pathtracer | 路徑追蹤器 |
| axirma-rt-hybrid-renderer | 混合光柵+光追 |
| axirma-rt-blue-noise | 藍噪聲採樣 |
| axirma-rt-dual-mode-textures | 雙模紋理 |
| axirma-rt-fft-ocean | FFT 海洋模擬 |
| axirma-rt-gpu-contract | GPU 資源契約 |
| axirma-rt-hdri-environment | HDRI 環境光 |
| axirma-rt-heterogeneous-fog | 異質霧 |
| axirma-rt-ibl-prefilter | IBL 預濾波 |
| axirma-rt-light-cdf | 光源 CDF 採樣 |
| axirma-rt-postfx | 後處理效果 |
| axirma-rt-procedural-builders | 程序化構建器 |
| axirma-rt-procedural-geometry | 程序化幾何 |
| axirma-rt-procedural-materials | 程序化材質 |
| axirma-rt-scene-tools | 場景工具 |
| axirma-rt-single-file-bundler | 單文件打包器 |
| axirma-rt-temporal-reprojection | 時域重投影 |
| axirma-rt-texture-atlas | 紋理圖集 |
| axirma-rt-catmull-clark | Catmull-Clark 細分 |
| axirma-rt-atrous-denoiser | À-Trous 降噪 |
| axirma-rt-asset-io | 資產 IO |
| axirma-rt-... | 更多子模組見 [GitHub](https://github.com/alanchan-io?tab=repositories&q=axirma-rt) |

---

## 四、下載與使用 / Get started

```bash
# 克隆主 Agent
git clone https://github.com/alanchan-io/Axima-Agent.git

# 或只用壓縮引擎（零依賴）
git clone https://github.com/alanchan-io/Axima-Flux.git

# 雙擊 GUI（Windows）
# 下載 release/Axima-GUI.exe 或 installer/Axima-Setup.exe
```

壓縮引擎接入見 [Axima-Flux README](https://github.com/alanchan-io/Axima-Flux)。
Agent 使用見 [AGENT_GUIDE.md](https://github.com/alanchan-io/Axima-Agent/blob/master/AGENT_GUIDE.md)。

---

## 五、靈感與對標 / Inspiration

- **Claude Code** — Agent 交互與工具循環的業界標杆
- **DSH (DeepSeek Harness)** — 開源 Agent 框架，一切皆插件；其 compaction 事務/檢查點設計值得借鑑
- **Compact-Bench / KEEP-Bench** — 學術基準，驗證上下文壓縮的痛點

Axima 的差異化：**可驗證、零成本、CJK 準確的確定性壓縮**，以及「壓縮即服務」（透過 MCP 讓 Claude/DSH 共用）。

---

## License

各子倉庫各自授權，詳見對應 LICENSE。
