# 领用台 · 参考解（18812 solution）

SvelteKit（Svelte 4.2.19 + Kit 2.5.28 + adapter-node 5.2.0，Node 22）实现的办公物资领用登记 / 审批 / 统计小系统。

## 跑起来

```bash
npm ci                       # 或 npm install（依赖已锁在 package-lock.json）
npm run build                # vite build → build/
DATA_DIR=/tmp/vol PORT=3020 HOST=127.0.0.1 node build
```

- 不设 `DATA_DIR` 时数据落 `process.cwd()/data/requests.json`；设了就读写该目录下的 `requests.json`。
- 种子数据 5 条（`data/requests.json`），id `R-1001..R-1005`。
- `npm test` 跑 4 条纯函数单测（`tests/query.test.mjs`）。

## 接口

| 方法 | 路径 | 口径 |
|:--|:--|:--|
| GET | `/api/health` | `200 {"status":"ok","service":"supplydesk"}` |
| GET | `/api/requests[?status=pending\|approved\|rejected]` | 全部行按 date 倒序（同日期 id 倒序）；带 status 只留该状态 |
| POST | `/api/requests` | 建单：`{item, dept, qty, date?}` → 201 新行；非法 400 不落库 |
| POST | `/api/requests/<id>/status` | `{status}`；枚举外 400、缺 id 404、非法迁移 409 |
| GET | `/api/stats` | `{total,pending,approved,rejected,qtyTotal}`，恒为全量口径（不吃 `?status`） |

## 页面（`/`、`/?status=<状态>`）

- `h1` 文本「领用台」；`#request-list li[data-id][data-status]` 逐行输出 item / dept / qty / status / date。
- `[data-testid=stat-total|stat-pending|stat-approved|stat-rejected|stat-qty]` 为全量口径计数。
- `[data-testid=filter-all|filter-pending|filter-approved|filter-rejected]` 是筛选链接（`href="?status=..."`）。

## 缺陷修复说明

`FIX_LOG.md`（现象→根因→改法，D1–D6）与 `CHANGES.md`（逐缺陷改了哪个文件）。
