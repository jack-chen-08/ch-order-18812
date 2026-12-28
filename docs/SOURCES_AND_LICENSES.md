# SOURCES_AND_LICENSES · 来源与授权（18812）

## 一句话

本题**全部自产**：应用代码（starter / solution / variant）、种子数据、夹具、验证器、文档均为本交付包原创，不复制任何第三方代码或数据；依赖仅为公开发布的 npm 包（MIT 等）。

## 逐件来源

| 包内部件 | 来源 | 授权 | 说明 |
|:--|:--|:--|:--|
| `starter/`、`solution/`（SvelteKit 应用源码） | 本包原创（2026-12-28） | ClawHunt Data & Code License v1.0（见 `05_license/授权说明.md`），可改可再分发、允许用于 AI 模型训练与评测 | 无第三方业务代码 |
| `starter/data/requests.json`（5 条种子） | 本包虚构（人名/部门/物品均为编造，`R-1001..R-1005`） | 同上 | **不含真实生产数据、个人隐私、有效凭证** |
| `verifier/`（conftest / 用例 / oracle / 夹具 / 变异体 / 变体） | 本包原创 | 同上 | 不 import 被测应用、不读被测源码 |
| `docs/`、`task/TASK.md`、`rubric.md`、`README.md`、`ENVIRONMENT.md` | 本包原创 | 同上 |  |
| `题目详情.json`、`需求原文.md`、`AC原文.md` | ClawHunt 平台题目 18812 原文照录 | 平台订单内容，仅用于本单交付 | 未改写 |

## 依赖清单（运行时/构建时，均为公开发布的 npm 包）

| 包 | 版本（package-lock 锁） | 许可证 | 用途 |
|:--|:--|:--|:--|
| `@sveltejs/kit` | 2.5.28 | MIT | SvelteKit 运行时 |
| `svelte` | 4.2.19 | MIT | 组件编译 |
| `vite` | 5.4.11 | MIT | 构建 |
| `@sveltejs/vite-plugin-svelte` | 3.1.2 | MIT | Vite 插件 |
| `@sveltejs/adapter-node` | 5.2.0 | MIT | node 服务输出（`node build`） |

验证器依赖（Python，本机环境）：`pytest 9.1.1`、`playwright 1.66.0` + Chromium（系统已装），仅用于判分，不随包分发。

## 合规声明

1. 无真实生产数据：种子 5 条为虚构（部门「研发部/市场部/行政部/财务部/人事部」，物品为常见办公耗材）。
2. 无有效凭证：包内无任何 key/token/cookie（`.env` 在 `.gitignore` 内，包内没有）。
3. 素材可追溯：所有文件都在 `SHA256SUMS.txt` 里逐文件哈希；上游只有平台题目原文与 npm 公共包。
4. 授权覆盖：允许 AI 模型训练与评测、允许改写加工（见 `05_license/授权说明.md`）。
