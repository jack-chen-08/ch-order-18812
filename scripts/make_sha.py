#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成包根 SHA256SUMS.txt（逐文件，排除 node_modules / 构建产物 / 缓存 / 自身）。

用法：cd <包根> && python3 scripts/make_sha.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
SKIP_DIR = {"node_modules", "__pycache__", ".pytest_cache", "build", ".svelte-kit", ".git", ".venv", "venv"}
SKIP_NAME = {"SHA256SUMS.txt"}


def main() -> int:
    lines = []
    for p in sorted(PKG.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(PKG)
        if any(part in SKIP_DIR for part in rel.parts):
            continue
        if p.name in SKIP_NAME:
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        lines.append(f"{h}  {rel.as_posix()}")
    (PKG / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"SHA256SUMS.txt: {len(lines)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
