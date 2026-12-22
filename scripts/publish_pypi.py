"""PyPI 一键发布脚本 / One-click PyPI publish.

前置：提供 PyPI API token（二选一）：
  - 环境变量 TWINE_PASSWORD=<pypi-token>（username 固定 __token__）
  - 或 ~/.pypirc 配好 [pypi]

用法：
  python scripts/publish_pypi.py build     # 构建全部 wheel 到 dist_pypi/
  python scripts/publish_pypi.py check     # twine check
  python scripts/publish_pypi.py upload    # 上传（需 token）
  python scripts/publish_pypi.py --only axima-compress upload

纯标准库（调用 subprocess 执行 twine/build）。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PARENT = os.path.dirname(ROOT)
DIST = os.path.join(ROOT, "dist_pypi")


def _meta():
    with open(os.path.join(HERE, "meta.json"), encoding="utf-8") as f:
        return json.load(f)


def build(only):
    os.makedirs(DIST, exist_ok=True)
    ok = fail = 0
    for r in _meta():
        if only and r["name"] not in only:
            continue
        d = os.path.join(PARENT, r["name"])
        if not os.path.isdir(d):
            continue
        p = subprocess.run(
            [sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", DIST],
            cwd=d, capture_output=True, text=True,
        )
        if p.returncode == 0:
            ok += 1
        else:
            fail += 1
            print(f"[FAIL build] {r['name']}: {(p.stderr or p.stdout).strip()[:150]}")
    print(f"[build] ok={ok} fail={fail} -> {DIST}")
    return 1 if fail else 0


def check(only=None):
    import glob
    wheels = glob.glob(os.path.join(DIST, "*.whl"))
    if not wheels:
        print("[check] no wheels, run build first")
        return 1
    p = subprocess.run([sys.executable, "-m", "twine", "check"] + wheels, capture_output=True, text=True)
    print(p.stdout or p.stderr)
    return p.returncode


def upload(only):
    import glob
    wheels = glob.glob(os.path.join(DIST, "*.whl"))
    if only:
        wheels = [w for w in wheels if any(f"{n.replace('-', '_')}-" in os.path.basename(w) for n in only)]
    if not wheels:
        print("[upload] no wheels, run build first")
        return 1
    token = os.environ.get("TWINE_PASSWORD") or os.environ.get("PYPI_TOKEN")
    env = os.environ.copy()
    if token:
        env["TWINE_USERNAME"] = "__token__"
        env["TWINE_PASSWORD"] = token
    if not env.get("TWINE_USERNAME") and not os.path.exists(os.path.expanduser("~/.pypirc")):
        print("[upload] 缺 PyPI token：请设 TWINE_PASSWORD=<pypi-token> 或配置 ~/.pypirc")
        return 2
    p = subprocess.run(
        [sys.executable, "-m", "twine", "upload", "--non-interactive"] + wheels,
        capture_output=True, text=True, env=env,
    )
    print(p.stdout or p.stderr)
    return p.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["build", "check", "upload"])
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    return {"build": build, "check": check, "upload": upload}[args.action](args.only)


if __name__ == "__main__":
    raise SystemExit(main())
