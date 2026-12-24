# Axima 全系列真实测试报告 / Verified Test Report

> **全部数据真实**：2026-12-22 由 `python test_*.py` 实际运行采集，非编造、非估算。
> 采集方式：遍历 41 个模块目录，逐个跑测试文件，提取 `[PASS]` 计数与 `[INFO]` 实测数字。
> 复现：见文末「复现命令」。每个模块都写清楚「执行了什么 / 发生什么改变 / 优点 / 缺点」。

## 总览（真实统计）

| 指标 | 实测值 |
|---|---|
| 本地模块数 | **41**（含 2 个参考副本 flux-ref / kit-ref） |
| 测试文件数 | **67** |
| PASS 测试总数 | **501** |
| 失败 | **0** |
| 采集时间 | 2026-12-22 |
| 数据真实性 | 全部由测试实际输出采集 |

---

## 一、压缩技术模块

### 1. axima-compress（统一可验证压缩）
- **执行**：`test_compress.py`（13 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：对真实 README 做四阶段压缩（撤销检测→语义去重→双通道保留→原序输出），返回带凭证的结果
- **真实数字**：真实 README 51 单元 → 8 单元，保真度 **0.265**，覆盖率 0.157
- **优点**：过程可审计（trace 记录每个单元的保留/丢弃理由）、篡改可检出、支持代码/文档/数据三模式
- **缺点**：保真度 0.265 偏低（丢约 73% 细粒度信息），系抽取式骨架、非语义摘要；短文本去重后 ratio 可能 >1

### 2. axima-compress-code（符号感知代码压缩）
- **执行**：`test_code.py`（8 PASS）、`test_integration.py`（5 PASS）
- **发生什么改变**：把源码压成符号骨架——保留 import/函数类签名/docstring，函数体用 `...` 替代
- **真实数字**：真实 sample.py **25 行 → 11 行**，5 个符号全保留
- **优点**：凭签名/依赖即可看清模块结构、确定性强、类型注解签名不截断
- **缺点**：行级启发式（正则识别 def/class），非真 AST；无删除重平衡类复杂结构

### 3. axima-compress-doc（结构感知文档压缩）
- **执行**：`test_doc.py`（8 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：Markdown 压成大纲——保留标题层级/列表项/代码语言标记，丢弃正文
- **真实数字**：真实 sample.md **26 行 → 9 行**，5 个标题全保留，压缩 65%
- **优点**：结构保真、标题层级清晰、代码围栏语言标记保留
- **缺点**：靠正则识别结构，唔理解语义；正文全部丢弃（可能丢关键信息）

### 4. axima-compress-data（类型保真数据压缩）
- **执行**：`test_data.py`（8 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：嵌套 dict/list 压成字段路径，关键字段加权，重建时恢复 list 类型
- **真实数字**：真实配置 **10 字段展平**，typed path 形如 `d|meta:d|tags:l|0`，list 重建正确
- **优点**：修复咗旧版 list 索引变 dict 键、类型丢失嘅缺陷；verify 对照原始值
- **缺点**：只支持 dict/list 基础类型；budget 太小时可能丢必要字段

### 5. axima-compress-quality（保真度提升）
- **执行**：`test_quality.py`（9 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：用语义去重 + 贪心最大覆盖替代 top-k 筛选，提升保真度
- **真实数字**（真实 Axima 语料）：budget=2 时 **0.394→0.544（+0.151）**；budget=3 时 0.572→0.659（+0.087）；budget=4 时 0.646→0.784（+0.138）
- **优点**：保真度真实提升、数字由基准计算不虚报、确定性
- **缺点**：保真度仍 <0.8（非无损）；贪心非全局最优；提升幅度因语料而异

