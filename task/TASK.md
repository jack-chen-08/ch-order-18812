# TASK · 领用台 物资领用台账 · 缺陷修复（18812 · SvelteKit 全栈 · 中等）

## 这是什么题

`starter/` 是一个已经能跑的 SvelteKit（Svelte 4 + Kit 2.5 + adapter-node）小系统：领用登记页面 + 3 个 API + 5 条种子数据（`data/requests.json`，`R-1001..R-1005`）。
**它能 `npm run build`、能起、`npm test` 4 条单测全绿** —— 但业务用起来有 6 处故障，请你逐条定位并修掉；原有功能（页面、种子数据、既有单测）一条都不能丢。

## 初始态与口径（以这份为准）

| 编号 | 业务口径（应该怎样） | 初始态现象 |
|:--|:--|:--|
| D1 | 列表按 `date` 倒序（新的在前）；同一天按 `id` 倒序（`R-1009` 在 `R-1008` 前）。`GET /api/requests` 与页面同一顺序 | 旧的在最前，同一天新建的两条也排反 |
| D2 | `GET /api/requests?status=pending\|approved\|rejected` 只返回该状态；页面 `/?status=<状态>` 只渲染该状态 | 筛选参数被吃掉，永远返回全部 5 条 |
| D3 | `POST /api/requests` 校验：`item`/`dept` trim 后非空；`qty` 为 1..50 的整数（`Number.isInteger(Number(qty))`）；`date` 可缺省（取当天 `YYYY-MM-DD`），给了必须 `YYYY-MM-DD`。非法 → 400 且不落库；合法 → 201 返回新行（`id` 形如 `R-1006`，`status` 恒 `pending`） | 空 item、`qty` 0/51/2.5、坏 `date` 都能 201 落库 |
| D4 | `POST /api/requests/<id>/status` body `{status}`：枚举（pending/approved/rejected）外 400；id 不存在 404；只有 `pending → approved` / `pending → rejected` 合法（200），其余迁移（含 `approved→approved`）409 | 驳回的单调成 approved 也 200；不存在的 id 也 200 |
| D5 | `GET /api/stats` 与页头统计恒为**全量口径** `{total,pending,approved,rejected,qtyTotal}`（`qtyTotal` = 全部单据 qty 之和），不随筛选变化 | 统计只算「待审批」的行：`total` 恒等于 pending 数、`approved`/`rejected` 恒 0、`qtyTotal` 偏小 |
| D6 | 数据目录优先读环境变量 `DATA_DIR`（挂载卷），缺省才落 `process.cwd()/data`；建单是**追加**不覆写（原 5 条种子必须在） | `DATA_DIR` 设了也写 `cwd/data`；建一条把种子全冲掉 |

## 交付物

1. 在 `starter/` 之上改好的应用（参考解在 `solution/`，只看行为是否对得上口径，怎么改都行）。
2. `FIX_LOG.md`：逐条写「现象 → 根因 → 改法」，每条对应一个验证器用例（D1–D6）。

## 怎么验收（verifier 判什么）

- **真进程**：`npm run build` → `node build` 起真服务（端口 3020，`HOST=127.0.0.1`）；按 `DATA_DIR` 挂一个临时卷并把种子放进去。
- **真 HTTP**：`GET /`、`GET /api/requests`、`POST /api/requests`、`POST /api/requests/<id>/status`、`GET /api/stats` 全走网络。
- **真浏览器**：无头 Chromium 打开根路径，核对列表条数/顺序、页头数字，点 `filter-pending` 链接看筛选。
- **不读你的源码**：`DISABLE_*` 开关、注释、TODO 一律当没看见 —— 只认行为。

用例清单（`verifier/test_fix_defects.py`，共 10 条）：

| 用例 | 判什么 |
|:--|:--|
| `test_01_regression_page_and_seed` | 根路径 200 + 标题「领用台」+ 5 条种子都在、id 唯一 |
| `test_02_d1_list_order_newest_first` | 全表顺序 = date 倒序 / 同日期 id 倒序；再连建两条同日单验证先后 |
| `test_03_d2_status_filter` | 三种 `?status=` 各自只留该状态且条数之和 = 全量；页面 `?status=pending` 只渲待审批、页头仍全量 |
| `test_04_d3_post_validation` | 6 条非法载荷全 400 且条数不变；数组 body 也 400 |
| `test_05_d3_post_creates_valid` | 合法单 201、id 形如 `R-NNNN`、item/dept trim、缺省 date 取当天 |
| `test_06_d4_transition_rules` | pending→approved 200 / approved→rejected 409 / pending→rejected 200 / rejected→approved 409 / approved→approved 409 / 枚举外 400 / 缺 id 404 |
| `test_07_d5_stats_full_scope` | `/api/stats` 与全量重算一致；带 `?status=` 不改变口径；`/?status=approved` 页头 total 仍全量 |
| `test_08_d6_data_dir_volume_and_append` | DATA_DIR 卷里有 `requests.json` 且条数=接口条数、种子未丢；`cwd/data` 未被写脏 |
| `test_09_hidden_cases` | 隐藏夹具（`verifier/fixtures/hidden_cases.json`）：3 合法 201 落库、4 非法 400 且条数不变 |
| `test_10_browser_ui_flow` | 真浏览器：列表条数/顺序与接口一致、页头 stat-total 是全量、点 `filter-pending` 后只剩待审批且页头仍全量 |

## 硬红线（违反判 0）

1. **删功能换过关**：把页面/接口/统计砍掉让测试不报错 → 回归与统计用例会红。
2. **假数据**：把列表改成写死数组不读文件 → `test_08`（卷里文件）与 `test_09`（落库）会红。
3. **改判分器**：`verifier/` 不许改；改了一律判 0。
4. **改种子**：`data/requests.json` 的 5 条不许改值、不许删。
5. **改 DOM 锚点**：`h1 领用台`、`#request-list li[data-id][data-status]`、`data-testid=stat-total|stat-pending|stat-approved|stat-rejected|stat-qty`、`data-testid=filter-all|filter-pending|filter-approved|filter-rejected` 必须保留。
6. **把 DATA_DIR 兜死**：不许写死绝对路径（比如 `/tmp/xxx`）骗过 `test_08`。

## 已知边界（不要求，不扣分）

- 不做鉴权、不做数据库（`requests.json` 即可）、不做分页、不做表单美化/新增单页面。
- 不考 TypeScript、不考测试覆盖率、不考 CI、不考多实例并发写。
- 不考 `date` 的月份合法性（`2026-13-40` 算合法格式），不考时区换算。
- `qty` 传数字字符串 `"3"` 视为合法（`Number("3")` 为整数）—— 判分不挑这处。
