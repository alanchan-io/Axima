# Axima

**可驗證的上下文壓縮技術棧 + Agent 生態 + WebGPU 混合渲染引擎 + 運維工程**

Axima 是一個開源技術系列，核心是「**可驗證的確定性上下文壓縮**」——零模型、零成本、多輪不漂移，
並圍繞它建構了完整的 Agent 工具鏈、3D 渲染引擎與運維工程模組。**全系列完全免費**。

> 主倉庫 / Umbrella repo for all Axima projects. 本倉庫只做導航，程式碼在下面四個大倉。

---

## 四大倉導航 / Four repositories

| 大倉 | 內容 | 模組數 | 測試數據說明 |
|---|---|---:|---|
| **[Axima-CORE](https://github.com/axima-io/axima-core)** | 核心技術（Flux/CJK/CLI/RAG/SPEC/compress*）+ 計算機基礎（compiler/db/os/net/vm/fs/graph/search/ds/info/linalg/stats/crypto/crdt/consensus/conc 等） | 47 | [TEST_DATA.md](https://github.com/axima-io/axima-core/blob/master/TEST_DATA.md) |
| **[Axima-AGENT-HUB](https://github.com/axima-io/axima-agent-hub)** | 主 Agent + 18 個 Agent 生命週期模組（plan/flow/kit/wire/mem/bench/evolve/guard/redact/harness/spec 等） | 18 | [TEST_DATA.md](https://github.com/axima-io/axima-agent-hub/blob/master/TEST_DATA.md) |
| **[Axima-RT-HUB](https://github.com/axima-io/axima-rt-hub)** | PrismRT，零依賴 WebGPU 混合光柵 + 路徑追蹤 3D 渲染庫，22 個 ESM/WGSL 子模組（已歸檔） | 22 | [TEST_DATA.md](https://github.com/axima-io/axima-rt-hub/blob/master/TEST_DATA.md) |
| **[Axima-OPS](https://github.com/axima-io/axima-ops)** | 運維與工程（一倉多模組）：config / rotate / retry / sync / prop，真實可用 | 5 | [TEST_DATA.md](https://github.com/axima-io/axima-ops/blob/master/TEST_DATA.md) |

> 四個大倉各自附 `TEST_DATA.md`：逐模組列明「每個測試測甚麼、每個真實數字代表甚麼、能用来做甚麼、不能用来做甚麼」，全部誠實標註口徑與邊界。

---

## 快速開始 / Get started

```bash
# pip 安裝（namespace package，全部 Python 模組共用 axima namespace）
pip install axima
# import axima.compress / axima.config / axima.crdt ...

# 或 clone 單一大倉
git clone https://github.com/axima-io/axima-core.git
```

## 連結 / Links

- **文件站**：[Axima-DOCS](https://github.com/axima-io/Axima-DOCS) · https://axima-io.github.io/Axima-DOCS/
- **PrismRT Live Demo**：https://axima-io.github.io/Axima-RT/ （需瀏覽器支援 WebGPU）
- **個人站**：https://alanchan-io.github.io/
- **端到端示範**：[E2E_REPORT.md](E2E_REPORT.md) — 實測省 51.46% token、Flux 保真 0.6401 高於截斷 0.6293
- **全系列測試報告**：[TEST_REPORT.md](TEST_REPORT.md)
- **關係說明**：[relations.md](https://github.com/axima-io/Axima-DOCS/blob/master/docs/relations.md) · [compatibility.md](https://github.com/axima-io/Axima-DOCS/blob/master/docs/compatibility.md)

## License

各子倉各自授權（MIT），詳見對應 LICENSE。