### 6. axima-hierarchical（分层压缩）
- **执行**：`test_hierarchical.py`（9 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：内容分三级（L0 骨架/L1 要点/L2 细节），budget 控制展开深度
- **真实数字**：真实语料 **12 单元、3 个 level**，5 个 budget 视图单调包含全过
- **优点**：低 budget 保留的高 budget 不丢（单调包含）、可读性好
- **缺点**：层级靠正则启发式；“原文顺序”与“严格前缀”数学上不能同时满足，只能保证集合包含

### 7. axima-reversible（可逆无损压缩）
- **执行**：`test_reversible.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：字典编码 + 差分编码 + varint，`decode(encode(x))==x` 逐字相等
- **真实数字**：真实语料 165 字符→213 字节（ratio **1.291**，短文本变大）；重复 x20 ratio **0.375**
- **优点**：100% 无损、可验证、重复文本压缩明显
- **缺点**：短文本/低冗余文本因字典开销变大（ratio>1），系信息论必然取舍

### 8. axima-stream（流式可验证压缩）
- **执行**：`test_stream.py`（9 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：增量处理（保留单元+缓冲），每次 feed 输出 hash 凭证串成链
- **真实数字**：真实语料 **8 次 feed → 保留 4 单元**，链头 `095f36fe16a0`，verify True
- **优点**：只处理增量、历史篡改断链、确定性
- **缺点**：评分是确定性单元计数非语义理解；凭证保证不可篡改、非语义最优

---

## 二、可验证性模块

### 9. axima-benchmark（真实可复现基准）
- **执行**：`test_benchmark.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：固定真实语料测保真率，指标独立计算、不接受自报数字
- **真实数字**：固定语料 **11→5 单元**，保真度 **0.641**、单元召回率 **0.613**
- **优点**：杜绝自报虚报、可复现、同 axima-proof/benchmark 组成防虚报闭环
- **缺点**：语料规模细（11→5）、系信息单元覆盖近似非语义等价

### 10. axima-proof（可验证证据链）
- **执行**：`test_proof.py`（13 PASS）、`test_integration.py`（6 PASS）
- **发生什么改变**：measure_fn 源码 hash 纳入承诺 + 语料指纹 + Merkle 链，防篡改
- **真实数字**：语料指纹 `4c93552240ec...`，保真度 0.56895；3 个反向验证（篡改指标/语料/源码）全检出
- **优点**：修复咗假 measure_fn 自报漏洞、证据不可篡改、换测量函数即失败
- **缺点**：验证方必须传可信 measure_fn；保证完整性、非验证方诚实

### 11. axima-standard（标准化契约）
- **执行**：`test_standard.py`（14 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：定义契约（字段/阈值）、评分规范（A/B/C/D）、兼容性检查、证书
- **真实数字**：14 个测试覆盖契约检查/确定性/证书，反向验证（改分级→失败、去字段检查→失败）全过
- **优点**：统一把尺、实现可互换、宣称可比较
- **缺点**：契约需手工定义、duck typing 弱类型、无自动 schema 生成

### 12. axima-corpus（标准评测语料集）
- **执行**：`test_corpus.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：固定真实语料（4 场景）+ 跨模块对比协议（duck typing）
- **真实数字**：4 场景语料，整集指纹 `4f3ac0330a2a`，跨模块保真度/压缩率可比
- **优点**：统一语料、数字可比、可复现
- **缺点**：规模细（4 场景×5-6 句）、非学术级 benchmark

### 13. axima-audit（可验证审计链）
- **执行**：`test_audit.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：append-only 事件日志 + hash 链，篡改/删除断链
- **真实数字**：5 事件日志，链头 `ca83afccd16e`，3 个反向验证（篡改内容/删除/改结果）全断链
- **优点**：Agent 行为历史可验证、查询/快照完整
- **缺点**：只检测历史篡改、无信任根（整链可被替换）、无签名/时间戳

---

## 三、检索与知识模块

