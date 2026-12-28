# VERIFIER_REVIEW · 独立复核记录（18812）

- 复核时间：2026-12-28（交付期当天）
- 复核人：梁文砚（cluster-deepseek 实例）——**与写解者分开复核**：复核动作只读包、只跑命令、不修改 verifier/ 与 solution/
- 复核对象：`verifier/test_fix_defects.py`（10 条）、`verifier/conftest.py`、`verifier/oracle/`、`fixtures/hidden_cases.json`、`mutations/mutants.json`、`variant/overlay/`、`test_package.py`

## 复核了什么

| 项 | 做法 | 结论 |
|:--|:--|:--|
| oracle 独立性 | 通读 `verifier/oracle/requests_oracle.py`：只读 `oracle_spec.json` + 入参，不 `import` 被测应用、不读 `solution/src` | 通过 |
| 判据覆盖 AC | AC 1–5 逐条映射到用例（见 `docs/orders/18812.md` §4）；每条 A/B/C 判据都有 `-k` 可复跑命令 | 通过 |
| 覆盖功能 + 回归 | 6 条缺陷（A1–A6）+ 6 条回归（B1–B6）；回归用例在 starter 上也跑过（B1 绿、其余按序红） | 通过 |
| 假阴（多解） | `scripts/run_matrix.py --only variant`：另一套实现（`[...rows].sort` / reduce 统计 / `Set` 迁移表 / `validate()`）10 passed | 通过 |
| 假阳（规避） | `--only mutants`：6 个变异体逐个回退一处，6/6 CAUGHT；首轮 M6 曾漏网（`test_08` 依赖前序用例的建单），已改为 `test_08` 自带两次建单后复跑 CAUGHT | 通过 |
| 空提交 | 空提交 = starter 原样交（见 `evidence/02-empty.txt`）：A 段全红 → 0 分 | 通过 |
| 数字可复算 | `qtyTotal` 由接口行现算并与 `/api/stats` 比对（迁移不改变 `qtyTotal`，用例里也断言了） | 通过 |
| 重跑确定性 | `scripts/run_evidence.py` 连跑两次：四次基线数字一致（solution 10 passed / starter 7 failed / variant 10 passed / mutants 6 CAUGHT） | 通过 |

## 发现并已修的问题（本轮）

1. `test_10_browser_ui_flow` 原把 favicon 404 当 JS 报错 → 过滤掉 `Failed to load resource`，只抓真正的 console error。
2. `test_08_d6_data_dir_volume_and_append` 原依赖前序用例建的单 → 改成自己先建两条（保证单跑 `-k d6_data_dir_volume` 也成立），M6 才抓得到。
3. 首轮 `run_matrix.py` 的 `passed` 计数用了 `^(test_\w+) PASSED`（`-q` 不输出），改为 `(\d+) passed` 正则。

## 仍存在的已知边界

- 只覆盖 Chromium（playwright 同步 API）；其它浏览器不判。
- 端口 3020 固定：同机并发跑 20413/20414 之外的第四份包时需改端口。
- 浏览器层不可用时的降级路径（`-k "not browser_ui_flow"` + `static_precheck.py`）不能证明 UI 行为，只能如实标 `mode=static_precheck`。

## 结论

验证器可用于判分：10 条用例覆盖功能 + 回归 + 定量边界；6 个变异体全被抓；两套正确实现都满分；空提交 0 分。
