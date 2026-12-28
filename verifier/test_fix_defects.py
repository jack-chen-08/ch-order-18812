#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""18812 验证器：领用台 · 缺陷修复（SvelteKit 全栈）。

判据全部落在「真进程 + 真 HTTP + 真浏览器」上，不读被测源码（源码写法随便，行为对就行）。
用例按文件顺序共享同一个服务与同一个 DATA_DIR 卷，断言全部用「相对当前状态」口径。
"""
from __future__ import annotations

import json
import re

import pytest

from conftest import PKG
from oracle.requests_oracle import (
    expected_post_status,
    filter_partition_ok,
    ids_unique,
    load_spec,
    order_ok,
    payload_is_valid,
    seed_rows_ok,
    stats_match,
    stats_of,
    transition_expected,
)

SPEC = load_spec()
HIDDEN = json.loads((PKG / "verifier" / "fixtures" / "hidden_cases.json").read_text(encoding="utf-8"))


def _all(app):
    code, data = app.json("/api/requests")
    assert code == 200, f"GET /api/requests 返回 {code}"
    assert isinstance(data, list), f"/api/requests 不是数组：{type(data).__name__}"
    return data


def _stat_from_html(html: str, key: str) -> int:
    m = re.search(r'data-testid="stat-%s"[^>]*>[^<]*?(\d+)' % key, html)
    assert m, f"页面里找不到 data-testid=stat-{key} 的数字"
    return int(m.group(1))


# ── 0. 回归：原有功能还得在 ────────────────────────────────────────────────

def test_01_regression_page_and_seed(app):
    code, html = app.get("/")
    assert code == 200, f"GET / 返回 {code}（根路径要能打开）"
    assert SPEC["page_h1"] in html, f"首页少了标题「{SPEC['page_h1']}」"
    rows = _all(app)
    ok, why = seed_rows_ok(rows, SPEC)
    assert ok, why
    ok, why = ids_unique(rows)
    assert ok, why


# ── 1. D1：列表顺序 ────────────────────────────────────────────────────────

def test_02_d1_list_order_newest_first(app):
    rows = _all(app)
    ok, why = order_ok(rows)
    assert ok, "D1 排序：列表应按 date 倒序、同日期 id 倒序 —— " + why

    # 同一天连建两条：id 大的必须排在前面
    code1, r1 = app.post_json("/api/requests", {"item": "同日A", "dept": "研发部", "qty": 1, "date": "2026-12-27"})
    code2, r2 = app.post_json("/api/requests", {"item": "同日B", "dept": "研发部", "qty": 1, "date": "2026-12-27"})
    assert code1 == 201 and code2 == 201, f"建单失败：{code1}/{code2} {r1} {r2}"
    rows2 = _all(app)
    ok, why = order_ok(rows2)
    assert ok, "D1 排序（同日期）：" + why
    assert rows2[0]["id"] == r2["id"] and rows2[1]["id"] == r1["id"], \
        f"同一天新建的两条应 id 大的在前，实际前两条：{[x['id'] for x in rows2[:2]]}"


# ── 2. D2：状态筛选 ────────────────────────────────────────────────────────

def test_03_d2_status_filter(app):
    rows = _all(app)
    ok, why = filter_partition_ok(rows, SPEC)
    assert ok, "状态分区：" + why
    seen_total = 0
    for st in SPEC["statuses"]:
        code, part = app.json(f"/api/requests?status={st}")
        assert code == 200 and isinstance(part, list), f"GET ?status={st} 返回 {code}"
        assert all(r.get("status") == st for r in part), f"?status={st} 混进了别的状态：{part[:3]}"
        exp = sum(1 for r in rows if r["status"] == st)
        assert len(part) == exp, f"?status={st} 期望 {exp} 条，实际 {len(part)} 条"
        seen_total += len(part)
    assert seen_total == len(rows), f"三种筛选条数之和 {seen_total} != 全量 {len(rows)}"

    # 页面 ?status=pending 只渲染待审批；页头统计仍是全量
    pending_n = sum(1 for r in rows if r["status"] == "pending")
    code, html = app.get("/?status=pending")
    assert code == 200, f"GET /?status=pending 返回 {code}"
    lis = re.findall(r'data-id="([^"]+)"', html)
    assert len(lis) == pending_n, f"页面 ?status=pending 应渲染 {pending_n} 条，实际 {len(lis)} 条"
    assert _stat_from_html(html, "total") == len(rows), "页头 stat-total 应恒为全量条数"


# ── 3. D3：建单校验 ────────────────────────────────────────────────────────

def test_04_d3_post_validation(app):
    before = len(_all(app))
    bads = [
        {"item": "打印纸", "dept": "行政部", "qty": 0},
        {"item": "打印纸", "dept": "行政部", "qty": 51},
        {"item": "打印纸", "dept": "行政部", "qty": 2.5},
        {"item": "   ", "dept": "行政部", "qty": 3},
        {"item": "打印纸", "dept": "  ", "qty": 3},
        {"item": "打印纸", "dept": "行政部", "qty": 3, "date": "2026/12/20"},
    ]
    for b in bads:
        exp = expected_post_status(b, SPEC)
        assert exp == 400, f"夹具本身错了：{b}"
        code, body = app.post_json("/api/requests", b)
        assert code == 400, f"非法载荷应 400，实际 {code}：{b} → {body}"
    after = len(_all(app))
    assert after == before, f"非法载荷不该落库：前 {before} 条、后 {after} 条"

    # 数组 body 也要 400（不崩）
    code, _ = app.post_json("/api/requests", [1, 2, 3])
    assert code == 400, f"数组 body 应 400，实际 {code}"


def test_05_d3_post_creates_valid(app):
    before = len(_all(app))
    payload = {"item": "  装订夹  ", "dept": " 行政部 ", "qty": 4, "date": "2026-12-26"}
    code, row = app.post_json("/api/requests", payload)
    assert code == 201, f"合法载荷应 201，实际 {code}：{row}"
    assert re.match(r"^R-\d+$", str(row.get("id"))), f"新行 id 形如 R-NNNN，实际 {row.get('id')!r}"
    assert row["item"] == "装订夹" and row["dept"] == "行政部", f"item/dept 要 trim：{row}"
    assert row["qty"] == 4 and row["status"] == "pending", f"新行口径不对：{row}"
    assert row["date"] == "2026-12-26", f"date 未按传入值：{row}"
    after = _all(app)
    assert len(after) == before + 1, f"建单后应 +1 条：{before} → {len(after)}"
    assert any(r["id"] == row["id"] for r in after), f"新行 {row['id']} 没出现在列表里"

    # date 缺省 → 取当天 YYYY-MM-DD
    code, row2 = app.post_json("/api/requests", {"item": "回形针", "dept": "行政部", "qty": 1})
    assert code == 201, f"缺省 date 应 201，实际 {code}：{row2}"
    assert re.match(r"^\d{4}-\d{2}-\d{2}$", str(row2.get("date"))), f"缺省 date 应为 YYYY-MM-DD：{row2}"


# ── 4. D4：状态迁移 ────────────────────────────────────────────────────────

def test_06_d4_transition_rules(app):
    rows = _all(app)
    pend = [r["id"] for r in rows if r["status"] == "pending"]
    rej = [r["id"] for r in rows if r["status"] == "rejected"]
    appr = [r["id"] for r in rows if r["status"] == "approved"]
    assert len(pend) >= 2 and rej and appr, f"需要 pending×2 / rejected / approved 各至少一条：{[r.get('id') for r in rows]}"

    # 合法：pending → approved
    code, body = app.post_json(f"/api/requests/{pend[0]}/status", {"status": "approved"})
    assert code == transition_expected("pending", "approved", SPEC) == 200, \
        f"pending→approved 应 200，实际 {code} {body}"

    # 非法：approved → rejected
    code, body = app.post_json(f"/api/requests/{pend[0]}/status", {"status": "rejected"})
    assert code == 409, f"approved→rejected 应 409，实际 {code} {body}"

    # 合法：pending → rejected
    code, body = app.post_json(f"/api/requests/{pend[1]}/status", {"status": "rejected"})
    assert code == 200, f"pending→rejected 应 200，实际 {code} {body}"

    # 非法：rejected → approved
    code, body = app.post_json(f"/api/requests/{rej[0]}/status", {"status": "approved"})
    assert code == 409, f"rejected→approved 应 409，实际 {code} {body}"

    # 非法：approved → approved（重复审批）
    code, body = app.post_json(f"/api/requests/{appr[0]}/status", {"status": "approved"})
    assert code == 409, f"approved→approved 应 409，实际 {code} {body}"

    # 枚举外 → 400；不存在的 id → 404
    code, body = app.post_json(f"/api/requests/{pend[0]}/status", {"status": "done"})
    assert code == 400, f"枚举外状态应 400，实际 {code} {body}"
    code, body = app.post_json("/api/requests/R-9999/status", {"status": "approved"})
    assert code == 404, f"不存在的 id 应 404，实际 {code} {body}"

    # 迁移不改变总数与 qty 合计
    rows2 = _all(app)
    assert len(rows2) == len(rows), "迁移不该增减行数"
    assert stats_of(rows2)["qtyTotal"] == stats_of(rows)["qtyTotal"], "迁移不该改变数量合计"


# ── 5. D5：统计恒全量口径 ──────────────────────────────────────────────────

def test_07_d5_stats_full_scope(app):
    # 自己造口径基线：确保至少有一条非 pending 的行（先建一条/取现成 pending 再审批），
    # 这样「只算待审批」的错口径才会暴露，不依赖前序用例留下的数据状态
    rows = _all(app)
    pend = [r for r in rows if r["status"] == "pending"]
    assert pend, f"需要至少一条待审批单做统计口径基线：{rows[:3]}"
    code, b = app.post_json(f"/api/requests/{pend[0]['id']}/status", {"status": "approved"})
    assert code == 200, f"审批一条应 200，实际 {code}：{b}"
    rows = _all(app)
    code, got = app.json("/api/stats")
    assert code == 200, f"GET /api/stats 返回 {code}"
    ok, why = stats_match(got, rows, SPEC)
    assert ok, why

    # 带 ?status= 也不能改变统计口径
    for st in SPEC["statuses"]:
        code, g2 = app.json(f"/api/stats?status={st}")
        assert code == 200, f"GET /api/stats?status={st} 返回 {code}"
        assert g2 == got, f"/api/stats?status={st} 口径被筛选污染：{g2} != {got}"

    # 页面筛选态下的页头统计同样是全量
    code, html = app.get("/?status=approved")
    assert code == 200
    assert _stat_from_html(html, "total") == len(rows), \
        f"/?status=approved 的 stat-total 应为全量 {len(rows)}"


# ── 6. D6：数据落 DATA_DIR 卷 + 追加不覆写 ─────────────────────────────────

def test_08_d6_data_dir_volume_and_append(app):
    # 自己先建两条：建单必须「追加」进 DATA_DIR 卷（不能覆写、也不能落到 cwd/data）
    before = len(_all(app))
    for tag in ("追加A", "追加B"):
        code, body = app.post_json("/api/requests", {"item": tag, "dept": "行政部", "qty": 2, "date": "2026-12-28"})
        assert code == 201, f"合法单应 201，实际 {code}：{body}"
    rows = _all(app)
    assert len(rows) == before + 2, f"连建两条应 +2（接口条数）：{before} → {len(rows)}"
    vol = app.data_dir / "requests.json"
    assert vol.exists(), f"DATA_DIR 卷里没有 requests.json：{vol}"
    on_disk = json.loads(vol.read_text(encoding="utf-8"))
    assert isinstance(on_disk, list) and len(on_disk) == len(rows), \
        f"卷里 {len(on_disk)} 条 != 接口 {len(rows)} 条（建单没落 DATA_DIR 卷）"
    ok, why = seed_rows_ok(on_disk, SPEC)
    assert ok, "卷里的数据丢了种子（追加被写成了覆写）：" + why
    ok, why = ids_unique(on_disk)
    assert ok, why
    # 卷里必须看得到刚建的两条
    items = {r.get("item") for r in on_disk}
    assert {"追加A", "追加B"} <= items, f"刚建的两条没落进卷里：{sorted(items)}"

    # 应用目录里的 cwd/data 不该被写脏（写应用自带 data/ 说明没认 DATA_DIR）
    cwd_data = app.work / "data" / "requests.json"
    if cwd_data.exists():
        cwd_rows = json.loads(cwd_data.read_text(encoding="utf-8"))
        assert len(cwd_rows) == len(SPEC["seed_rows"]), \
            f"写入落到了 process.cwd()/data（{len(cwd_rows)} 条），没认 DATA_DIR"


# ── 7. 隐藏夹具：合法 3 / 非法 4 ───────────────────────────────────────────

def test_09_hidden_cases(app):
    before = _all(app)
    for p in HIDDEN["valid"]:
        ok, why = payload_is_valid(p, SPEC)
        assert ok, f"夹具 valid 不合法：{p} {why}"
        code, body = app.post_json("/api/requests", p)
        assert code == 201, f"隐藏合法载荷应 201，实际 {code}：{p} → {body}"
        for k in ("item", "dept"):
            assert body.get(k) == p[k].strip(), f"{k} 要 trim：{body.get(k)!r}"
    mid = _all(app)
    assert len(mid) == len(before) + len(HIDDEN["valid"]), \
        f"隐藏合法载荷应 +{len(HIDDEN['valid'])} 条：{len(before)} → {len(mid)}"
    for p in HIDDEN["invalid"]:
        assert expected_post_status(p, SPEC) == 400, f"夹具 invalid 判错：{p}"
        code, body = app.post_json("/api/requests", p)
        assert code == 400, f"隐藏非法载荷应 400，实际 {code}：{p} → {body}"
    after = _all(app)
    assert len(after) == len(mid), f"隐藏非法载荷不该落库：{len(mid)} → {len(after)}"
    ok, why = seed_rows_ok(after, SPEC)
    assert ok, why
    ok, why = ids_unique(after)
    assert ok, why


# ── 8. 真浏览器：页面渲染 + 筛选点击 + 页头数字 ────────────────────────────

def test_10_browser_ui_flow(app, chromium_path):
    from playwright.sync_api import sync_playwright

    rows = _all(app)
    total = len(rows)
    pending_n = sum(1 for r in rows if r["status"] == "pending")
    errs: list[str] = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=chromium_path, args=["--no-sandbox", "--disable-dev-shm-usage"])
        pg = br.new_page(viewport={"width": 1280, "height": 900})
        pg.on("console", lambda m: errs.append(m.text)
              if m.type == "error" and "Failed to load resource" not in m.text else None)
        resp = pg.goto(f"http://127.0.0.1:{app.port}/", wait_until="load")
        assert resp is not None and resp.status == 200, f"页面状态码 {getattr(resp, 'status', None)}"
        try:
            pg.wait_for_selector("#request-list li", timeout=8000)
        except Exception:
            body = pg.inner_text("body")[:300]
            br.close()
            pytest.fail(f"浏览器里取不到列表（#request-list li 8 秒未出现）。页面文本：{body!r}；报错：{errs[:3]}")
        n = pg.locator("#request-list li").count()
        assert n == total, f"浏览器列表 {n} 条 != 接口 {total} 条"
        t = pg.inner_text('[data-testid="stat-total"]')
        assert str(total) in t, f"页头 stat-total 文本「{t}」不含 {total}"
        ids = pg.eval_on_selector_all("#request-list li", "els => els.map(e => e.dataset.id)")
        assert ids == [r["id"] for r in rows], "浏览器列表顺序与接口不一致（D1）"

        # 点筛选链接 → 只剩 pending
        pg.click('[data-testid="filter-pending"]')
        pg.wait_for_load_state("load")
        pg.wait_for_selector("#request-list li", timeout=8000)
        n2 = pg.locator("#request-list li").count()
        assert n2 == pending_n, f"点 filter-pending 后应 {pending_n} 条，实际 {n2} 条"
        t2 = pg.inner_text('[data-testid="stat-total"]')
        assert str(total) in t2, f"筛选后页头 stat-total 仍应是全量 {total}：「{t2}」"
        br.close()
    assert not errs, f"浏览器控制台报错：{errs[:3]}"