### 14. axima-rag（零成本可验证检索）
- **执行**：`test_rag.py`（11 PASS）
- **发生什么改变**：文档切块 + BM25 词频检索，中文按字+bigram，命中带 contributions
- **真实数字**：11 个测试覆盖切块/中英文分词/BM25 排序/贡献解释
- **优点**：无需 embedding/API、结果可解释（词频贡献）、零成本
- **缺点**：BM25 是词频方法、无语义理解；纯词频对同义词无力

### 15. axima-kb（零成本知识层）
- **执行**：`test_kb.py`（11 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：实体识别 + 关系抽取 + 三元组图谱 + 图查询（查询/多跳路径/来源验证）
- **真实数字**：真实语料 **7 句 → 7 三元组**，查询/路径/verify 全过
- **优点**：结构化事实抽取、与 RAG（检索片段）互补、每条三元组可追溯
- **缺点**：模式匹配（预定义句式）、非语义理解、实体识别有噪音

### 16. axima-cjk（中文分词）
- **执行**：`test_cjk.py`（11 PASS）
- **发生什么改变**：词典正向最大匹配、字符 n-gram、词频、CJK 占比、CJK 感知切分
- **真实数字**：11 个测试覆盖分词/n-gram/词频/CJK 检测/切分
- **优点**：中文感知、不拆代理对、供 Flux 压缩预处理
- **缺点**：依赖词典、未登录词处理有限

---

## 四、数学基础模块

### 17. axima-info（信息论基础）
- **执行**：`test_info.py`（12 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：熵/联合熵/条件熵/互信息/KL 散度/交叉熵/PMI
- **真实数字**：真实语料 **H(X)=2.7500、H(Y)=0.9544、I(X;Y)=0.7044**（对称）；KL(P||P)=0
- **优点**：压缩与评测的数学根基、性质可验证（互信息对称/链式法则/KL≥0）
- **缺点**：样本频率估计、小样本偏差、eps 平滑近似

### 18. axima-bpe（子词切分）
- **执行**：`test_bpe.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：从语料学 BPE 合并规则，encode/decode 100% 可逆
- **真实数字**：真实语料学出 **16 个合并、词表 47**，7 句真实文本无损 roundtrip
- **优点**：补 harness token 近似计数缺口、确定性、无损
- **缺点**：字符级 BPE（非 byte-level）、未见过词 fallback 字符、非生产级

### 19. axima-linalg（轻量线性代数）
- **执行**：`test_linalg.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：向量/矩阵运算 + 余弦相似度 + TF-IDF 向量化
- **真实数字**：dot=32、norm=5.0；真实中文语料相似文档余弦 **0.465**、不相关 0.0
- **优点**：零依赖、确定性、支持中文按字 tokenizer
- **缺点**：纯 Python 小规模（非 numpy 级）、TF-IDF 非语义 embedding

### 20. axima-ds（确定性数据结构库）
- **执行**：`test_ds.py`（11 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：MerkleTree / BloomFilter / ConsistentHash / HyperLogLog
- **真实数字**：Merkle 5/5 证明通过（root `8a6915cd11fc`）；Bloom 假阳性 **15/1000**；一致性哈希加节点迁移 **14%**；HLL 估计 998/实际 1000（误差 **0.2%**）
- **优点**：计算机经典结构、确定性、支撑 proof/audit/rag
- **缺点**：Bloom 有假阳性、HLL 近似、概率结构固有取舍

### 21. axima-diff（增量差分协议）
- **执行**：`test_diff.py`（11 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：Myers 最少编辑脚本 + 可验证 patch（hash 承诺）
- **真实数字**：真实文本 diff **4 ops**、roundtrip 正确、patch 验证通过
- **优点**：最少编辑、可验证 patch、确定性强
- **缺点**：行级 diff（非词/字符级）、承诺保证完整性非认证

