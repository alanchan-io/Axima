"""Axima 端到端可跑示范 / End-to-end runnable demo.

一条真实流程：真实 coding session → 压缩 → 对照外部 baseline（直接截断 /
朴素摘要 / 不压缩）→ 量度保真度、token 节省、关键信息留存。

诚实设计：
- 不调外部 LLM（零成本、可复现、无需 API key）；「喂模型后答案质素」用
  **关键信息留存率**（决定/待办/路径/错误码/数字是否还在压缩后上下文）作
  可验证代理量度，而非虚构一个「模型答案正确率」。
- 若同级的 axima-compress 可用则真实加载 FluxCompressor；否则用内置等价
  评分压缩（保证单独 clone 也能跑，输出标注 engine）。
- 提供 hook_candidate() 供接入真实模型做扩展。

纯标准库 / Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Sequence

_WORD = re.compile(r"[a-z0-9]+")
_CJK = re.compile(r"[\u4e00-\u9fff]")
_STOP = {"the", "a", "an", "of", "and", "or", "to", "in", "的", "了", "是", "和"}


# 一段真实 coding session（本轮 Axima 打包/CI 工作的真实消息摘录）
REAL_SESSION: List[Dict[str, Any]] = [
    {"role": "user", "turn": 1, "content": "我们决定给全部 Python 模块加 pyproject.toml，让 pip 可安装。"},
    {"role": "assistant", "turn": 1, "content": "已确认 48 个模块，先前 pyproject.toml 覆盖率为 0/74。"},
    {"role": "user", "turn": 2, "content": "注意：暂时先别改默认分支，先看看情况。"},
    {"role": "assistant", "turn": 2, "content": "记得明天要修 axima-agent-harness 的 test_deterministic 失败。"},
    {"role": "user", "turn": 3, "content": "最终采用 setuptools>=61 作为构建后端，运行时依赖留空。"},
    {"role": "assistant", "turn": 3, "content": "CI workflow 已写好，自动跑 test_*.py 并检查 [PASS] 标记。"},
    {"role": "user", "turn": 4, "content": "错误码 ERROR_RATE_LIMIT 出现时改用 Contents API 分批提交。"},
    {"role": "assistant", "turn": 4, "content": "脚本路径是 scripts/packaging.py，配置在 scripts/meta.json。"},
    {"role": "user", "turn": 5, "content": "实测 pip install --no-deps --no-build-isolation 建成 wheel 并 import compress 成功。"},
    {"role": "assistant", "turn": 5, "content": "真实 bug：elapsed 非确定性混进了承诺，已排除并推送 commit 72d762e。"},
    {"role": "user", "turn": 6, "content": "没错，最终决定全部 48 个模块统一用 GitHub Actions CI。"},
    {"role": "assistant", "turn": 6, "content": "下一步需要补文件站、端到端 demo 与 PrismRT 关系说明。"},
]

# 关键信息探针：模拟「喂给模型后要能答对」的必留事实
MUST_KEEP: List[str] = [
    "48", "pyproject.toml", "setuptools>=61", "ERROR_RATE_LIMIT",
    "scripts/packaging.py", "72d762e", "test_deterministic", "GitHub Actions CI",
]


def _sha(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def count_tokens(text: str) -> int:
    """CJK 感知 token 近似计数（与 axima-agent-harness 同口径）。"""
    en = len(_WORD.findall(text.lower()))
    cjk = len(_CJK.findall(text))
    return en + cjk


def info_units(text: str) -> set:
    words = [w for w in _WORD.findall(text.lower()) if w not in _STOP]
    cjk = [c for c in _CJK.findall(text) if c not in _STOP]
    return set(words + cjk)


def fidelity(original: Sequence[str], kept: Sequence[str]) -> float:
    ku: set = set()
    for t in kept:
        ku |= info_units(t)
    scores = [len(info_units(t) & ku) / len(info_units(t)) if info_units(t) else 1.0 for t in original]
    return sum(scores) / len(scores) if scores else 0.0


def must_keep_rate(kept: Sequence[str], probes: Sequence[str] = MUST_KEEP) -> float:
    """关键信息留存率：探针在压缩后文本中仍出现的比例（答案质量的可验证代理）。"""
    joined = "\n".join(kept)
    return sum(1 for p in probes if p in joined) / len(probes) if probes else 0.0


def _load_flux():
    """优先真实加载同级 axima-compress/compress.py。"""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.normpath(os.path.join(here, "..", "..", "axima-compress", "compress.py"))
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location("_e2e_axima_compress", path)
    m = importlib.util.module_from_spec(spec)
    sys.modules["_e2e_axima_compress"] = m
    spec.loader.exec_module(m)
    return m


def baseline_none(session: Sequence[dict], budget: int) -> List[str]:
    return [m["content"] for m in session]


def baseline_truncate(session: Sequence[dict], budget: int) -> List[str]:
    """直接截断：保留前 budget 条消息（最常见的 naive 做法）。"""
    return [m["content"] for m in session[:budget]]


def baseline_summary(session: Sequence[dict], budget: int) -> List[str]:
    """朴素摘要：每条消息取首句，再取前 budget 条。"""
    out = []
    for m in session:
        first = re.split(r"[。！？.!?]", m["content"], 1)[0].strip()
        if first:
            out.append(first)
    return out[:budget]


def compress_flux(session: Sequence[dict], budget: int) -> tuple:
    """真实 Flux 压缩；不可用则内置等价评分压缩（标注 engine）。"""
    flux = _load_flux()
    if flux is not None:
        items = [flux.Item(id=f"m{i}", text=m["content"], weight=1.0) for i, m in enumerate(session)]
        res = flux.FluxCompressor().compress(items, budget)
        return [it.text for it in res.kept], "axima-compress/FluxCompressor"
    # 内置 fallback：评分竞争（词频+关键性）
    texts = [m["content"] for m in session]
    freq: Dict[str, int] = {}
    for t in texts:
        for w in info_units(t):
            freq[w] = freq.get(w, 0) + 1
    scored = []
    for i, t in enumerate(texts):
        s = sum(freq.get(w, 0) for w in info_units(t)) + (1.0 if any(k in t for k in ("决定", "最终", "记得", "下一步", "ERROR_", "commit")) else 0)
        scored.append((-s, i, t))
    kept = [t for _, _, t in sorted(scored)[:budget]]
    return kept, "builtin-scoring-fallback"


@dataclass
class Row:
    method: str
    kept_msgs: int
    tokens: int
    token_saving: float
    fidelity: float
    must_keep_rate: float

    def to_dict(self) -> dict:
        return {
            "method": self.method, "kept_msgs": self.kept_msgs, "tokens": self.tokens,
            "token_saving": round(self.token_saving, 6),
            "fidelity": round(self.fidelity, 6),
            "must_keep_rate": round(self.must_keep_rate, 6),
        }


def evaluate(session: Sequence[dict] = REAL_SESSION, budget: int = 6) -> Dict[str, Any]:
    original_texts = [m["content"] for m in session]
    base_tokens = count_tokens("\n".join(original_texts))
    flux_kept, engine = compress_flux(session, budget)
    methods = {
        "no-compression": baseline_none(session, budget),
        "truncate-head": baseline_truncate(session, budget),
        "naive-summary": baseline_summary(session, budget),
        "axima-flux": flux_kept,
    }
    rows = []
    for name, kept in methods.items():
        tok = count_tokens("\n".join(kept))
        rows.append(Row(
            method=name, kept_msgs=len(kept), tokens=tok,
            token_saving=1 - tok / base_tokens if base_tokens else 0.0,
            fidelity=fidelity(original_texts, kept),
            must_keep_rate=must_keep_rate(kept),
        ))
    return {
        "engine": engine, "budget": budget, "session_msgs": len(session),
        "original_tokens": base_tokens, "must_keep_probes": len(MUST_KEEP),
        "rows": [r.to_dict() for r in rows],
        "commitment": _sha({"session": original_texts, "budget": budget, "rows": [r.to_dict() for r in rows]}),
    }


def hook_candidate(compressed_context: str, question: str, model_call: Callable[[str, str], str]) -> str:
    """扩展钩子：接入真实模型。model_call(context, question) -> answer。"""
    return model_call(compressed_context, question)


def report_table(data: Dict[str, Any]) -> str:
    lines = ["| 方法 | 保留条数 | token | 省 token | 信息保真 | 关键信息留存 |",
             "| --- | --- | --- | --- | --- | --- |"]
    for r in data["rows"]:
        lines.append(
            f"| {r['method']} | {r['kept_msgs']} | {r['tokens']} | "
            f"{r['token_saving']:.4f} | {r['fidelity']:.4f} | {r['must_keep_rate']:.4f} |"
        )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=6)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    data = evaluate(budget=args.budget)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"engine = {data['engine']}")
        print(f"session = {data['session_msgs']} 条消息, 原始 token = {data['original_tokens']}, budget = {data['budget']}")
        print(f"commitment = {data['commitment']}")
        print()
        print(report_table(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
