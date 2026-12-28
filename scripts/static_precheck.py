#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""降级路径 · 静态预检（18812）：不 build、不起服务、不开浏览器。

在**没有 chromium** 或不想等构建的机器上跑，只能证明「包的部件在、口径对得上」，
不能证明行为对（行为对要靠 `python3 -m pytest verifier/test_fix_defects.py -q`）。
输出第一行固定 `mode=static_precheck`，不得当全绿用。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent


def main() -> int:
    fails: list[str] = []
    oks: list[str] = []

    def chk(cond: bool, msg: str) -> None:
        (oks if cond else fails).append(msg)

    need = ["README.md", "ENVIRONMENT.md", "rubric.md", "SHA256SUMS.txt", "task/TASK.md",
            "starter/package.json", "solution/package.json", "solution/CHANGES.md",
            "verifier/DESIGN.md", "verifier/test_fix_defects.py", "verifier/conftest.py",
            "verifier/oracle/oracle_spec.json", "verifier/oracle/requests_oracle.py",
            "verifier/fixtures/hidden_cases.json", "verifier/mutations/mutants.json",
            "verifier/test_package.py", "scripts/run_evidence.py", "scripts/run_matrix.py",
            "evidence/INDEX.md", "docs/orders/18812.md", "05_license/授权说明.md"]
    missing = [n for n in need if not (PKG / n).exists()]
    chk(not missing, f"部件齐（缺 {missing}）")

    src = (PKG / "verifier" / "test_fix_defects.py").read_text(encoding="utf-8")
    tests = re.findall(r"^def (test_\w+)", src, re.M)
    chk(len(tests) == 10, f"验证器用例数 = {len(tests)}（应 10）")

    hid = json.loads((PKG / "verifier" / "fixtures" / "hidden_cases.json").read_text(encoding="utf-8"))
    chk(len(hid["valid"]) == 3 and len(hid["invalid"]) == 4, "隐藏夹具 3 合法 / 4 非法")

    mus = json.loads((PKG / "verifier" / "mutations" / "mutants.json").read_text(encoding="utf-8"))["mutants"]
    chk(len(mus) == 6, f"变异体 {len(mus)} 条（应 6）")
    chk(all(t in tests for m in mus for t in m["must_fail"]), "变异体 must_fail 都指向存在的用例")

    chk("DISABLE_" not in src, "验证器里没有 DISABLE_* 旁路开关")
    chk("import requests" not in src, "验证器不 import 被测应用代码")

    mat = PKG / "evidence" / "matrix.json"
    if mat.exists():
        m = json.loads(mat.read_text(encoding="utf-8"))
        ok = (m.get("solution", {}).get("verdict") == "PASS"
              and m.get("initial", {}).get("verdict") == "FAIL"
              and m.get("variant", {}).get("verdict") == "PASS"
              and all(x["verdict"] == "CAUGHT" for x in m.get("mutants", [])))
        chk(ok, "evidence/matrix.json 四态判定齐（solution PASS / initial FAIL / variant PASS / 6 mutant CAUGHT）")
    else:
        chk(False, "evidence/matrix.json 不存在（还没跑 run_evidence）")

    print("mode=static_precheck")
    for o in oks:
        print("  PASS  " + o)
    for f in fails:
        print("  MISS  " + f)
    print(f"== static_precheck: {len(oks)}/{len(oks) + len(fails)} PASS, {len(fails)} MISS ==")
    print("注：mode=static_precheck 只证明包部件齐，行为正确性看 verifier 实跑（evidence/03-reference.txt）。")
    return 0 if not fails else 2


if __name__ == "__main__":
    sys.exit(main())
