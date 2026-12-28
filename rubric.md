# rubric · 领用台 物资领用台账 · 缺陷修复（18812）

共 16 条，每条**只有「通过 / 不通过」两态**；「判定方法」列给出可复跑命令（`-k` 表达式）。
权重口径：A 段缺陷本体 6 条 × 2、B 段回归 6 条 × 1、C 段定量与边界 4 条 × 2（合计 26 分）。
**一条要断言的命门：A 段任一条不过 → 该单判「未修完」，不进 B/C 段。**

| 编号 | 判据（是/否） | 判定方法（可复跑） | 权重 |
|:--|:--|:--|--:|
| A1 | D1：列表按 `date` 倒序、同日期按 `id` 倒序（`GET /api/requests` 与页面一致） | `pytest verifier/test_fix_defects.py -k d1_list_order` | 2 |
| A2 | D2：`?status=pending\|approved\|rejected` 只留该状态、条数之和 = 全量；页面 `?status=pending` 只渲待审批 | `pytest verifier/test_fix_defects.py -k d2_status_filter` | 2 |
| A3 | D3：6 条非法载荷全 400 且不落库；合法单 201、item/dept trim、缺省 date 取当天 | `pytest verifier/test_fix_defects.py -k "d3_post_validation or d3_post_creates_valid"` | 2 |
| A4 | D4：只允许 `pending→approved\|rejected`（200）；其余迁移（含重复审批）409；枚举外 400；缺 id 404 | `pytest verifier/test_fix_defects.py -k d4_transition_rules` | 2 |
| A5 | D5：`/api/stats` 与页头统计恒为全量口径，带 `?status=` 不变 | `pytest verifier/test_fix_defects.py -k d5_stats_full_scope` | 2 |
| A6 | D6：写 `DATA_DIR` 卷（`$DATA_DIR/requests.json`）不是 `cwd/data`；建单是追加不是覆写（种子在） | `pytest verifier/test_fix_defects.py -k d6_data_dir_volume` | 2 |
| B1 | 回归：`GET /` 200 且标题「领用台」在 HTML 里 | `pytest verifier/test_fix_defects.py -k regression_page_and_seed` | 1 |
| B2 | 回归：5 条种子（`R-1001..R-1005`：item/dept/qty/status/date）字段值都在 | 同上 | 1 |
| B3 | 回归：`id` 唯一、形如 `R-NNNN` | 同上 | 1 |
| B4 | 回归：建单后新行立刻出现在列表（无缓存） | `pytest verifier/test_fix_defects.py -k d3_post_creates_valid` | 1 |
| B5 | 回归：页面按 `#request-list li[data-id]` 渲染，筛选链接 `filter-*` 可点 | `pytest verifier/test_fix_defects.py -k browser_ui_flow` | 1 |
| B6 | 回归：浏览器控制台无 JS 报错，页面条数/顺序 = 接口 | 同上 | 1 |
| C1 | 定量：隐藏夹具 3 条合法载荷全部 201 且落库（+3 条、item/dept 已 trim） | `pytest verifier/test_fix_defects.py -k hidden_cases` | 2 |
| C2 | 定量：隐藏夹具 4 条非法载荷全部 400，POST 前后条数不变 | `pytest verifier/test_fix_defects.py -k hidden_cases` | 2 |
| C3 | 定量：`$DATA_DIR/requests.json` 条数 = 接口条数，种子一条不缺 | `pytest verifier/test_fix_defects.py -k d6_data_dir_volume` | 2 |
| C4 | 定量：`qtyTotal` = 全部单据 qty 之和；状态迁移不改变它 | `pytest verifier/test_fix_defects.py -k d5_stats_full_scope` | 2 |

## 不通过样例（两态口径说明）

- A1 只要同日期两条顺序和 `id` 倒序不一致（例如同日新建的 `R-1007` 排在 `R-1006` 后）就判不通过，不看「大致是新的在前」。
- A3 只要有一条非法载荷返回 201 就判不通过（不取多数）；`qty` 传数字字符串 `"3"` 视为合法，不挑这处。
- A5 只要 `/api/stats?status=pending` 的 `total` 比 `/api/stats` 小就判不通过。
- A6 只要写入落到 `process.cwd()/data` 而不是夹具给的 `DATA_DIR` 卷就判不通过，不看「本机也能跑」。
- C1/C2 只要有一条隐藏载荷判错就判不通过（不取多数）。
