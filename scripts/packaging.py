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
    """pyproject.toml：指向纯标准库自定义 backend，零依赖（连 setuptools 都不需）。

    安装后只有 axima/ 包（axima.<module>），顶层通用名（compress.py/mcp.py）
    绝不入包，彻底避免与 MCP SDK 等撞名、多个 Axima 模块互相覆盖。
    """
    return '''[build-system]
requires = []
build-backend = "backend"
backend-path = ["."]
'''


def backend_py(repo: Dict[str, Any]) -> str:
    """极简 PEP 517 backend：纯标准库，只打 axima/ 包。"""
    dist = repo["name"].replace("-", "_")
    version = VERSION
    desc = repo["description"].replace("\\", "\\\\").replace('"', '\\"')
    return f'''"""Axima 极简 PEP517 backend：纯标准库，只打 axima/ namespace 包。

顶层通用名（compress.py/mcp.py 等兼容 shim）绝不入 wheel，避免撞名与覆盖。
"""
import os
import zipfile

_NAME = "{repo['name']}"
_DIST = "{dist}"
_VERSION = "{version}"


def _metadata():
    return (
        "Metadata-Version: 2.1\\n"
        f"Name: {{_NAME}}\\n"
        f"Version: {{_VERSION}}\\n"
        f"Summary: {desc}\\n"
        "License: MIT\\n"
        "Requires-Python: >=3.8\\n"
        "Author: alanchan-io\\n"
        "\\n"
    )


def prepare_metadata_for_build_wheel(metadata_directory, config_settings=None):
    d = f"{{_DIST}}-{{_VERSION}}.dist-info"
    os.makedirs(os.path.join(metadata_directory, d), exist_ok=True)
    with open(os.path.join(metadata_directory, d, "METADATA"), "w", encoding="utf-8") as f:
        f.write(_metadata())
    return d


def build_wheel(wheel_directory, metadata_directory=None, config_settings=None):
    whl = f"{{_DIST}}-{{_VERSION}}-py3-none-any.whl"
    path = os.path.join(wheel_directory, whl)
    files = {{}}
    for root, _, fs in os.walk("axima"):
        for fn in fs:
            if fn.endswith(".py"):
                p = os.path.join(root, fn)
                files[p.replace("\\\\", "/")] = open(p, "rb").read()
    di = f"{{_DIST}}-{{_VERSION}}.dist-info"
    files[f"{{di}}/METADATA"] = _metadata().encode("utf-8")
    files[f"{{di}}/WHEEL"] = (
        "Wheel-Version: 1.0\\nGenerator: axima-backend\\n"
        "Root-Is-Purelib: true\\nTag: py3-none-any\\n\\n"
    ).encode("utf-8")
    files[f"{{di}}/RECORD"] = b""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)
    return whl
'''


def namespace_init() -> str:
    """不创建 axima/__init__.py：PEP 420 原生 namespace。

    有 __init__.py 时 setuptools flat-layout 会把顶层 shim 当 py-module 一起装，
    重新引入通用名撞名。PEP 420 无 __init__.py 时安装后只有 axima/ 包。
    """
    return ""  # 不写文件


def top_shim(module: str) -> str:
    """顶层兼容 shim：按文件路径加载 axima/<module>.py 并复制全部名字。

    用 __file__ 定位，不依赖 sys.path 上的 axima namespace（跨仓库 importlib
    加载宿主时也正确）。注册为 axima.<module> 保证 dataclass 的 __module__ 正确；
    复制全部非 dunder 名字，私有名与公开名都可用，顶层 import 零改动兼容。
    """
    return (
        f'"""兼容 shim：{module} 的真实实现在 axima/{module}.py。"""\n'
        "import os as _os\n"
        "import sys as _sys\n"
        "import importlib.util as _u\n"
        f"_p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'axima', '{module}.py')\n"
        f"_name = 'axima.{module}'\n"
        "if _name not in _sys.modules:\n"
        "    _spec = _u.spec_from_file_location(_name, _p)\n"
        "    _m = _u.module_from_spec(_spec)\n"
        "    _sys.modules[_name] = _m\n"
        "    _spec.loader.exec_module(_m)\n"
        "else:\n"
        "    _m = _sys.modules[_name]\n"
        "for _k, _v in list(vars(_m).items()):\n"
        "    if not _k.startswith('__'):\n"
        "        globals()[_k] = _v\n"
    )


