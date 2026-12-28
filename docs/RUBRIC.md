# RUBRIC · 评分口径（18812，收敛自包根 rubric.md）

包根 `rubric.md` 是**判分原件**（16 条、每条两态、附可复跑命令）；本文件只做口径说明与争议处理，不另立判据。

## 分段与权重

| 段 | 条数 | 权重/条 | 小计 | 全过 | 一条不过 |
|:--|--:|--:|--:|:--|:--|
| A 缺陷本体（D1–D6） | 6 | 2 | 12 | 满分 | 扣该条分值 |
| B 回归（原有功能不许弄坏） | 6 | 1 | 6 | 满分 | 扣该条分值 |
| C 定量与边界（隐藏夹具 / 落盘计数 / 口径复算） | 4 | 2 | 8 | 满分 | 扣该条分值 |
| 合计 | 16 | — | 26 | 26/26 | 逐条扣 |

## 分数怎么来

1. 主判据只有一条命令：`python3 -m pytest verifier/test_fix_defects.py -q`（10 条用例，真 build + 真起服务 + 真 HTTP + 真浏览器）。
2. 每条 rubric 判据都能在这 10 条用例里找到对应断言（见 rubric.md「判定方法」列），**不许由人工目测替代**。
3. 计分唯一口径：`passed_weight / 26`；参考解与另一套正确实现（`verifier/variant/overlay/`）都必须 10 passed。
4. 包结构 / 逐文件哈希 / 文档声明另跑 `python3 -m pytest verifier/test_package.py -q`（8 条，不占 rubric 分，是交付质量闸）。
5. 既有单测 `npm test`（4 条纯函数）在初始态就是绿的，**不计分**也不作为判据；只看 verifier 的行为断言。

## 争议处理

- 阈值争议（qty 上限 50、date 正则 `^\d{4}-\d{2}-\d{2}$`、状态枚举三值、统计键名）：以 `verifier/oracle/oracle_spec.json` 为准，改阈值必须同改包根 rubric.md 与本文件。
- 多解争议：`verifier/variant/overlay/` 提供另一套正确实现（`[...rows].sort` + reduce 统计 + `Set` 迁移表 + 独立 `validate()` 函数），两套都必须满分，说明判的是口径不是写法。
- 规避争议：`verifier/mutations/mutants.json` 6 条定向回退，每条必须被抓红；漏网一条即判验证器不合格。
- 状态机口径：`pending` 是唯一起点且不可自环；`approved` / `rejected` 为终态（终态再改一律 409）。