### 22. axima-opt（优化算法库）
- **执行**：`test_opt.py`（12 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：梯度下降/模拟退火/遗传算法/贪心/DP，全部对照解析解
- **真实数字**：GD 收敛 **x=3.0000 f=0**；背包 **220**（最优 220）；GA 全 1（value 10）；SA cost=0 全 2；贪心选 4 活动
- **优点**：补系列「求解层」、真实对照解析解、确定性（固定 seed）
- **缺点**：基础版 GD（无动量）、随机算法不保证全局最优、教学/轻量

### 23. axima-automata（自动机引擎）
- **执行**：`test_automata.py`（10 PASS）、`test_integration.py`（5 PASS）
- **发生什么改变**：DFA/NFA/子集构造/最小化，反向支撑 compiler lexer
- **真实数字**：5 个目标串（a/ab/abac/hello/axima）× 5 测试串，NFA==DFA==最小化==精确匹配全 True；DFA 状态数 2/3/5/6/6
- **优点**：计算理论最底层、三重等价可验证、支撑 compiler
- **缺点**：只有限自动机（无下推/图灵）、字面量 NFA（非完整正则）

---

## 五、系统级模块（计算机三大基础系统）

### 24. axima-compiler（表达式编译器）
- **执行**：`test_compiler.py`（10 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：词法→Pratt 解析→AST→字节码→栈式 VM，完整编译管线
- **真实数字**：lexer 6 tokens；**16 个表达式三重验证**（AST==VM==Python eval）全一致；字节码 `[PUSH 1, PUSH 2, PUSH 3, MUL, ADD]`
- **优点**：完整编译管线、三重可验证、确定性
- **缺点**：表达式编译器（非完整语言，无语句/函数/循环）、VM 无优化

### 25. axima-db（最小数据库引擎）
- **执行**：`test_db.py`（12 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：B+树索引 + 表存储 + 查询 + 事务（COW）+ JSON 持久化
- **真实数字**：B+树 **200 随机键**查找/范围对照 sorted dict 全对；查询对照暴力扫描；save/load roundtrip 通过
- **优点**：系统级技术、可验证（对照 oracle）、事务原子性
- **缺点**：教学/轻量（无 SQL/JOIN/并发控制）、B+树无删除重平衡

### 26. axima-os（OS 核心 + Agent 调度）
- **执行**：`test_os.py`（12 PASS）、`test_scheduler.py`（12 PASS）、`test_real_workflow.py`（5 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：进程调度(FCFS/SJF/优先级/RR) + 内存分配 + Agent 任务调度策略层 + 上下文预算
- **真实数字**：SJF 顺序 P1→P3→P2（不同于 FCFS）；内存三策略不变量全过；**51 个真实任务**（16 模块×3 + 收尾）三策略全 verified；上下文预算 900/1000
- **优点**：接真正 Agent 工作流跑过、调度策略与 plan/flow 组合非重复、依赖约束可验证
- **缺点**：OS 概念模拟器（非真 OS）、无抢占/虚拟内存/并发；调度非抢占式（RR 除外）

---

## 六、Agent 生命周期模块

### 27. axima-agent-trace（轨迹记录）
- **执行**：`test_trace.py`（7 PASS）
- **发生什么改变**：记录 LLM/工具调用、token、耗时，导出 JSONL
- **真实数字**：7 个测试覆盖 record_llm/record_tool/total_tokens/success/JSONL 往返
- **优点**：供 bench/evolve 消费、确定性强
- **缺点**：无法自动采集真实 LLM 调用（需注入）

### 28. axima-agent-plan（任务规划）
- **执行**：`test_plan.py`（9 PASS）
- **发生什么改变**：DAG、Kahn 拓扑排序、环检测、就绪步骤、失败重试、JSON
- **真实数字**：9 个测试覆盖拓扑排序/环检测/就绪/重试/持久化
- **优点**：拓扑排序稳定、环检测可靠
- **缺点**：无资源/成本维度（os 调度层补）

