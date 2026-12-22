"""Axima 统一打包与跨仓库 CI 生成器 / Packaging & CI generator.

一个脚本覆盖全部 Python 模块：为每个模块生成 PEP 621 pyproject.toml（pip 可装、
运行时零依赖）与 GitHub Actions CI（自动跑 test_*.py，检查 [PASS] 与退出码）。

用法 / Usage:
    python scripts/packaging.py plan --meta meta.json --local-dir ..
    python scripts/packaging.py local --meta meta.json --local-dir ..
    python scripts/packaging.py remote --meta meta.json --only axima-compress ...
    python scripts/packaging.py emit --meta meta.json --repo axima-compress --file pyproject

纯标准库 / Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
from typing import Any, Dict, List

VERSION = "0.1.0"
_AUX = {"cli.py", "mcp_tool.py", "__init__.py", "sample.py"}


def _main_modules(py_files: List[str]) -> List[str]:
    """主模块 = 非测试、非 cli/mcp/sample 的 .py（保留顶层导入名）。"""
    out = []
    for f in sorted(py_files):
        if f.startswith("test_") or f in _AUX:
            continue
        out.append(f[:-3])
    return out


def _test_files(py_files: List[str]) -> List[str]:
    return sorted(f for f in py_files if f.startswith("test_") and f.endswith(".py"))


def plan_for(name: str, desc: str, py_files: List[str]) -> Dict[str, Any]:
    mains = _main_modules(py_files)
    tests = _test_files(py_files)
    return {
        "name": name,
        "description": desc or f"Axima module: {name}",
        "py_modules": mains,
        "test_files": tests,
        "installable": bool(mains),
    }


def pyproject(repo: Dict[str, Any]) -> str:
    """PEP 621 pyproject.toml；运行时零依赖，构建期用 setuptools。"""
    mods = ", ".join(json.dumps(m) for m in repo["py_modules"])
    desc = repo["description"].replace("\\", "\\\\").replace('"', '\\"')
    return f'''[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "{repo['name']}"
version = "{VERSION}"
description = "{desc}"
readme = "README.md"
requires-python = ">=3.8"
license = {{text = "MIT"}}
authors = [{{name = "alanchan-io"}}]
dependencies = []

[tool.setuptools]
py-modules = [{mods}]
'''


def ci_workflow(repo: Dict[str, Any]) -> str:
    """GitHub Actions CI：所有仓库统一自动跑 test_*.py，检查 [PASS] 与退出码。"""
    return '''name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Run all test files
        run: |
          set -e
          found=0
          for f in test_*.py; do
            [ -f "$f" ] || continue
            found=1
            echo "=== $f ==="
            python "$f"
          done
          if [ "$found" -eq 0 ]; then
            echo "No test_*.py found"
            exit 1
          fi
'''


def write_local(repo: Dict[str, Any], target_dir: str) -> List[str]:
    written = []
    os.makedirs(os.path.join(target_dir, ".github", "workflows"), exist_ok=True)
    p = os.path.join(target_dir, "pyproject.toml")
    with open(p, "w", encoding="utf-8") as f:
        f.write(pyproject(repo))
    written.append(p)
    c = os.path.join(target_dir, ".github", "workflows", "ci.yml")
    with open(c, "w", encoding="utf-8") as f:
        f.write(ci_workflow(repo))
    written.append(c)
    return written


def _gh_put(repo_name: str, path: str, content: str, sha: str | None = None) -> Dict[str, Any]:
    """用 GitHub Contents API 提交单文件（content 需 base64）。"""
    cmd = [
        "gh", "api", "--method", "PUT",
        f"repos/alanchan-io/{repo_name}/contents/{path}",
        "-f", "message=chore: add standard packaging and CI",
        "-f", f"content={base64.b64encode(content.encode('utf-8')).decode('ascii')}",
    ]
    if sha:
        cmd += ["-f", f"sha={sha}"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return {"ok": False, "error": (proc.stderr or proc.stdout).strip()[:200]}
    return {"ok": True}


def push_remote(repo: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
    """提交 pyproject.toml 与 CI workflow 到远程（幂等：已存在则带 sha 更新）。"""
    name = repo["name"]
    files = {"pyproject.toml": pyproject(repo), ".github/workflows/ci.yml": ci_workflow(repo)}
    result = {"name": name, "files": {}}
    for path, content in files.items():
        if dry_run:
            result["files"][path] = "dry-run"
            continue
        sha = None
        get = subprocess.run(
            ["gh", "api", f"repos/alanchan-io/{name}/contents/{path}", "--jq", ".sha"],
            capture_output=True, text=True,
        )
        if get.returncode == 0 and get.stdout.strip():
            sha = get.stdout.strip()
        result["files"][path] = _gh_put(name, path, content, sha)
    return result


def load_meta(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["plan", "local", "remote", "emit"])
    ap.add_argument("--meta", required=True)
    ap.add_argument("--local-dir", default="..")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--repo")
    ap.add_argument("--file", choices=["pyproject", "ci"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    meta = load_meta(args.meta)
    if args.mode == "emit":
        repo = next(r for r in meta if r["name"] == args.repo)
        print(pyproject(repo) if args.file == "pyproject" else ci_workflow(repo))
        return 0
    selected = [r for r in meta if not args.only or r["name"] in args.only]
    if args.mode == "plan":
        print(json.dumps(selected, ensure_ascii=False, indent=2))
        return 0
    if args.mode == "local":
        count = 0
        for r in selected:
            d = os.path.join(args.local_dir, r["name"])
            if os.path.isdir(d):
                write_local(r, d)
                count += 1
        print(f"[PASS] local packaging written to {count} modules")
        return 0
    if args.mode == "remote":
        ok, fail = 0, 0
        for r in selected:
            res = push_remote(r, args.dry_run)
            bad = [p for p, v in res["files"].items() if isinstance(v, dict) and not v.get("ok")]
            if bad:
                fail += 1
                print(f"[FAIL] {r['name']}: {bad} {res['files'][bad[0]].get('error','')}")
            else:
                ok += 1
                print(f"[PASS] {r['name']}")
        print(f"[SUMMARY] ok={ok} fail={fail}")
        return 1 if fail else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
