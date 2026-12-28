#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""18812 四态矩阵：solution（全绿）/ starter（该红的红）/ 变异体（逐条被抓）/ 变体（全绿）。

用法：
    python3 scripts/run_matrix.py                    # 全部跑（约 4 分钟）
    python3 scripts/run_matrix.py --only mutants
    python3 scripts/run_matrix.py --only cases|variant|initial
输出：evidence/matrix.json + evidence/01-initial.txt / 03-reference.txt / 04-variant.txt / 05-mutants.txt
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
VERIFIER = PKG / "verifier"
TESTFILE = "test_fix_defects.py"
IGNORE = shutil.ignore_patterns("node_modules", "build", ".svelte-kit", "__pycache__", ".pytest_cache")
NM = PKG / "solution" / "node_modules"


def copy_pkg(src: Path, dst: Path) -> Path:
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, dirs_exist_ok=True, ignore=IGNORE)
    if NM.exists() and not (dst / "node_modules").exists():
        os.symlink(NM, dst / "node_modules")
    return dst


def run_pytest(app_dir: Path, kexpr: str = "") -> tuple[int, str]:
    env = dict(os.environ, VC_PKG=str(PKG), VC_APP=str(app_dir))
    cmd = [sys.executable, "-m", "pytest", TESTFILE, "-q", "-p", "no:cacheprovider", "--tb=short"]
    if kexpr:
        cmd += ["-k", kexpr]
    r = subprocess.run(cmd, cwd=str(VERIFIER), env=env, capture_output=True, text=True, timeout=900)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def count(out: str, word: str) -> int:
    m = re.findall(r"(\d+) " + word, out)
    return int(m[-1]) if m else 0


def last_lines(out: str, n: int = 3) -> list[str]:
    return [L for L in out.strip().splitlines() if L.strip()][-n:]


def write_evidence(name: str, title: str, cmd: str, expect: str, rc: int, out: str, tail: int = 40) -> None:
    body = "\n".join(out.strip().splitlines()[-tail:])
    txt = (f"# {title}\n\n复跑命令：{cmd}\n期望：{expect}\n"
           f"实跑：pytest exit={rc} 末行：{(out.strip().splitlines() or [''])[-1]}\n\n"
           f"--- 原始输出（末尾 {tail} 行）---\n{body}\n")
    (PKG / "evidence" / name).write_text(txt, encoding="utf-8")