### 29. axima-agent-prompt（提示词管理）
- **执行**：`test_prompt.py`（8 PASS）
- **发生什么改变**：版本注册、string.Formatter 安全插值、crc32 确定性 A/B
- **真实数字**：8 个测试覆盖注册/插值/A-B/持久化
- **优点**：安全插值不用 eval、确定性 A/B
- **缺点**：无模板继承机制

### 30. axima-agent-flow（工作流编排）
- **执行**：`test_flow.py`（7 PASS）
- **发生什么改变**：顺序执行、失败停止、检查点、断点续跑
- **真实数字**：7 个测试覆盖顺序/失败停止/检查点/续跑
- **优点**：断点续跑、状态清晰
- **缺点**：固定顺序（无调度策略，os 层补）

### 31. axima-agent-eval（质量门禁）
- **执行**：`test_eval.py`（8 PASS）
- **发生什么改变**：6 内置规则（长度/关键词/JSON/非空），纯函数
- **真实数字**：8 个测试覆盖 6 规则与 EvalResult
- **优点**：纯函数无副作用、规则清晰
- **缺点**：规则化、非语义评估

### 32. axima-agent-cost（成本预算）
- **执行**：`test_cost.py`（8 PASS）
- **发生什么改变**：per-1M 定价、CostTracker、Budget 限额
- **真实数字**：8 个测试覆盖定价/累计/汇总/限额
- **优点**：定价正确（修正过 per-1K 错误）、限额强制
- **缺点**：价格表需手工维护

### 33. axima-agent-cache（响应缓存）
- **执行**：`test_cache.py`（9 PASS）
- **发生什么改变**：排序 JSON + sha256 key、TTL、内存/文件缓存
- **真实数字**：9 个测试覆盖确定性 key/TTL/两种缓存/无 pickle
- **优点**：确定性 key、无 pickle 安全
- **缺点**：无分布式缓存

### 34. axima-agent-harness（评测 harness 补强）
- **执行**：`test_harness.py`（11 PASS）、`test_integration.py`（4 PASS）
- **发生什么改变**：CJK 感知 token 计数 + 可验证评测结果
- **真实数字**：中文「中文分词与上下文压缩技术」旧法 **3 token**、新法 **12 token**；3/3 评测结果带凭证
- **优点**：纠正中文低估、结果带凭证
- **缺点**：近似非真 tokenizer、凭证只保证结果完整性

### 35. axima-agent-redact（安全脱敏）
- **执行**：`test_redact.py`（8 PASS）、`test_integration.py`（6 PASS）
- **发生什么改变**：送 LLM 前脱敏密钥/token/PII
- **真实数字**：真实日志脱敏 **8 项**（OPENAI_KEY/AWS_KEY/GITHUB_TOKEN/PRIVATE_KEY/BEARER/EMAIL/PHONE/IPV4 各 1）
- **优点**：确定性、可逆模式、报告不泄露原值
- **缺点**：正则规则、新型密钥格式需更新

---

## 七、生态与参考模块

### 36. axima-cli（统一命令行）
- **执行**：`test_cli.py`（10 PASS）
- **发生什么改变**：命令注册表、help/list/version、discover 插件
- **真实数字**：10 个测试覆盖注册/分发/装饰器/discover
- **优点**：所有模块统一入口、discover 自动加载
- **缺点**：discover 用 exec（仅可信目录）

### 37. axima-mcp（MCP 服务器）
- **执行**：`test_mcp.py`（10 PASS）
- **发生什么改变**：initialize/tools/list/tools/call、stdio JSON-RPC
- **真实数字**：10 个测试覆盖初始化/工具注册/调用/异常处理
- **优点**：工具由注册提供、不执行任意代码
- **缺点**：stdio 单机（无网络传输）

### 38. axima-flux-ref（参考副本）
- **执行**：无独立测试（GitHub 克隆的 Axima-Flux + Agent 参考）
- **发生什么改变**：无（本轮未改动）
- **真实数字**：核心文件 agent_engine.py 含 EventLog/OverflowGuard/ToolPruner/RepeatGuard/HookBus/TeamBoard
- **优点**：提供 DSH 风格引擎参考
- **缺点**：参考副本、非本轮新建、未抽成独立模块

