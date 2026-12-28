# FIX_LOG · 18812（现象 → 根因 → 改法）

> 六处故障都在 `src/` 里，`npm test`（4 条纯函数单测）在初始态就是绿的 —— 它们没覆盖这六条，所以测试没红不算修好。
> 判断修没修好，看 `verifier/`（10 条，真 build + 真起服务 + 真 HTTP + 真浏览器）。

## D1 列表顺序是旧的在前

- 现象：首页和 `GET /api/requests` 第一条是 `R-1001`（2026-12-20），最新那条 `R-1005` 在最后；同一天新录的两条也排反了。
- 根因：`src/lib/query.js` 的 `sortNewestFirst` 比较方向写反（`a.date < b.date ? -1 : 1` 是升序）。
- 改法：日期倒序、同日期按 id 倒序（`R-1009` 在 `R-1008` 前）。

## D2 状态筛选点了没反应

- 现象：`/?status=pending` 页面仍是 5 条；`GET /api/requests?status=pending` 返回全部 5 条。
- 根因：`src/lib/query.js` 的 `filterByStatus` 直接 `return rows`（筛选条件被吃掉）。
- 改法：`status` 为空或 `all` 原样返回，否则 `rows.filter(r => r.status === status)`。

## D3 乱填的单子也能进库

- 现象：`qty` 填 0 / 51 / 2.5、`item` 只剩空格、或 `date` 写成 `2026/12/20` 都能 201 落库。
- 根因：`src/routes/api/requests/+server.js` 的 `POST` 没做校验（`item`/`dept` 没 trim、`qty` 没范围与整数校验、`date` 没格式校验）。
- 改法：`item`/`dept` trim 后非空；`qty` 为 1..50 的整数（`Number.isInteger`）；`date` 可缺省（取当天），给了就必须 `YYYY-MM-DD`；不合法一律 400 且不落库。

## D4 审批状态可以来回改

- 现象：对已驳回的 `R-1003` 调 `POST /api/requests/R-1003/status {"status":"approved"}` 返回 200 并被改成 approved；不存在的 id 也返回 200。
- 根因：`src/routes/api/requests/[id]/status/+server.js` 只校验了枚举，没校验迁移合法性，也没处理 id 不存在。
- 改法：枚举外 400；id 不存在 404；只有 `pending → approved|rejected` 合法，其余 409（`{error:'bad_transition',from,to}`）。

## D5 统计只算待审批行（数字偏小）

- 现象：页头 `stat-total` 只有 2（应为 5）、`stat-approved`/`stat-rejected` 恒 0；`/api/stats` 回 `total:2, approved:0, rejected:0, qtyTotal` 只含待审批行的数量。
- 根因：`src/routes/api/stats/+server.js` 与 `src/routes/+page.server.js` 都只把 `status === 'pending'` 的行喂给了 `computeStats`。
- 改法：统计恒按全量口径（`listRequests()` 全表），筛选只影响列表。

## D6 数据写错地方、还把种子冲掉

- 现象：服务跑在 `DATA_DIR=/tmp/xxx` 时，写进去的 `requests.json` 仍在 `process.cwd()/data`，`/tmp/xxx` 里啥也没有；POST 一条之后重启，原有 5 条种子消失只剩新条。
- 根因：`src/lib/store.js` 的 `dataDir()` 写死 `process.cwd()/data`（不认 `DATA_DIR`）；`POST` 里用 `saveRequests([row])` 整表覆写。
- 改法：`dataDir()` 先读 `process.env.DATA_DIR`；`POST` 先 `listRequests()` 再 `push` 新行写回（追加不覆写）。
