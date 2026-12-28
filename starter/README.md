# 领用台 · 初始 workspace（18812 starter）

SvelteKit（Svelte 4.2.19 + Kit 2.5.28 + adapter-node 5.2.0）办公物资领用登记 / 审批 / 统计小系统。
**能 build、能起、`npm test` 4 条全绿，但线上反馈有 6 处故障**（见 `../task/TASK.md` 的 D1–D6）。

## 跑起来

```bash
npm ci
npm run build
DATA_DIR=/tmp/vol PORT=3020 node build     # 不设 DATA_DIR 时读写 ./data/requests.json
npm test                                    # 既有 4 条纯函数单测
```

## 目录

```
src/lib/store.js                     读写 requests.json（D6：dataDir 写死 cwd/data）
src/lib/query.js                     排序 / 筛选 / 统计 / 迁移表（D1 排序、D2 筛选）
src/routes/api/requests/+server.js   GET 列表 + POST 建单（D3 校验缺、D6 覆写）
src/routes/api/requests/[id]/status/+server.js  状态迁移（D4）
src/routes/api/stats/+server.js      统计（D5）
src/routes/+page.server.js  +page.svelte  首页（D5 统计口径；DOM 锚点别动）
data/requests.json                   5 条种子（R-1001..R-1005）
tests/query.test.mjs                 既有单测（4 条，初始态就绿）
```

## 约束

- 不许改 `data/requests.json` 的 5 条种子，不许改 `+page.svelte` 里的 DOM 锚点
  （`h1 领用台`、`#request-list li[data-id]`、`data-testid=stat-*`、`data-testid=filter-*`）。
- 验收只认行为（真 build + 真起服务 + 真 HTTP + 真浏览器），不认注释里的 TODO 或 `DISABLE_*` 开关。
