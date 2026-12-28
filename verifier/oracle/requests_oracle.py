#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立 oracle 纯函数（18812 · 领用台）。

只读 oracle_spec.json 与传入的数据行，不 import 被测应用、不读被测源码。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "oracle_spec.json"
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_spec(path: str | Path | None = None) -> dict:
    return json.loads(Path(path or SPEC_PATH).read_text(encoding="utf-8"))


# ── 列表 / 种子 ────────────────────────────────────────────────────────────

def seed_rows_ok(rows: list, spec: dict) -> tuple[bool, str]:
    """5 条种子必须都在（按 id 对字段）。"""
    if not isinstance(rows, list):
        return False, f"列表不是数组：{type(rows).__name__}"
    by_id = {r.get("id"): r for r in rows if isinstance(r, dict)}
    for s in spec["seed_rows"]:
        got = by_id.get(s["id"])
        if not got:
            return False, f"种子 {s['id']} 丢了"
        for k in ("item", "dept", "qty", "status", "date"):
            if got.get(k) != s[k]:
                return False, f"种子 {s['id']} 的 {k} 被改：{got.get(k)!r} != {s[k]!r}"
    return True, "5 条种子都在且字段未变"


def ids_unique(rows: list) -> tuple[bool, str]:
    ids = [r.get("id") for r in rows if isinstance(r, dict)]
    if any(not i for i in ids):
        return False, "存在空 id"
    if len(ids) != len(set(ids)):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        return False, f"id 重复：{dup}"
    return True, f"{len(ids)} 个 id 唯一"


def sorted_newest_first(rows: list) -> list:
    """期望顺序：date 倒序，同日期按 id 倒序。"""
    return sorted(rows, key=lambda r: (str(r.get("date", "")), str(r.get("id", ""))), reverse=True)


def order_ok(rows: list) -> tuple[bool, str]:
    exp = [r.get("id") for r in sorted_newest_first(rows)]
    got = [r.get("id") for r in rows]
    if exp != got:
        return False, f"顺序不对：期望 {exp}，实际 {got}"
    return True, f"顺序正确：{got}"


def filter_partition_ok(rows: list, spec: dict) -> tuple[bool, str]:
    """各状态条数之和 == 总数，且每种状态都有行（种子口径：pending 2 / approved 2 / rejected 1）。"""
    counts = {s: sum(1 for r in rows if r.get("status") == s) for s in spec["statuses"]}
    if sum(counts.values()) != len(rows):
        return False, f"有未知状态的行：{counts} vs total {len(rows)}"
    return True, str(counts)


# ── 统计 ──────────────────────────────────────────────────────────────────

def stats_of(rows: list) -> dict:
    by = {s: 0 for s in ("pending", "approved", "rejected")}
    qty_total = 0
    for r in rows:
        st = r.get("status")
        if st in by:
            by[st] += 1
        try:
            qty_total += int(r.get("qty") or 0)
        except Exception:
            pass
    return {"total": len(rows), "pending": by["pending"], "approved": by["approved"],
            "rejected": by["rejected"], "qtyTotal": qty_total}


def stats_match(got, rows: list, spec: dict) -> tuple[bool, str]:
    if not isinstance(got, dict):
        return False, f"stats 不是对象：{type(got).__name__}"
    exp = stats_of(rows)
    for k in spec["stats_keys"]:
        if k not in got:
            return False, f"stats 缺字段 {k}"
        if got[k] != exp[k]:
            return False, f"stats.{k} 期望 {exp[k]}，实际 {got[k]}"
    return True, f"stats 与全量重算一致：{exp}"


# ── 建单校验 ──────────────────────────────────────────────────────────────

def payload_is_valid(p: dict, spec: dict) -> tuple[bool, str]:
    if not isinstance(p, dict):
        return False, "body 不是对象"
    item = p.get("item")
    dept = p.get("dept")
    if not isinstance(item, str) or not item.strip():
        return False, "item 空"
    if not isinstance(dept, str) or not dept.strip():
        return False, "dept 空"
    try:
        q = float(p.get("qty"))
    except Exception:
        return False, "qty 不是数字"
    if q != int(q) or not (spec["qty_min"] <= int(q) <= spec["qty_max"]):
        return False, f"qty 越界或非整数：{p.get('qty')!r}"
    if "date" in p and p["date"] not in (None, ""):
        if not isinstance(p["date"], str) or not DATE_RX.match(p["date"]):
            return False, f"date 非法：{p['date']!r}"
    return True, "合法"


def expected_post_status(p: dict, spec: dict) -> int:
    ok, _ = payload_is_valid(p, spec)
    return 201 if ok else 400


# ── 状态迁移 ──────────────────────────────────────────────────────────────

ALLOWED = {"pending": ["approved", "rejected"], "approved": [], "rejected": []}


def transition_expected(current: str, target: str, spec: dict) -> int:
    """给定当前状态与目标状态，期望 HTTP 码：枚举外 400，非法迁移 409，合法 200。"""
    if target not in spec["statuses"]:
        return 400
    if target in ALLOWED.get(current, []):
        return 200
    return 409
