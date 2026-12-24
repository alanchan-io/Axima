# axima

本仓库为导航仓库，代码位于以下五个仓库。

## 仓库导航

| 仓库 | 内容 | 测试数据 |
|---|---|---|
| [axima](https://github.com/axima-io/axima) | 导航仓库（本仓库） | — |
| [axima-agent](https://github.com/axima-io/axima-agent) | 主 Agent 及 18 个 Agent 生命周期模块 | [TEST_DATA.md](https://github.com/axima-io/axima-agent/blob/master/TEST_DATA.md) |
| [axima-rt](https://github.com/axima-io/axima-rt) | PrismRT 渲染库及 22 个子模块 | [TEST_DATA.md](https://github.com/axima-io/axima-rt/blob/master/TEST_DATA.md) |
| [axima-core](https://github.com/axima-io/axima-core) | 核心技术与计算机基础，47 个模块 | [TEST_DATA.md](https://github.com/axima-io/axima-core/blob/master/TEST_DATA.md) |
| [axima-ops](https://github.com/axima-io/axima-ops) | 运维与工程：config、rotate、retry、sync、prop | [TEST_DATA.md](https://github.com/axima-io/axima-ops/blob/master/TEST_DATA.md) |

各仓库的 `TEST_DATA.md` 记录了每个测试的内容、实测数字的含义，以及其适用范围与限制。

## 安装

```bash
pip install axima
```

## 链接

- 端到端示范：[E2E_REPORT.md](E2E_REPORT.md)
- 全系列测试报告：[TEST_REPORT.md](TEST_REPORT.md)

## 许可

各仓库采用 MIT 许可，详见对应仓库的 LICENSE 文件。
