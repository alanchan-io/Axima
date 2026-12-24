> 🧭 **三條獨立技術線**：可驗證壓縮核心 / Agent 生態(`axima-agent-*`) / PrismRT WebGPU 渲染(`axima-rt-*`，已歸檔)。三線共用品牌但互不依賴、可單獨使用；關係說明見 [Axima-DOCS/docs/relations.md](https://github.com/axima-io/Axima-DOCS/blob/master/docs/relations.md)，RT 相容性矩陣見 [compatibility.md](https://github.com/axima-io/Axima-DOCS/blob/master/docs/compatibility.md)，RT live demo 見 https://axima-io.github.io/Axima-RT/ 。
> ▶️ **端到端可跑示範**：[E2E_REPORT.md](E2E_REPORT.md) — 真實 coding session → 壓縮 → 對照截斷/摘要 baseline，實測省 51.46% token、Flux 保真 0.6401 高於截斷 0.6293。

> 📦 **pip 可裝 / Installable（namespace package）**：全部 68 個 Python 模塊用純標準庫 PEP517 backend 打包（零依賴，連 setuptools 都不需要）。`pip install git+https://github.com/axima-io/axima-compress.git` 後 `import axima.compress` 即可用。全部模塊共用 `axima` namespace，可同時安裝、不撞名、不覆蓋——頂層通用名（`mcp.py` / `compress.py` 等兼容 shim）絕不入 wheel，不會與 MCP SDK 或彼此衝突。本地 clone 仍可用頂層 `import compress`（兼容 shim）。
> ✅ **CI**：全部 Python 模塊與 RT 模塊均帶 GitHub Actions CI，自動跑 `test_*.py`；統一生成器見 [scripts/packaging.py](scripts/packaging.py)。

> 📊 **全系列真實測試報告**：[TEST_REPORT.md](TEST_REPORT.md) — 全量本地實測 113 文件 / 745 PASS；全系列 GitHub 共 96 個 axima* 倉庫，清單見 [AXIMA_INVENTORY.md](https://github.com/axima-io/Axima)），每個模塊的執行結果、改變、優點、缺點 + 真實數字。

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
| **Axima-Flux** | 可驗證上下文壓縮引擎。確定性算法（評分競爭+雙通道+去重+撤銷檢測），零模型、零成本，Compact-Bench 官方數據默認配置下實測 63.1% 細節保留（5888/9330） | [Axima-Flux](https://github.com/axima-io/Axima-Flux) |
| **Axima-SPEC** | 跨語言規格書，純文檔零代碼，定義系列行為契約 | [Axima-SPEC](https://github.com/axima-io/Axima-SPEC) |
| **Axima-CJK** | CJK 分詞與壓縮優化：詞典分詞、字符 n-gram、詞頻、CJK 佔比與切分，供 Flux 壓縮調用 | [Axima-CJK](https://github.com/axima-io/axima-cjk) |
| **Axima-CLI** | 統一命令行入口：命令註冊表、分發、內置 help/list/version、可信目錄插件發現 | [Axima-CLI](https://github.com/axima-io/axima-cli) |
| **Axima-RAG** | 零成本可驗證檢索：文檔切塊、BM25 詞頻檢索、可解釋貢獻，無需 embedding | [Axima-RAG](https://github.com/axima-io/axima-rag) |
| **Axima-COMPRESS** | 統一可驗證壓縮：統一接口 + 代碼庫/文檔/結構化數據三適配器，保留項可追溯、覆蓋率可覈對（方向一：壓縮擴展到萬物） | [Axima-COMPRESS](https://github.com/axima-io/axima-compress) |
| **Axima-CRDT** | 本地優先可驗證同步：GCounter/PNCounter/LWW/ORSet/RGA，merge 滿足交換/結合/冪等，指紋驗證收斂 | [Axima-CRDT](https://github.com/axima-io/axima-crdt) |
| **Axima-CRYPTO** | 系統密碼學原語：哈希承諾、Merkle 包含證明、Shamir 秘密共享、HMAC 認證 | [Axima-CRYPTO](https://github.com/axima-io/axima-crypto) |
| **Axima-VIZ** | 確定性 2D SVG 可視化：柱狀/折線/餅/樹圖，字節級可復現 + SHA-256 指紋 | [Axima-VIZ](https://github.com/axima-io/axima-viz) |
| **Axima-STANDARD** | 可驗證壓縮標準：可驗證契約、統一評分規範（A/B/C/D）、兼容性檢查與合規證書（方向四：標準化護城河） | [Axima-STANDARD](https://github.com/axima-io/axima-standard) |
| **Axima-BENCHMARK** | 真實可復現壓縮基準：獨立計算保真率、不接受自報數字，固定真實語料（實測 11→5、保真度 0.641） | [Axima-BENCHMARK](https://github.com/axima-io/axima-benchmark) |
| **Axima-PROOF** | 可驗證證據鏈：sha256 承諾 + 語料/算法指紋 + Merkle 鏈，讓保真率數字可獨立復算、防篡改；已接入 CLI/MCP | [Axima-PROOF](https://github.com/axima-io/axima-proof) |
| **Axima-COMPRESS-CODE/DOC/DATA** | 方向一三適配器：符號感知代碼壓縮（保留簽名/依賴）、結構感知文檔壓縮（大綱）、類型保真數據壓縮（list 不變 dict 鍵），均已接入 CLI/MCP | [CODE](https://github.com/axima-io/axima-compress-code) · [DOC](https://github.com/axima-io/axima-compress-doc) · [DATA](https://github.com/axima-io/axima-compress-data) |
| **Axima-STREAM** | 流式可驗證壓縮：增量處理 + 每次 feed 輸出 hash 憑證串成鏈，篡改歷史/狀態斷鏈（新方向，已接入 CLI/MCP） | [Axima-STREAM](https://github.com/axima-io/axima-stream) |
| **Axima-QUALITY** | 壓縮保真度提升：語義去重 + 貪心最大覆蓋，真實語料保真度 0.394→0.544（budget=2）等，數字不虛報 | [Axima-QUALITY](https://github.com/axima-io/axima-compress-quality) |
| **Axima-KB** | 零成本知識層：實體識別 + 關係抽取 + 三元組圖譜 + 圖查詢，與 RAG 互補（roadmap KB/GRAPH/QUERY） | [Axima-KB](https://github.com/axima-io/axima-kb) |
| **Axima-AUDIT** | 可驗證審計鏈：append-only Agent 行爲日誌 + hash 鏈，篡改/刪除斷鏈（roadmap AUDIT） | [Axima-AUDIT](https://github.com/axima-io/axima-audit) |
| **Axima-REVERSIBLE** | 可逆無損壓縮：字典+差分+varint，decode(encode)==原文 100% 還原 | [Axima-REVERSIBLE](https://github.com/axima-io/axima-reversible) |
| **Axima-CORPUS** | 標準化評測語料集：固定真實語料 + 跨模塊對比協議，數字可比可復現 | [Axima-CORPUS](https://github.com/axima-io/axima-corpus) |
| **Axima-HIERARCHICAL** | 分層壓縮：骨架→要點→細節，budget 控制展開，單調包含 | [Axima-HIERARCHICAL](https://github.com/axima-io/axima-hierarchical) |
| **Axima-HARNESS** | 評測 harness 補強：CJK 感知 token 計數 + 可驗證評測結果（補 eval_harness 缺口） | [Axima-HARNESS](https://github.com/axima-io/axima-agent-harness) |
| **Axima-DS** | 確定性數據結構庫：Merkle Tree/Bloom Filter/一致性哈希/HyperLogLog，純標準庫自研 | [Axima-DS](https://github.com/axima-io/axima-ds) |
| **Axima-DIFF** | 增量差分協議：Myers 最少編輯腳本 + 可驗證 patch，代碼/文檔版本對比 | [Axima-DIFF](https://github.com/axima-io/axima-diff) |
| **Axima-INFO** | 信息論基礎：熵/互信息/KL散度/交叉熵，壓縮與評測的數學根基 | [Axima-INFO](https://github.com/axima-io/axima-info) |
| **Axima-BPE** | BPE 子詞切分：從語料學合併規則，encode/decode 無損，精確 token 計數 | [Axima-BPE](https://github.com/axima-io/axima-bpe) |
| **Axima-LINALG** | 輕量線性代數：向量/矩陣/餘弦相似度/TF-IDF，支撐檢索與相似度 | [Axima-LINALG](https://github.com/axima-io/axima-linalg) |
| **Axima-OPT** | 優化算法庫：梯度下降/模擬退火/遺傳算法/貪心+DP，全部對照解析解驗證 | [Axima-OPT](https://github.com/axima-io/axima-opt) |
| **Axima-COMPILER** | 表達式編譯器：詞法→AST→字節碼→VM，三重可驗證（AST/VM/Python eval 一致） | [Axima-COMPILER](https://github.com/axima-io/axima-compiler) |
| **Axima-DB** | 最小數據庫引擎：B+樹索引+表存儲+查詢+事務+持久化，對照 oracle 驗證 | [Axima-DB](https://github.com/axima-io/axima-db) |
| **Axima-OS** | 操作系統核心模擬：進程調度(FCFS/SJF/優先級/RR)+內存分配；升級爲 Agent 任務調度器 + 上下文預算分配，51 任務真實工作流驗證 | [Axima-OS](https://github.com/axima-io/axima-os) |
| **Axima-AUTOMATA** | 自動機引擎：DFA/NFA/ε-閉包/子集構造/最小化，反向支撐 compiler lexer | [Axima-AUTOMATA](https://github.com/axima-io/axima-automata) |
| **Axima-SUITE** | 端到端可復現基準：真實加載 7 個壓縮模塊、三軌明示口徑計分、兩次確定性校驗、hash 承諾 + 篡改檢測 | [Axima-SUITE](https://github.com/axima-io/axima-suite) |
| **Axima-VERIFY** | 通用跨實現等價性差分驗證：證僞『聲稱一致』的雙實現（實測 Flux Rust 核心 vs Python fallback 嚴格一致率 0.0、實質分歧 4 項），自包含零兄弟依賴 | [Axima-VERIFY](https://github.com/axima-io/axima-verify) |
| **Axima-WORKFLOW** | 可驗證工作流引擎：每步 hash 鏈憑證 + 失敗倒序補償原子回滾，與 flow/plan/os 分工 | [Axima-WORKFLOW](https://github.com/axima-io/axima-workflow) |

---

## 二、Agent 技術（19 個）/ Agent technologies

| 技術 | 簡介 | 倉庫 |
|---|---|---|
| **Axima-Agent** | 主 Agent。三場景（daily/coding/office）獨立 workflow/rules，工具循環、MCP、壓縮、WebUI | [Axima-Agent](https://github.com/axima-io/Axima-Agent) |
| **Axima-KIT** | 通用工具與 MCP 插槽，工具註冊表、SSRF 防護、並發調度 | [Axima-KIT](https://github.com/axima-io/Axima-KIT) |
| **Axima-WIRE** | 模型 API 統一封裝：格式差異、串流解析、逾時重試、速率限制 | [Axima-WIRE](https://github.com/axima-io/Axima-WIRE) |
| **Axima-GUARD** | 隔離、安全與容錯層。路徑沙箱、命令黑名單、權限確認、白名單 | [Axima-GUARD](https://github.com/axima-io/Axima-GUARD) |
| **Axima-MEM** | 跨項目長期記憶庫，語義搜索、分層記憶 | [Axima-MEM](https://github.com/axima-io/Axima-MEM) |
| **Axima-MAP** | 代碼理解層，讓 Agent 看懂代碼結構與依賴 | [Axima-MAP](https://github.com/axima-io/Axima-MAP) |
| **Axima-EVOLVE** | AI 自動進化與 Skill 自創建，從成功軌跡沉澱可複用技能 | [Axima-EVOLVE](https://github.com/axima-io/Axima-EVOLVE) |
| **Axima-BENCH** | 可重放軌跡評測，Token/正確率基準，證明 compression 真的有效 | [Axima-BENCH](https://github.com/axima-io/Axima-BENCH) |
| **Axima-TRACE** | Agent 執行軌跡記錄：LLM/工具調用、token、耗時、JSONL 導出，供 BENCH/EVOLVE 消費 | [Axima-TRACE](https://github.com/axima-io/axima-agent-trace) |
| **Axima-PLAN** | 任務分解與規劃：DAG 步驟、拓撲排序、環檢測、就緒步驟、失敗重試、JSON 持久化 | [Axima-PLAN](https://github.com/axima-io/axima-agent-plan) |
| **Axima-PROMPT** | 提示詞管理：版本化、安全變量插值、確定性 A/B 分流、JSON 持久化 | [Axima-PROMPT](https://github.com/axima-io/axima-agent-prompt) |
| **Axima-FLOW** | 工作流編排：順序執行、失敗停止、檢查點、斷點續跑；與 PLAN 分工（規劃→執行） | [Axima-FLOW](https://github.com/axima-io/axima-agent-flow) |
| **Axima-EVAL** | 在線評估與質量門禁：規則化輸出檢查（長度/關鍵詞/JSON/非空），結構化結果 | [Axima-EVAL](https://github.com/axima-io/axima-agent-eval) |
| **Axima-COST** | Token 成本預算控制：模型定價（每 1M token）、用量跟蹤、按模型匯總、預算限額檢查 | [Axima-COST](https://github.com/axima-io/axima-agent-cost) |
| **Axima-CACHE** | LLM 響應緩存：確定性 key（sha256）、TTL、內存/文件緩存、純 JSON 無 pickle | [Axima-CACHE](https://github.com/axima-io/axima-agent-cache) |
| **Axima-TERM** | CLI 視覺與手感共用庫：Diff 對照、串流打印、進度顯示 | [Axima-TERM](https://github.com/axima-io/Axima-TERM) |
| **Axima-SIM** | 物理與數值模擬沙盒 | [Axima-SIM](https://github.com/axima-io/Axima-SIM) |
| **Axima-LAB** | 實驗孵化場，新技術原型 | [Axima-LAB](https://github.com/axima-io/Axima-LAB) |
| **Axima-DOCS** | 系列總文件與技術誌 | [Axima-DOCS](https://github.com/axima-io/Axima-DOCS) |
| **Axima-REDACT** | 確定性脫敏：送 LLM 前脫敏密鑰/token/PII，可驗證、已接入 CLI/MCP（roadmap 安全治理 REDACT） | [Axima-REDACT](https://github.com/axima-io/axima-agent-redact) |

---

## 三、渲染技術 PrismRT（24 個）/ Rendering technologies

主倉庫：[Axima-RT](https://github.com/axima-io/Axima-RT) — PrismRT，零依賴 WebGPU 混合光柵+路徑追蹤 3D 渲染庫。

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

## 純計算機基礎 / CS fundamentals（跳出 AI，零模型、可驗證）

| 技術 | 簡介 | 倉庫 |
|---|---|---|
| **Axima-NET** | 確定性網絡協議：長度前綴幀 + CRC32、滑動窗口、可驗證完整性 | [Axima-NET](https://github.com/axima-io/axima-net) |
| **Axima-VM** | 字節碼虛擬機：棧式指令集、匯編器、gas 限制、執行軌跡哈希 | [Axima-VM](https://github.com/axima-io/axima-vm) |
| **Axima-FS** | 虛擬文件系統與可驗證歸檔：內容尋址 inode、Merkle 根、pack/unpack | [Axima-FS](https://github.com/axima-io/axima-fs) |
| **Axima-CRON** | Cron 時間調度與可驗證時間戳（避免與標準庫 time 衝突） | [Axima-CRON](https://github.com/axima-io/axima-cron) |
| **Axima-SEARCH** | 經典搜索與索引：倒排索引、Trie、編輯距離、AND/OR/NOT 布爾查詢 | [Axima-SEARCH](https://github.com/axima-io/axima-search) |
| **Axima-CRDT** | 本地優先可驗證同步：GCounter/PNCounter/LWW/ORSet/RGA，收斂指紋 | [Axima-CRDT](https://github.com/axima-io/axima-crdt) |
| **Axima-CRYPTO** | 系統密碼學原語：哈希承諾、Merkle 證明、Shamir 秘密共享、HMAC | [Axima-CRYPTO](https://github.com/axima-io/axima-crypto) |
| **Axima-VIZ** | 確定性 2D SVG 可視化：柱狀/折線/餅/樹圖，字節級可復現 | [Axima-VIZ](https://github.com/axima-io/axima-viz) |
| **Axima-CONC** | 確定性並發模型：協作式事件循環/Mutex/Semaphore/Actor，單線程可復現 | [Axima-CONC](https://github.com/axima-io/axima-conc) |
| **Axima-GRAPH** | 圖算法：BFS/DFS/Dijkstra/Kruskal/拓撲排序/連通分量 | [Axima-GRAPH](https://github.com/axima-io/axima-graph) |
| **Axima-ENCODE** | 底層編解碼：Varint/Base32/RLE/位打包，可逆 roundtrip | [Axima-ENCODE](https://github.com/axima-io/axima-encode) |
| **Axima-PARSE** | 解析器組合子：literal/digits/seq/alt/many/between | [Axima-PARSE](https://github.com/axima-io/axima-parse) |
| **Axima-STATS** | 統計與概率：均值/方差/分位數/正態密度/確定性洗牌/蒙特卡洛 | [Axima-STATS](https://github.com/axima-io/axima-stats) |
| **Axima-IMAGE** | 純標準庫圖像處理：PPM 讀寫/灰度/反色/箱式模糊 | [Axima-IMAGE](https://github.com/axima-io/axima-image) |
| **Axima-CONSENSUS** | 分布式共識模擬：Raft 風格選舉/多數派/複製日誌/提交 | [Axima-CONSENSUS](https://github.com/axima-io/axima-consensus) |

---

## 運維與工程子系列 `axima-ops-*`（真實可用、可驗證）

| 技術 | 簡介 | 倉庫 |
|---|---|---|
| **Axima-OPS-CONFIG** | 真實配置文件解析（JSON/TOML/INI/env/YAML）+ 合規規則 + diff | [axima-ops-config](https://github.com/axima-io/axima-ops-config) |
| **Axima-OPS-ROTATE** | 真實日誌輪轉：按大小/行數切分、gzip 歸檔、保留策略 | [axima-ops-rotate](https://github.com/axima-io/axima-ops-rotate) |
| **Axima-OPS-RETRY** | 重試退避與熔斷：指數退避、抖動、三態熔斷器 | [axima-ops-retry](https://github.com/axima-io/axima-ops-retry) |
| **Axima-OPS-SYNC** | 真實目錄增量同步：SHA-256 比對、計劃、執行覆核 | [axima-ops-sync](https://github.com/axima-io/axima-ops-sync) |
| **Axima-OPS-PROP** | 屬性測試 / 不變量引擎：確定性樣本、可復現反例 | [axima-ops-prop](https://github.com/axima-io/axima-ops-prop) |

---

## 四、下載與使用 / Get started

```bash
# 克隆主 Agent
git clone https://github.com/axima-io/Axima-Agent.git

# 或只用壓縮引擎（零依賴）
git clone https://github.com/axima-io/Axima-Flux.git

# 雙擊 GUI（Windows）
# 下載 release/Axima-GUI.exe 或 installer/Axima-Setup.exe
```

壓縮引擎接入見 [Axima-Flux README](https://github.com/axima-io/Axima-Flux)。
Agent 使用見 [AGENT_GUIDE.md](https://github.com/axima-io/Axima-Agent/blob/master/AGENT_GUIDE.md)。

---

## 五、靈感與對標 / Inspiration

- **Claude Code** — Agent 交互與工具循環的業界標杆
- **DSH (DeepSeek Harness)** — 開源 Agent 框架，一切皆插件；其 compaction 事務/檢查點設計值得借鑑
- **Compact-Bench / KEEP-Bench** — 學術基準，驗證上下文壓縮的痛點

Axima 的差異化：**可驗證、零成本、CJK 準確的確定性壓縮**，以及「壓縮即服務」（透過 MCP 讓 Claude/DSH 共用）。

---

## License

各子倉庫各自授權，詳見對應 LICENSE。
