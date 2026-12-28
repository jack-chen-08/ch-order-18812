# evidence/INDEX · 18812 证据索引

> 全部证据由 `scripts/run_evidence.py`（= `run_matrix.py` + 包体检 + `static_precheck.py` + `package_gate.py`）在本机实跑产出，原始输出留在对应文件里；表中只摘末行。
> 实跑时间：2026-12-28（CST）；机器：WSL2 / Node v22.24.0 / Python 3.12.13 / Chromium（playwright 1.66.0）。

| 文件 | 状态 | 命令 | 期望 | 实测末行 |
|:--|:--|:--|:--|:--|
| `01-initial.txt` | 初始 workspace（starter） | `VC_APP=<包根>/starter python3 -m pytest verifier/test_fix_defects.py -q` | FAIL（D1–D6 对应用例必红） | 见文件（starter 红） |
| `02-empty.txt` | 空提交（starter 原样交，一行不改） | 同上 | FAIL / 0 分 | 见文件 |
| `03-reference.txt` | 参考解（solution） | `python3 -m pytest verifier/test_fix_defects.py -q` | 10 passed | 10 passed |
| `04-variant.txt` | 另一套正确实现（variant/overlay） | `python3 scripts/run_matrix.py --only variant` | 10 passed | 10 passed |
| `05-mutants.txt` | 6 变异体逐个回退 | `python3 scripts/run_matrix.py --only mutants` | 6/6 CAUGHT | 6/6 CAUGHT |
| `07-run-matrix.log` | 四态矩阵汇总日志 | `python3 scripts/run_evidence.py` | 末行 `MATRIX: OK` | `MATRIX: OK` |
| `08-package-selfcheck.txt` | 包体检（8 条） | `python3 -m pytest verifier/test_package.py -q` | 8 passed | 8 passed |
| `09-static-precheck.txt` | 静态预检（降级路径，`mode=static_precheck`） | `python3 scripts/static_precheck.py` | `RESULT: PASS` | PASS |
| `10-package-gate.txt` | 13 闸（`package_gate.py`） | `python3 <skills>/clawhunt-delivery-selfcheck/package_gate.py <包根>` | 13/13 PASS | 13/13 PASS |
| `matrix.json` | 四态矩阵机器可读结果 | 自动化脚本产出 | solution=PASS / initial=FAIL / variant=PASS / mutants 6×CAUGHT | 同左 |
| `包体检.txt` | 上面三项（矩阵 / 体检 / 静态预检）汇总 | 自动化脚本产出 | 三行都过 | 同左 |
| `INDEX.md` | 本文件 | — | — | — |

## 怎么复算

```bash
cd <包根>
python3 scripts/run_evidence.py        # 重跑全部（约 5 分钟），会重写本目录下的 01–10 与包体检.txt，并重算 SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt            # 逐文件哈希复核
```

## 注

- `static_precheck.py` 不 build、不起服务、不开浏览器，只证明部件与口径对齐；**行为正确性以 `03-reference.txt` 的 10 passed 为准**。
- 若机器无 chromium：`python3 -m pytest verifier/test_fix_defects.py -q -k "not browser_ui_flow"` → 9 passed，并如实标 `mode=static_precheck`（不冒充全绿）。
