#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""18812 一键复跑：四态矩阵 → 哈希 → 包体检 → 静态预检 → 13 闸 → 哈希终版。

用法：cd <包根> && python3 scripts/run_evidence.py
期望末行：RESULT: PASS（约 5 分钟；要 node + solution/node_modules + pytest + chromium）
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
EV = PKG / "evidence"
GATE = Path.home() / ".hermes/profiles/cluster-deepseek/skills/productivity/clawhunt-delivery-selfcheck/package_gate.py"


def run(cmd: list[str], cwd: Path = PKG) -> tuple[int, str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=1800)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def sha() -> None:
    run([sys.executable, str(PKG / "scripts" / "make_sha.py")])


def main() -> int:
    EV.mkdir(exist_ok=True)

    rc_m, out_m = run([sys.executable, str(PKG / "scripts" / "run_matrix.py")])
    print(out_m.strip())
    (EV / "07-run-matrix.log").write_text(out_m, encoding="utf-8")

    sha()
    rc_p, out_p = run([sys.executable, "-m", "pytest", "verifier/test_package.py", "-q",
                       "-p", "no:cacheprovider"])
    rc_s, out_s = run([sys.executable, str(PKG / "scripts" / "static_precheck.py")])

    (EV / "08-package-selfcheck.txt").write_text(out_p, encoding="utf-8")
    (EV / "09-static-precheck.txt").write_text(out_s, encoding="utf-8")
    lines = [
        "# 包体检（18812）",
        "",
        f"matrix: exit={rc_m} 末行：{(out_m.strip().splitlines() or [''])[-1]}",
        f"test_package: exit={rc_p} 末行：{(out_p.strip().splitlines() or [''])[-1]}",
        f"static_precheck: exit={rc_s} 末行：{(out_s.strip().splitlines() or [''])[-1]}",
        "",
        "注：static_precheck 是降级路径（不 build / 不起服务 / 不开浏览器），不能代替 verifier 实跑；",
        "行为正确性看 evidence/03-reference.txt（10 passed）与 04-variant/05-mutants。",
        "",
    ]
    (EV / "包体检.txt").write_text("\n".join(lines), encoding="utf-8")

    sha()
    rc_g, out_g = run([sys.executable, str(GATE), str(PKG)])
    (EV / "10-package-gate.txt").write_text(out_g, encoding="utf-8")
    sha()
    rc_g2, out_g2 = run([sys.executable, str(GATE), str(PKG)])
    print(out_g2.strip())

    ok = rc_m == 0 and rc_p == 0 and rc_s == 0 and rc_g == 0 and rc_g2 == 0
    print("RESULT:", "PASS" if ok else "FAIL",
          f"(matrix={rc_m} test_package={rc_p} static={rc_s} gate={rc_g}/{rc_g2})")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