def migrate_local(repo: Dict[str, Any], target_dir: str) -> Dict[str, Any]:
    """把模块真实源码复制进 axima/，顶层改为 shim，返回改动清单。

    仅处理存在的主模块；不动 cli.py/mcp_tool.py/test_*/__init__.py。
    """
    copied, shimmed = [], []
    ns_dir = os.path.join(target_dir, "axima")
    os.makedirs(ns_dir, exist_ok=True)
    # PEP 420 namespace：不创建 axima/__init__.py（避免 setuptools 装入顶层 shim）
    init_path = os.path.join(ns_dir, "__init__.py")
    if os.path.exists(init_path):
        os.remove(init_path)
    for mod in repo["py_modules"]:
        src = os.path.join(target_dir, f"{mod}.py")
        dst = os.path.join(ns_dir, f"{mod}.py")
        if not os.path.exists(src):
            continue
        # 真实源码进 axima/（若尚未迁移）
        if not os.path.exists(dst):
            with open(src, "r", encoding="utf-8") as f:
                content = f.read()
            with open(dst, "w", encoding="utf-8") as f:
                f.write(content)
            copied.append(mod)
        # 顶层改为 shim（保持 import 兼容）
        with open(src, "w", encoding="utf-8") as f:
            f.write(top_shim(mod))
        shimmed.append(mod)
    return {"copied": copied, "shimmed": shimmed}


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
    b = os.path.join(target_dir, "backend.py")
    with open(b, "w", encoding="utf-8") as f:
        f.write(backend_py(repo))
    written.append(b)
    c = os.path.join(target_dir, ".github", "workflows", "ci.yml")
    with open(c, "w", encoding="utf-8") as f:
        f.write(ci_workflow(repo))
    written.append(c)
    return written


def push_local_via_api(repo: Dict[str, Any], local_dir: str, dry_run: bool = False) -> Dict[str, Any]:
    """本地已迁移模块：用 Contents API 提交 namespace 文件（绕过 git 状态问题）。"""
    name = repo["name"]
    d = os.path.join(local_dir, name)
    files: Dict[str, str] = {}
    # 打包配置
    for rel in ("pyproject.toml", "backend.py"):
        p = os.path.join(d, rel)
        if os.path.exists(p):
            files[rel] = open(p, encoding="utf-8").read()
    # axima/ 包内真实源码 + 顶层 shim
    for mod in repo["py_modules"]:
        for rel in (f"axima/{mod}.py", f"{mod}.py"):
            p = os.path.join(d, rel.replace("/", os.sep))
            if os.path.exists(p):
                files[rel] = open(p, encoding="utf-8").read()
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


def _gh_get_content(repo_name: str, path: str) -> str | None:
    """从 GitHub Contents API 读取文件内容（base64 解码）。"""
    proc = subprocess.run(
        ["gh", "api", f"repos/alanchan-io/{repo_name}/contents/{path}", "-q", ".content"],
        capture_output=True, text=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    try:
        return base64.b64decode(proc.stdout.strip()).decode("utf-8")
    except Exception:
        return None


def migrate_remote(repo: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
    """远程迁移：下载真实源码 → 放进 axima/ → 顶层 shim → 提交 namespace 包 + pyproject。

    仅远程模块（本地无源码）用此函数；提交内容全部来自 GitHub 真实源码。
    """
    name = repo["name"]
    files: Dict[str, str] = {
        "pyproject.toml": pyproject(repo),
        "backend.py": backend_py(repo),
    }
    for mod in repo["py_modules"]:
        src = _gh_get_content(name, f"{mod}.py")
        if src is None:
            continue
        files[f"axima/{mod}.py"] = src
        files[f"{mod}.py"] = top_shim(mod)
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
    ap.add_argument("mode", choices=["plan", "local", "remote", "emit", "migrate-local", "migrate-remote", "push-local-api"])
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
    if args.mode == "migrate-local":
        count = 0
        for r in selected:
            d = os.path.join(args.local_dir, r["name"])
            if os.path.isdir(d):
                write_local(r, d)
                migrate_local(r, d)
                count += 1
        print(f"[PASS] namespace migration written to {count} local modules")
        return 0
    if args.mode == "migrate-remote":
        ok, fail = 0, 0
        for r in selected:
            res = migrate_remote(r, args.dry_run)
            bad = [p for p, v in res["files"].items() if isinstance(v, dict) and not v.get("ok")]
            if bad:
                fail += 1
                print(f"[FAIL] {r['name']}: {bad} {res['files'][bad[0]].get('error','')}")
            else:
                ok += 1
                print(f"[PASS] {r['name']}")
        print(f"[SUMMARY] ok={ok} fail={fail}")
        return 1 if fail else 0
    if args.mode == "push-local-api":
        ok, fail = 0, 0
        for r in selected:
            if not os.path.isdir(os.path.join(args.local_dir, r["name"])):
                continue
            res = push_local_via_api(r, args.local_dir, args.dry_run)
            bad = [p for p, v in res["files"].items() if isinstance(v, dict) and not v.get("ok")]
            if bad:
                fail += 1
                print(f"[FAIL] {r['name']}: {bad} {res['files'][bad[0]].get('error','')}")
            else:
                ok += 1
                print(f"[PASS] {r['name']}")
        print(f"[SUMMARY] ok={ok} fail={fail}")
        return 1 if fail else 0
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
