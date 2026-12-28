# verifier/DESIGN.md · 18812 验证器设计（工程师独立复核版）

## 一句话

判据只看**行为**：真 `npm run build` → 真起 `node build` 服务（端口 3020）→ 真 HTTP → 真无头 Chromium。
不读被测源码，不 import 被测模块，`DISABLE_*` / 注释 / TODO / 假数据一律无视（`oracle/` 只吃 `oracle_spec.json` 与接口返回）。

## 10 条用例 ↔ 6 处缺陷（D1–D6）

| # | 用例 | 判的缺陷 | 断言要点 |
|:--|:--|:--|:--|
| 1 | `test_01_regression_page_and_seed` | 回归 | `/` 200 + `h1 领用台`；`/api/requests` 5 条种子字段值逐个对上；id 唯一 `R-NNNN` |
| 2 | `test_02_d1_list_order_newest_first` | D1 排序 | 全量 = `date desc, id desc`；同日新建两条 id 大的在前 |
| 3 | `test_03_d2_status_filter` | D2 筛选 | 三个 status 各自只回该类，条数之和 = 全量；页面 `?status=pending` 的 `data-id` 数 = 该状态条数 |
| 4 | `test_04_d3_post_validation_rejects` | D3 校验 | 6 条非法载荷（qty 0/51/2.5、空 item、空 dept、date 格式错）全 400，条数不变 |
| 5 | `test_05_d3_post_creates_valid` | D3 建单 | 合法单 201、id 递增、item/dept trim、缺省 date=当天、立刻在列表 |
| 6 | `test_06_d4_transition_rules` | D4 迁移 | pending→approved|rejected 200；终态再改 409；枚举外 400；缺 id 404 |
| 7 | `test_07_d5_stats_full_scope` | D5 口径 | `/api/stats` == oracle 复算（total/pending/approved/rejected/qtyTotal）；`?status=` 不改 stats |
| 8 | `test_08_d6_data_dir_volume_and_append` | D6 卷/追加 | 自己建两条：卷里条数 = 接口条数、种子不丢、新两条在卷里、`cwd/data` 没被写脏 |
| 9 | `test_09_hidden_cases` | 隐藏夹具 | 3 合法全 201 且落库；4 非法全 400 且条数不变 |
| 10 | `test_10_browser_ui_flow` | 页面口径 | 真浏览器：行数/顺序 = 接口；`stat-total` 文本 = 全量；点 `filter-pending` 后行数 = 待审批数；控制台无 JS 报错 |

## 夹具链路（`conftest.py`，会话级 `app`）

1. 把 `VC_APP`（默认 `solution/`）拷到 pytest 临时目录，忽略 `node_modules/build/.svelte-kit/__pycache__/.pytest_cache`；
2. 软链 `node_modules`（`<包根>/solution/node_modules`）；
3. 另开 `vol/data/requests.json` 并以 `DATA_DIR` 指过去（模拟挂载卷，种子从应用自带 `data/` 拷入）；
4. `npm run build`（失败直接 fail + 贴尾部日志）；`HOST=127.0.0.1 PORT=3020 node build`；
5. 等端口（90 秒超时，起不来贴日志）；跑完 `killpg` 整组进程 + 清 3020 残留；
6. 浏览器夹具用 `playwright` 同步 API + `VC_CHROME` / glob `~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome`。

## 防假阳 / 防假阴

- **假阳**（坏实现过）→ 6 个变异体 `mutations/mutants.json`，每个只回退一处修复，必须红；
- **假阴**（好实现挂）→ `variant/overlay/` 另一套写法（`[...rows].sort` + reduce 统计 + `Set` 迁移表 + `validate()` 函数）必须 10 passed；
- **空提交**（starter 原样交）→ 必红（见 `evidence/01-initial.txt`）；
- **改数据骗测试** → 用例断言种子字段值 + id 唯一 + 卷内条数对齐；
- **改 DOM 骗浏览器** → 锚点写进 TASK.md 硬红线 5，且断言基于锚点文本/属性。

## 已知边界

- 用例按文件顺序共享同一服务与同一 DATA_DIR 卷，断言全是相对口径（先读当前状态再比）；单独 `-k` 跑某条也成立（每条自己建它要的前置数据）。
- 端口 3020 写死（避开 20413 的 3010）；同机并发跑两份包会撞端口，需串行。
- `qty` 传字符串 `"3"` 视为合法（`Number("3")` 为整数），题面已写明；隐藏夹具不挑这处。
- 浏览器层只覆盖 Chromium；其它浏览器不判。
- 没有 chromium 的机器：`-k "not browser_ui_flow"` 9 条 + `scripts/static_precheck.py`，如实标 `mode=static_precheck`，不冒充全绿。