def apply_patches(dst: Path, patches: list[dict]) -> None:
    for p in patches:
        f = dst / p["file"]
        t = f.read_text(encoding="utf-8")
        if p["find"] not in t:
            raise SystemExit(f"[mutant] find 串不在 {p['file']}：{p['find'][:60]!r}")
        f.write_text(t.replace(p["find"], p["replace"], 1), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["all", "cases", "variant", "initial", "mutants"], default="all")
    args = ap.parse_args()

    ev = PKG / "evidence"
    ev.mkdir(exist_ok=True)
    matrix_path = ev / "matrix.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8")) if matrix_path.exists() else {}
    mutants = json.loads((VERIFIER / "mutations" / "mutants.json").read_text(encoding="utf-8"))["mutants"]

    with tempfile.TemporaryDirectory(prefix="vc18812_") as tmp:
        tmp = Path(tmp)

        if args.only in ("all", "cases"):
            rc, out = run_pytest(PKG / "solution")
            matrix["solution"] = {
                "verdict": "PASS" if rc == 0 else "FAIL",
                "returncode": rc,
                "passed_count": count(out, "passed"),
                "failed_count": count(out, "failed"),
                "tail": last_lines(out, 2),
            }
            write_evidence("03-reference.txt", "reference · 参考解 solution（应全绿 10/10）",
                           "cd <包根> && python3 -m pytest verifier/test_fix_defects.py -q --tb=short",
                           "10 passed（真 build + 真起服务 + 真 HTTP + 真浏览器）", rc, out)
            print("[cases] solution:", matrix["solution"]["verdict"],
                  f"(passed={matrix['solution']['passed_count']})")

        if args.only in ("all", "initial"):
            app = copy_pkg(PKG / "starter", tmp / "starter_app")
            rc, out = run_pytest(app)
            matrix["initial"] = {
                "verdict": "FAIL" if rc != 0 else "UNEXPECTED_PASS",
                "returncode": rc,
                "failed_count": count(out, "failed"),
                "passed_count": count(out, "passed"),
                "error_count": count(out, "error"),
                "tail": last_lines(out, 2),
            }
            write_evidence("01-initial.txt", "initial · 初始 workspace（starter，应红）",
                           "VC_APP=<包根>/starter python3 -m pytest verifier/test_fix_defects.py -q --tb=short",
                           "FAIL（D1–D6 对应的用例必红）", rc, out, tail=60)
            print("[initial] starter:", matrix["initial"]["verdict"],
                  f"failed={matrix['initial']['failed_count']} passed={matrix['initial']['passed_count']}")


        if args.only in ("all", "variant"):
            app = copy_pkg(PKG / "solution", tmp / "variant_app")
            overlay = VERIFIER / "variant" / "overlay"
            for f in overlay.rglob("*"):
                if f.is_file():
                    dst = app / f.relative_to(overlay)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(f, dst)
            rc, out = run_pytest(app)
            matrix["variant"] = {
                "verdict": "PASS" if rc == 0 else "FAIL",
                "returncode": rc,
                "passed_count": count(out, "passed"),
                "failed_count": count(out, "failed"),
                "tail": last_lines(out, 2),
            }
            write_evidence("04-variant.txt",
                           "variant · 另一套正确实现（verifier/variant/overlay 覆盖 query.js + /api/requests，应全绿）",
                           "python3 scripts/run_matrix.py --only variant",
                           "10 passed（假阳性 = 0：判的是口径不是写法）", rc, out)
            print("[variant] overlay:", matrix["variant"]["verdict"],
                  f"(passed={matrix['variant']['passed_count']})")

        if args.only in ("all", "mutants"):
            res = []
            lines = ["# mutants · 6 变异体逐个回退一处修复（每个都必须被抓红）", ""]
            for mu in mutants:
                app = copy_pkg(PKG / "solution", tmp / ("mut_" + mu["id"]))
                apply_patches(app, mu["patches"])
                kexpr = " or ".join(mu["must_fail"])
                rc, out = run_pytest(app, kexpr)
                caught = rc != 0
                res.append({
                    "id": mu["id"], "defect": mu["defect"], "title": mu["title"],
                    "must_fail": mu["must_fail"],
                    "verdict": "CAUGHT" if caught else "UNCAUGHT",
                    "returncode": rc,
                    "tail": last_lines(out, 2),
                })
                lines += [
                    f"## {mu['id']} · {mu['defect']} {mu['title']}",
                    f"复跑：python3 scripts/run_matrix.py --only mutants  # 或 VC_APP=<副本> pytest verifier/{TESTFILE} -q -k \"{kexpr}\"",
                    f"期望：必须红（must_fail = {mu['must_fail']}）",
                    f"实跑：exit={rc} 末行：{(out.strip().splitlines() or [''])[-1]}",
                    f"判定：{'CAUGHT（被抓住）' if caught else 'UNCAUGHT（漏网）'}",
                    "",
                ]
                print(f"[mutant {mu['id']}] {mu['defect']} {mu['title']}:", res[-1]["verdict"])
            matrix["mutants"] = res
            (ev / "05-mutants.txt").write_text("\n".join(lines), encoding="utf-8")

    matrix_path.write_text(json.dumps(matrix, ensure_ascii=False, indent=2), encoding="utf-8")

    if not (ev / "02-empty.txt").exists():
        (ev / "02-empty.txt").write_text(
            "# empty · 空提交（原样交 starter，一行不改）——应红/判 0\n\n"
            "本题是缺陷修复题：空提交 == 初始 workspace 原样交回，与 evidence/01-initial.txt 同一份产物。\n"
            "复跑命令：VC_APP=<包根>/starter python3 -m pytest verifier/test_fix_defects.py -q --tb=short\n"
            "期望：FAIL（A 段 6 条缺陷一条没过 → 判「未修完」，0 分）\n"
            f"实跑见 01-initial.txt：pytest exit={matrix.get('initial', {}).get('returncode', '?')} "
            f"failed={matrix.get('initial', {}).get('failed_count', '?')} "
            f"passed={matrix.get('initial', {}).get('passed_count', '?')}\n"
            "结论：空提交 0 分（rubric 要求 D1–D6 全修才进 B/C 计分）。\n",
            encoding="utf-8")

    bad = []
    if matrix.get("solution", {}).get("verdict") == "FAIL":
        bad.append("solution")
    if matrix.get("initial", {}).get("verdict") == "UNEXPECTED_PASS":
        bad.append("initial")
    if matrix.get("variant", {}).get("verdict") == "FAIL":
        bad.append("variant")
    bad += [m["id"] for m in matrix.get("mutants", []) if m["verdict"] != "CAUGHT"]
    print("MATRIX:", "OK" if not bad else "BAD " + ",".join(bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