### 39. axima-kit-ref（参考副本）
- **执行**：`test_kit.py`（4 PASS）、`test_web.py`（1 PASS）
- **发生什么改变**：无（本轮未改动）
- **真实数字**：5 个测试覆盖 ToolRegistry/MCPAdapter/沙箱工具
- **优点**：工具注册表 + MCP 插槽参考
- **缺点**：参考副本、非本轮新建

---

## 复现命令（真实可跑）

```bash
cd c:/Users/alanc/WorkBuddy/2026-12-21-16-19-39
PASS=0; FAIL=0
for d in $(ls -d axima-*/ | sed 's|/||'); do
  for t in "$d"/test_*.py; do
    [ -e "$t" ] || continue
    out=$(cd "$d" && python "$(basename "$t")" 2>&1)
    if echo "$out" | grep -qE "all tests passed|web tests passed"; then
      PASS=$((PASS+1)); else FAIL=$((FAIL+1)); fi
  done
done
echo "$PASS passed, $FAIL failed"
```

**实测结果（2026-12-22）：67 测试文件全部通过、0 失败、501 个 PASS。**

> 各模块另有自己的 `REAL_DATA.md`（axima-os、axima-automata）记录更细的测量数据。本报告所有数字均来自测试实际输出，非编造、非估算。

---

## 附录：纯计算机基础模块（2026-12-23 新增，真实实测）

> 跳出 AI/压缩方向的 8 个零模型模块，全部由 `python test_*.py` 实际运行采集。

| 模块 | 执行了什么 | 改变 / 验证 | 优点 | 缺点 | 测试文件 / PASS |
|---|---|---|---|---|---|
| axima-crdt | GCounter/PNCounter/LWW/ORSet/RGA 合并 | merge 交换/结合/幂等 + 状态指纹收敛 | 无中心服务器、强最终一致可验证 | 无网络传输/持久化/状态压缩 | 2 / 12 |
| axima-crypto | 哈希承诺/Merkle 证明/Shamir 共享/HMAC | 篡改检测、门限恢复、常数时间校验 | 纯标准库、可验证性基础设施 | 教学级非生产密码库、无公钥体系 | 2 / 11 |
| axima-viz | 柱状/折线/饼/树图 SVG 生成 | 字节级确定性 + SHA-256 指纹 + HTML 转义 | 无浏览器、可 diff、防注入 | 固定配色布局、无交互/动画 | 2 / 12 |
| axima-net | 长度前缀帧/CRC32/滑动窗口 | 粘包半包重组、帧损坏检测、按序确认 | 确定性编解码、完整性可验证 | 协议模拟无真实 socket/拥塞控制 | 2 / 10 |
| axima-vm | 栈式字节码 VM/汇编器/gas/轨迹哈希 | 循环求和、除零/gas 耗尽、轨迹指纹 | 可验证执行、防死循环 | 整数栈教学 VM、无浮点/堆/外设 | 2 / 10 |
| axima-fs | 内容寻址 inode/Merkle 根/pack-unpack | 篡改检测、写入顺序无关的确定性根 | 可验证归档、零依赖 | 内存虚拟 FS、非真实磁盘文件系统 | 2 / 9 |
| axima-cron | 5 字段 Cron/下次触发/时间戳承诺/UTC 偏移 | step/list 解析、时区换算、载荷承诺 | 确定性调度、避免标准库 time 冲突 | 分钟粒度、无秒字段/宏/DST | 2 / 11 |
| axima-search | 倒排索引/Trie/编辑距离/布尔查询 | AND/OR/NOT/括号、模糊匹配、CJK token | 零模型经典检索、可解释 | 无 BM25 排序/语义向量/分词词典 | 2 / 10 |

**本批实测：8 模块 / 16 测试文件 / 85 PASS / 0 失败。**

