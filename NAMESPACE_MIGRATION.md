# Axima Namespace Package 迁移说明

## 问题（用户指出，实测确认）
旧打包用通用顶层模块名：`axima-mcp` 装出 `mcp.py`（与真正 MCP SDK 撞名）、`axima-compress` 装出 `compress.py`、`axima-kb` 装出 `kb.py`。风险：
- `mcp.py` 撞名会搞乱别人环境；
- 同时装多个 Axima 模块，通用名互相覆盖（实测 5 组撞名：`scheduler` / `stream` / `trace` / `axima_cli` / `compress_mcp_server`）；
- `axima-cli` 旧 `py-modules = []`，pip 装完什么都没有——「48/48 可装」有水分。

## 方案
全部改为 **axima namespace package**：
- 安装后只有 `axima/` 包（`axima.compress` / `axima.kb` / `axima.mcp` …），**顶层通用名绝不入 wheel**；
- 纯标准库 PEP517 backend（`backend.py`，`requires=[]`，连 setuptools 都不需），只打 `axima/` 目录；
- 本地 clone 保留顶层兼容 shim（`from compress import X` 仍能跑，现有测试/集成零改动）；
- `axima-cli` 纳入 `axima.cli`，不再是空壳。

## 实测（真实运行）
| 检查 | 结果 |
| --- | --- |
| 本地全量测试（39 模块） | 39/39 通过，零回归 |
| `pip install axima-compress` 后顶层 .py | 无（撞名解决） |
| `pip install axima-compress` + `axima-kb` 共存 | 两者都可 import，不覆盖 |
| `import mcp` 撞 MCP SDK | 无顶层 mcp.py，不撞 |
| 本地 `import compress`（含私有名、dataclass） | 正常（兼容 shim） |

## 用法
```bash
# 安装（可同时装多个，互不覆盖）
pip install git+https://github.com/alanchan-io/axima-compress.git
pip install git+https://github.com/alanchan-io/axima-kb.git

# 代码里用 namespace
import axima.compress
import axima.kb
```

## 生成器
`scripts/packaging.py` 的 `migrate-local` / `migrate-remote` 一键生成 `pyproject.toml` + `backend.py` + `axima/` 包 + 兼容 shim，覆盖全部 48 模块。

## 下一步（用户 roadmap）
命名冲突修好后，才上 PyPI 与打 release tag。
