# 18812 · 领用台 物资领用台账 · 缺陷修复（SvelteKit 全栈 · 中等）

一句话：给一个能跑的 SvelteKit（Svelte 4 + Kit 2.5 + adapter-node）小系统「领用台」修 6 处缺陷 ——
排序、状态筛选、建单校验、状态迁移、统计口径、数据落卷/追加；判分只看行为（真 build + 真起服务 + 真 HTTP + 真浏览器）。

## 包里有什么

| 路径 | 是什么 |
|:--|:--|
| `task/TASK.md` | 题面契约（业务口径 + 6 条现象 + 硬红线 + 参考解说明） |
| `starter/` | 初始 workspace（能 build 能跑，6 处缺陷都在；17 个文件） |
| `solution/` | 参考解（6 处全修；附 `FIX_LOG.md`、`CHANGES.md`、`README.md`） |
| `verifier/` | 10 条行为用例 + `conftest.py` + 独立 oracle + 隐藏夹具 + 6 变异体 + 另一套实现（overlay）+ `DESIGN.md` |
| `rubric.md` | 16 条「通过/不通过」判据（26 分） |
| `scripts/` | `run_matrix.py`（四态矩阵）、`run_evidence.py`（一键复跑）、`static_precheck.py`（降级）、`make_sha.py` |
| `evidence/` | 实跑证据（初始 / 空提交 / 参考解 / 变体 / 变异体 / 包体检 / 13 闸）+ `INDEX.md` |
| `docs/` | `orders/18812.md`（交付说明十节）、`RUBRIC.md`、`BLOCKING_CRITERIA.md`、`SOURCES_AND_LICENSES.md`、`VERIFIER_REVIEW.md` |
| `05_license/授权说明.md` | 素材/代码来源与授权（可训练、可改写） |
| `ENVIRONMENT.md` | 版本实测、离线跑法、环境变量、目录约定 |
| `需求原文.md` / `AC原文.md` / `题目详情.json` | 平台原文照录 |

## 三条命令看结果

```bash
# ① 主判据（约 40 秒，真 build + 真起服务 + 真浏览器；期望 10 passed）
python3 -m pytest verifier/test_fix_defects.py -q --tb=short
# ② 包体检（结构 + 逐文件 SHA + 文档声明 + 矩阵数字；期望 8 passed）
python3 -m pytest verifier/test_package.py -q
# ③ 一键全跑（四态矩阵 + 包体检 + 13 闸 + 重算哈希，约 5 分钟；期望末行 RESULT: PASS）
python3 scripts/run_evidence.py
```

## 模型试做（试做声明）

- 试做口径：**不看 `solution/`**，只拿 `starter/` + `task/TASK.md` + `rubric.md` 去修，交回后跑 `verifier/` 判分。
- 本轮试做（2026-12-28）：按 TASK.md 的 6 条现象逐条定位（`src/lib/query.js` 的 `sortNewestFirst` / `filterByStatus`、`/api/requests` 的 POST 校验、`/api/requests/[id]/status` 的迁移检查、`/api/stats` 与页面 `computeStats` 的入参、`src/lib/store.js` 的 `dataDir` 与 POST 的 `saveRequests([row])`），改完 `verifier` 10 passed。
- 试做没有修改 `verifier/`、没有改种子数据、没有改 DOM 锚点（TASK.md 硬红线 1/3/5）。
- 试做记录只做「能否被独立解出」的可行性检查，不构成判分口径；判分口径以 `rubric.md` 为准。

## 已知边界

- 只覆盖 Chromium 无头（playwright）；其它浏览器不判，浏览器层不可用时用 `-k "not browser_ui_flow"` + `scripts/static_precheck.py` 并如实标 `mode=static_precheck`。
- 端口 3020 固定（避开 20413 的 3010 / 20414 的 3011），同机并发跑多份包需串行。
- 题面允许 `qty` 传数字字符串（`Number("3")` 合法），不把它当非法载荷。
- 不判样式/文案/组件写法；只判接口行为、页面锚点与数字。
- 依赖 `solution/node_modules`（本地留档、打包排除）离线 build；`starter/` 无 `node_modules`，用 `scripts/run_matrix.py` 跑会自动软链。