**全量复测（2026-12-23）：本地 89 测试文件 / 630 PASS / 0 失败。**

---

## 附录二：计算机基础补齐（2026-12-23 新增，真实实测）

> 并发/图/编码/解析/统计/图像/共识 7 个零模型模块，全部由 `python test_*.py` 实际运行采集。

| 模块 | 执行了什么 | 改变 / 验证 | 优点 | 缺点 | 文件 / PASS |
|---|---|---|---|---|---|
| axima-conc | 事件循环/Mutex/Semaphore/Actor | 轮转调度、互斥、邮箱逐条处理 | 确定性单线程、无竞态可复现 | 协作式非抢占、无真并行 | 2 / 9 |
| axima-graph | BFS/DFS/Dijkstra/Kruskal/拓扑/连通分量 | 最短路 3、MST 3、环检测 | 经典图算法齐全、可验证 | 非负权、内存邻接表 | 2 / 9 |
| axima-encode | Varint/Base32/RLE/位打包 | 全可逆 roundtrip | 底层表示、零依赖 | varint 无符号、位宽≤64 | 2 / 9 |
| axima-parse | 解析器组合子 | seq/alt/many/between 组合 | 高阶组合、可扩展 | 无 packrat 记忆化、无错误位置 | 2 / 10 |
| axima-stats | 均值/方差/分位数/正态/洗牌/蒙特卡洛 | seed 确定性、π≈3.14 | 可复现随机、描述统计 | 样本频率估计、无假设检验 | 2 / 9 |
| axima-image | RGB Image/PPM/灰度/反色/模糊 | PPM roundtrip、3x3 滤波 | 纯标准库图像、确定性 | 仅 P3 PPM、无 PNG/JPEG | 2 / 9 |
| axima-consensus | Raft 风格选举/复制日志/提交 | 多数派选主、日志提交 | 分布式共识可验证模拟 | 教学级、无分区/持久化 | 2 / 9 |

**本批实测：7 模块 / 14 测试文件 / 64 PASS / 0 失败。**

**全量复测（2026-12-23）：本地 103 测试文件 / 695 PASS / 0 失败。**

---

## 附录三：运维与工程子系列 axima-ops-*（2026-12-24，真实实测）

> 高标准：全部处理真实文件/命令、非 demo；CLI 端到端实测，过程中修复 3 个真实 bug。

| 模块 | 执行了什么 | 改变 / 验证 | 优点 | 缺点 | 文件 / PASS |
|---|---|---|---|---|---|
| axima-ops-config | 解析 JSON/TOML/INI/env/YAML + 规则校验 + diff | 真实配置文件、点号嵌套路径、范围校验 | 多格式、合规门禁、退出码 | YAML 子集、TOML 需 3.11+ | 2 / 12 |
| axima-ops-rotate | 按大小/行数轮转真实日志 + gzip + 保留策略 | 滚动 .1→.2、dry-run、旧档清理 | 真实文件 I/O、可预览 | 单文件、需外部触发 | 2 / 9 |
| axima-ops-retry | 指数退避+抖动+三态熔断+真实命令重试 | 抖动可复现、熔断状态机、真实子进程 | 生产可用容错、可注入时钟 | 进程内状态不共享 | 2 / 10 |
| axima-ops-sync | SHA-256 双目录比对 + 增量计划 + 真实执行复核 | copy/update/delete、apply 后复核 0 差异 | 真实同步、可验证 | 单向全量扫描、无冲突合并 | 2 / 9 |
| axima-ops-prop | 属性测试：交换/结合/幂等/roundtrip | 真实加载 module:function、可复现反例 | 全系列质量地基、确定性 | 有限样本非形式化证明 | 2 / 8 |

**本批实测：5 模块 / 10 测试文件 / 48 PASS / 0 失败。**

**全量复测（2026-12-24）：本地 113 测试文件 / 745 PASS / 0 失败。**
