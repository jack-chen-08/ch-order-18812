#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""包体检（18812）：`python3 -m pytest verifier/test_package.py -q` 8 条，客户验收自检用。"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", "__pycache__", ".pytest_cache", ".svelte-kit", "build", ".git"}


def walk(root: Path) -> list[Path]:
    out = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file():
            out.append(p)
    return out


def rel(p: Path) -> str:
    return p.relative_to(PKG).as_posix()


def test_01_required_files_present():
    need = [
        "README.md", "ENVIRONMENT.md", "rubric.md", "SHA256SUMS.txt", ".gitignore",
        "task/TASK.md", "docs/orders/18812.md", "docs/RUBRIC.md", "docs/BLOCKING_CRITERIA.md",
        "docs/SOURCES_AND_LICENSES.md", "docs/VERIFIER_REVIEW.md", "05_license/授权说明.md",
        "verifier/DESIGN.md", "verifier/test_fix_defects.py", "verifier/conftest.py",
        "verifier/oracle/oracle_spec.json", "verifier/fixtures/hidden_cases.json",
        "verifier/mutations/mutants.json", "evidence/INDEX.md", "scripts/run_evidence.py",
        "scripts/run_matrix.py", "scripts/static_precheck.py",
    ]
    missing = [n for n in need if not (PKG / n).exists()]
    assert not missing, f"缺件：{missing}"


def test_02_sha256sums_cover_and_match():
    lines = [L for L in (PKG / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if L.strip()]
    listed = {}
    for L in lines:
        m = re.match(r"^([0-9a-f]{64})  (.+)$", L)
        assert m, f"SHA256SUMS 行格式不对：{L[:80]}"
        listed[m.group(2)] = m.group(1)
    actual = {rel(p) for p in walk(PKG) if rel(p) != "SHA256SUMS.txt"}
    assert set(listed) == actual, (
        f"清单与盘上不一致：漏列 {sorted(actual - set(listed))[:5]}；多列 {sorted(set(listed) - actual)[:5]}")
    bad = []
    for name, want in listed.items():
        got = hashlib.sha256((PKG / name).read_bytes()).hexdigest()
        if got != want:
            bad.append(name)
    assert not bad, f"哈希对不上（改过没重算）：{bad[:5]}"


def test_03_no_build_artifacts():
    bad = [rel(p) for p in PKG.rglob("*")
           if p.is_dir() and p.name in {"__pycache__", ".pytest_cache", ".svelte-kit", "build"}
           and "node_modules" not in p.parts]
    assert not bad, f"包内不该留构建/缓存目录：{bad[:5]}"


def test_04_evidence_baselines_and_matrix():
    ev = PKG / "evidence"
    for n in ("01-initial.txt", "02-empty.txt", "03-reference.txt", "04-variant.txt",
              "05-mutants.txt", "matrix.json", "INDEX.md"):
        assert (ev / n).exists(), f"缺证据文件 evidence/{n}"
    m = json.loads((ev / "matrix.json").read_text(encoding="utf-8"))
    assert m["solution"]["verdict"] == "PASS", f"参考解判定：{m['solution']}"
    assert m["initial"]["verdict"] == "FAIL", f"初始态判定：{m['initial']}"
    assert m["variant"]["verdict"] == "PASS", f"变体判定：{m['variant']}"
    mus = m.get("mutants", [])
    assert len(mus) == 6, f"变异体应 6 条，实际 {len(mus)}"
    assert all(x["verdict"] == "CAUGHT" for x in mus), \
        f"有变异体没被抓：{[x['id'] for x in mus if x['verdict'] != 'CAUGHT']}"


def test_05_mutants_have_targets():
    mj = json.loads((PKG / "verifier" / "mutations" / "mutants.json").read_text(encoding="utf-8"))
    src = (PKG / "verifier" / "test_fix_defects.py").read_text(encoding="utf-8")
    defined = set(re.findall(r"^def (test_\w+)", src, re.M))
    assert len(mj["mutants"]) == 6
    for mu in mj["mutants"]:
        for t in mu["must_fail"]:
            assert t in defined, f"变异体 {mu['id']} 指向了不存在的用例 {t}"


def test_06_oracle_is_independent():
    ver = PKG / "verifier"
    for p in list((ver / "oracle").glob("*.py")) + [ver / "test_fix_defects.py"]:
        t = p.read_text(encoding="utf-8")
        assert "supplydesk" not in t, f"{p.name} 里提到了被测应用包名（疑似耦合）"
        assert "import requests" not in t and "node_modules" not in t
        assert not re.search(r"PKG\s*/\s*['\"]solution['\"]", t) or p.name == "test_fix_defects.py"
    hid = json.loads((ver / "fixtures" / "hidden_cases.json").read_text(encoding="utf-8"))
    assert len(hid["valid"]) == 3 and len(hid["invalid"]) == 4, "隐藏夹具应 3 合法 / 4 非法"


def test_07_test_count_matches_task_doc():
    src = (PKG / "verifier" / "test_fix_defects.py").read_text(encoding="utf-8")
    names = re.findall(r"^def (test_\w+)", src, re.M)
    assert len(names) == 10, f"用例数应 10，实际 {len(names)}"
    task = (PKG / "task" / "TASK.md").read_text(encoding="utf-8")
    for n in names:
        assert n in task, f"TASK.md 没用例 {n}"


def test_08_shell_and_number_consistency():
    m = json.loads((PKG / "evidence" / "matrix.json").read_text(encoding="utf-8"))
    order = (PKG / "docs" / "orders" / "18812.md").read_text(encoding="utf-8")
    ref = (PKG / "evidence" / "03-reference.txt").read_text(encoding="utf-8")
    passed = int(re.findall(r"(\d+) passed", ref)[-1])
    assert f"{passed} passed" in order or str(passed) in order, \
        f"orders 文档里的参考解通过数与 evidence 不一致（evidence {passed} passed）"
    assert m["solution"]["passed_count"] == passed, "matrix.solution.passed_count 与 03-reference 不一致"
    assert "试做" in order and "已知边界" in order, "docs/orders/18812.md 要写模型试做与已知边界"
