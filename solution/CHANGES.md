# CHANGES · 18812 参考解（starter → solution）

| # | 缺陷 | 文件 | 初始态（starter） | 参考解（solution） |
|:--|:--|:--|:--|:--|
| D1 | 列表排序 | `src/lib/query.js` | `sortNewestFirst` 升序（旧在前，同日期 id 升序） | 日期倒序，同日期 id 倒序 |
| D2 | 状态筛选 | `src/lib/query.js` | `filterByStatus` 直接 `return rows` | `all`/空原样返回，否则 `filter(r => r.status === status)` |
| D3 | 录入校验 | `src/routes/api/requests/+server.js` | 不校验（空 item / qty 0、51、2.5 / 坏 date 均 201） | item+dept trim 非空；qty 1..50 整数；date 缺省取当天、给了须 `YYYY-MM-DD`；不合法 400 不落库 |
| D4 | 状态迁移 | `src/routes/api/requests/[id]/status/+server.js` | 只校验枚举，不校验迁移、不处理缺 id | 枚举外 400；缺 id 404；只有 pending→approved\|rejected，其余 409 |
| D5 | 统计口径 | `src/routes/api/stats/+server.js`、`src/routes/+page.server.js` | `computeStats` 只喂 `status === 'pending'` 的行（total 恒等于 pending 数） | `computeStats` 恒喂全表（`listRequests()` / `all`） |
| D6 | 数据目录 / 追加 | `src/lib/store.js`、`src/routes/api/requests/+server.js` | `dataDir()` 写死 `process.cwd()/data`；POST `saveRequests([row])` 覆写 | `dataDir()` 先读 `DATA_DIR`；POST 读出全表 → push → 写回 |

未改动（保持原样，回归兜底）：`src/lib/query.js` 的 `computeStats` / `transitionAllowed` / `ALLOWED_TRANSITIONS`，
`src/lib/store.js` 的 `nextId`，`src/routes/+page.svelte` 的 DOM 锚点（`h1 领用台`、`#request-list li[data-id]`、
`data-testid=stat-*`、`data-testid=filter-*`），`data/requests.json` 5 条种子。

修后自检：`npm test` 4 passed；`npm run build` 成功；`python3 -m pytest verifier/test_fix_defects.py -q` 10 passed。
