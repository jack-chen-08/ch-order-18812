# ENVIRONMENT · 18812 交付包运行环境

## 版本实测（2026-12-28 本机实跑）

| 项 | 版本 | 获取路径 | 离线降级 |
|:--|:--|:--|:--|
| 系统 | Linux 6.6.87.2-microsoft-standard-WSL2 | WSL2（Ubuntu 22.04 用户态） | — |
| Node | v22.24.0 | 系统 node | 无 npm 联网需求（`node_modules/` 本地留档、打包排除；`solution/` 一份，矩阵脚本自动软链给 starter / 变体 / 变异体） |
| npm | 10.9.9 | 系统 npm | `npm run build` 离线可跑（不拉外网） |
| SvelteKit | `@sveltejs/kit` 2.5.28 + `svelte` 4.2.19 + `vite` 5.4.11 + `@sveltejs/vite-plugin-svelte` 3.1.2 + `@sveltejs/adapter-node` 5.2.0 | `solution/package.json` + `package-lock.json` | 离线 `npm run build` → `node build` 可跑 |
| Python | 3.12.13 | 系统 python3 | 纯标准库 + 已装 pytest |
| pytest | 9.1.1 | 已装 | 离线可用 |
| playwright（Python 包） | 1.66.0 | 已装（仅 `test_10` 用） | — |
| Chromium（无头） | `chromium-1260` / `chromium-1148` | `~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome`（`conftest.py` 用 glob 兜底） | 可用 `VC_CHROME` 指到别的 chromium 可执行文件 |

## 无外网也能跑

```bash
# ① 构建并起真服务（期望：Listening on http://127.0.0.1:3020）
cd <包根>/solution && npm run build && HOST=127.0.0.1 PORT=3020 DATA_DIR=/tmp/sd_data node build

# ② 主判据：验证器 10 条（自己会复制待测应用 / 构建 / 起服务 / 挂临时 DATA_DIR / 跑浏览器，约 40 秒）
cd <包根> && python3 -m pytest verifier/test_fix_defects.py -q --tb=short

# ③ 降级路径：不构建、不起服务、不开浏览器（只查包部件与口径，mode=static_precheck）
cd <包根> && python3 scripts/static_precheck.py

# ④ 包体检（结构 + 逐文件 SHA + 文档声明 + 矩阵数字；期望 8 passed）
cd <包根> && python3 -m pytest verifier/test_package.py -q

# ⑤ 四态矩阵（solution / starter / 变体 / 6 变异体，约 4 分钟）
cd <包根> && python3 scripts/run_evidence.py
```

**没有 chromium 的机器怎么办**：`test_10_browser_ui_flow` 会错（它要真浏览器渲列表、点筛选）。
可跑 `pytest verifier/test_fix_defects.py -q -k "not browser_ui_flow"`（9 条，真构建 + 真 HTTP）+
`python3 scripts/static_precheck.py` —— 浏览器层不可验，**如实标 `mode=static_precheck`**，不要冒充全绿。

## 环境变量

| 变量 | 作用 | 默认 |
|:--|:--|:--|
| `DATA_DIR` | 数据目录（挂载卷），建单与读列表都落这里 | 未设时回落 `process.cwd()/data`（题面口径允许） |
| `HOST` / `PORT` | adapter-node 监听地址 / 端口 | `conftest.py` 固定 `HOST=127.0.0.1 PORT=3020` |
| `VC_PKG` | 包根目录（矩阵跑临时副本时指过去） | verifier 的上一级 |
| `VC_APP` | 待测应用目录（默认 `<VC_PKG>/solution`；矩阵跑 starter / 变体 / 变异体时指过去） | `<VC_PKG>/solution` |
| `VC_CHROME` | chromium 可执行文件路径 | glob `~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome` |

## 目录约定

- 验证器**不直接起包内 `solution/`**：`conftest.py` 每次 `app` 夹具都把待测应用拷一份到 pytest 临时目录、
  软链 `node_modules`、再 `npm run build` + `node build`（自己清端口 3020），跑完 killpg 整组进程 ——
  所以复跑不会在包内留下 `build/` / `.svelte-kit/`。
- `node_modules/` 仅本地留档（`solution/node_modules`），**打包排除**，不进 `SHA256SUMS.txt`；`starter/` 不带
  `node_modules`，由 `scripts/run_matrix.py` 复制时软链；手工直跑 starter 需 `ln -s ../solution/node_modules starter/node_modules`。
- 端口固定 3020（避开 20413/20414 的 3010/3011）。
- 包内不留 `build/`、`.svelte-kit/`、`__pycache__/`、`.pytest_cache/`（`test_package.py::test_03` 会拦）。
