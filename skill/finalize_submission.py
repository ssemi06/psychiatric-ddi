#!/usr/bin/env python
"""Ship one passing Solar run and verify the submission end to end.

`run_solar_report.py --ship <run-id>` publishes the markdown, re-freezes the
prompt and rewrites `report/solar_generation_receipt.json` from the bytes on disk. It does not
build the PDF or the DOCX, and it does not prove that the receipt still
describes what is on disk afterwards. This script does the whole sequence and
then re-reads every shipped file, so the numbers reported at the end are read
back from disk rather than carried over from the step that wrote them.

    python skill/finalize_submission.py --run 1
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys

# the subprocess output carries the project's Korean path; cp949 cannot
# encode the replacement character it arrives with
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill"
REPORT = ROOT / "report"
RUNS = REPORT / "runs"


def sha256_file(path: Path) -> tuple[str, int]:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=str(ROOT))


AUTOSYNC_RE = "<!-- AUTOSYNC:{k} START[^>]*-->.*?<!-- AUTOSYNC:{k} END -->"


def _fig_sequence():
    """FIG_SEQUENCE is the single source of truth for display label -> PNG."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "_vb_figseq", SKILL / "validate_and_build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.FIG_SEQUENCE


def _replace_block(text: str, key: str, body: str) -> tuple[str, bool]:
    pat = re.compile(AUTOSYNC_RE.format(k=key), re.S)
    if not pat.search(text):
        return text, False
    start = f"<!-- AUTOSYNC:{key} START (skill/finalize_submission.py) -->"
    return pat.sub(lambda _: f"{start}\n{body}\n<!-- AUTOSYNC:{key} END -->",
                   text, count=1), True


def sync_readme(receipt: dict, repro: list, pages: int) -> list[str]:
    """Rewrite every README field that restates the receipt.

    README drifted to '15쪽 / 채택 실행(run 1) / 3-3 독립 실행 통과' while the
    receipt said run 5 and the gate log said 16 pages. Those three numbers are
    read back from the shipped evidence here instead of being retyped.
    """
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    before = text
    notes = []

    run_id = receipt.get("shipped_from_run", "?")
    attempts = next((r["attempts"] for r in repro if r.get("run") == run_id), None)
    repairs = next((r.get("repairs", 0) for r in repro if r.get("run") == run_id), None)
    n_pass = sum(1 for r in repro if r.get("passed"))
    n_runs = len(repro)
    manual = receipt.get("post_hoc_manual_edit", False)

    attempt_txt = (f"{attempts}번째 시도" if attempts else "기록된 시도")
    repair_txt = (f"(수리 {repairs}단계)" if repairs else "")
    manual_txt = (" · **게이트 통과 후 수동 편집 있음**"
                  f"(`post_hoc_manual_edit`, {receipt.get('edit_timestamp_utc', 'n/a')})"
                  if manual else " · 수동 편집 없음")

    artifacts = (
        f"| **최종 영문 보고서** | [`report/final_report.pdf`](report/final_report.pdf) · "
        f"[`final_report.docx`](report/final_report.docx) · "
        f"[`final_report.md`](report/final_report.md) | **{pages}쪽**(≤20쪽 준수), 영문, "
        f"표 14개(`Table 2c` 포함), 그림 14개, 참고문헌 32편 |\n"
        f"| **Solar Pro 4 증빙** | "
        f"[`report/solar_generation_receipt.json`](report/solar_generation_receipt.json) · "
        f"[`solar_reproducibility_summary.json`](report/solar_reproducibility_summary.json) · "
        f"[`solar_frozen_prompt.md`](report/solar_frozen_prompt.md) | "
        f"`{receipt.get('response_model', '?')}` (Upstage API), **{n_pass}/{n_runs} 독립 실행 통과 · "
        f"채택 실행(run {run_id})은 {attempt_txt}{repair_txt}에서 전체 게이트 통과**"
        f"([`final_report_gate_log.txt`](report/final_report_gate_log.txt)), "
        f"4종 SHA-256 검증{manual_txt} |")
    text, ok = _replace_block(text, "artifacts", artifacts)
    notes.append(f"artifacts block {'synced' if ok else 'MARKERS MISSING'} "
                 f"(pages={pages}, run={run_id}, {n_pass}/{n_runs})")

    tok = (receipt.get("tokens") or {}).get("prompt_tokens")
    chars = receipt.get("prompt_chars")
    context = (
        f"| 컨텍스트 | 모델 최대 (`512K`) | 위 설정의 귀결 |\n"
        f"\n"
        f"> **프롬프트 크기 각주.** 고정 프롬프트는 디스크상 `{chars:,}`바이트"
        f"(`report/solar_frozen_prompt.md`, SHA-256 `{receipt.get('frozen_prompt_sha256', '?')[:12]}…`)이고, "
        f"`call_solar()`는 이를 자르지 않고 그대로 전송한다. 그런데 같은 호출의 영수증 "
        f"`tokens.prompt_tokens`는 `{tok:,}`로 기록된다 — 바이트당 "
        f"`{chars / tok:.1f}`자로, 일반적인 토크나이저 비율과 맞지 않는다. 이 값은 제공자(Upstage)가 "
        f"반환한 집계를 그대로 옮긴 것이며, 이 저장소는 이를 재계산하지 않는다. "
        f"프롬프트의 실제 크기는 토큰 수가 아니라 위 바이트 수와 SHA-256으로 검증한다.")
    text, ok = _replace_block(text, "context", context)
    notes.append(f"context block {'synced' if ok else 'MARKERS MISSING'} "
                 f"(prompt_tokens={tok}, bytes={chars})")

    rows = "\n".join(f"| `{label}` | `experiment/figures/{fname}` | {sec}절 |"
                     for label, fname, sec in _fig_sequence())
    figmap = ("| 보고서 표기 | 파일 | 수록 절 |\n|---|---|---|\n" + rows)
    text, ok = _replace_block(text, "figmap", figmap)
    notes.append(f"figmap block {'synced' if ok else 'MARKERS MISSING'} "
                 f"({len(_fig_sequence())} rows from FIG_SEQUENCE)")

    text, n = re.subn(r"(?:AUTOSYNC:pages|\d+)(쪽, ≤20쪽 준수)",
                      lambda m: f"{pages}{m.group(1)}", text)
    notes.append(f"repository-tree page count: {n} occurrence(s) -> {pages}쪽")

    if text != before:
        path.write_bytes(text.encode("utf-8"))
    notes.append("README.md " + ("rewritten" if text != before else "already in sync"))
    return notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", type=int, required=True, help="passing run id to ship")
    args = ap.parse_args()

    print(f"== 1. ship run{args.run}")
    p = run([sys.executable, str(SKILL / "run_solar_report.py"), "--ship", str(args.run)])
    print(p.stdout.strip() or p.stderr.strip())
    if p.returncode != 0:
        return p.returncode

    print("\n== 2. build PDF + DOCX through the QA gate")
    p = run([sys.executable, str(SKILL / "validate_and_build.py"),
             "--input", str(REPORT / "final_report.md"),
             "--facts", str(ROOT / "experiment" / "verified_facts.json"),
             "--output", str(REPORT / "final_report.pdf"),
             "--docx", str(REPORT / "final_report.docx"),
             "--figures", str(ROOT / "experiment" / "figures"),
             "--tables", str(ROOT / "experiment" / "tables")])
    gate = p.stdout
    print("\n".join(l for l in gate.splitlines()
                    if re.match(r"\s*(FAIL|WARN)\s+\[", l) or l.startswith("RESULT")))
    if p.returncode != 0:
        print(p.stderr[-2000:])
        return p.returncode

    print("\n== 3. record the built PDF and DOCX in solar_generation_receipt.json")
    # --ship hashes the markdown and the prompt; the PDF and the DOCX exist
    # only after step 2, so their hashes are taken here, from the bytes the
    # builder wrote, and the receipt is rewritten once with LF endings
    rpath = REPORT / "solar_generation_receipt.json"
    receipt = json.loads(rpath.read_text(encoding="utf-8"))
    for key, name in (("pdf", "final_report.pdf"), ("docx", "final_report.docx")):
        sha, n = sha256_file(REPORT / name)
        receipt[f"{key}_sha256"] = sha
        receipt[f"{key}_bytes"] = n
    receipt["hash_basis"] = (
        "SHA-256 over the bytes on disk: markdown_* describe "
        "report/final_report.md (UTF-8, LF), prompt_* describe "
        "report/solar_frozen_prompt.md (UTF-8, LF), pdf_* and docx_* describe "
        "report/final_report.pdf and report/final_report.docx as built from "
        "that markdown; all four reproduce under Get-FileHash -Algorithm SHA256")
    rpath.write_bytes((json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
                      .encode("utf-8"))

    print("\n== 4. verify solar_generation_receipt.json against the bytes on disk")
    receipt = json.loads(rpath.read_text(encoding="utf-8"))
    checks = [("markdown", REPORT / "final_report.md",
               receipt["markdown_sha256"], receipt["markdown_chars"]),
              ("prompt", REPORT / "solar_frozen_prompt.md",
               receipt["prompt_sha256"], receipt["prompt_chars"]),
              ("pdf", REPORT / "final_report.pdf",
               receipt["pdf_sha256"], receipt["pdf_bytes"]),
              ("docx", REPORT / "final_report.docx",
               receipt["docx_sha256"], receipt["docx_bytes"])]
    all_ok = True
    for label, path, want_sha, want_len in checks:
        got_sha, got_len = sha256_file(path)
        ok = (got_sha == want_sha and got_len == want_len)
        all_ok &= ok
        print(f"  {'OK  ' if ok else 'FAIL'} {label:9s} {path.name:20s} "
              f"{got_len:>9,} bytes  sha256={got_sha}")
        if not ok:
            print(f"       receipt says {want_len:,} bytes sha256={want_sha}")

    print("\n== 5. shipped artefacts")
    m = re.search(r"\[E pdf build\]\s*(\d+) pages", gate)
    pages = int(m.group(1)) if m else -1
    w = re.search(r"\[B word budget\]\s*body (\d+) words \(references (\d+)", gate)
    body_words = int(w.group(1)) if w else -1
    refs = int(w.group(2)) if w else -1
    for name in ("final_report.md", "final_report.pdf", "final_report.docx",
                 "solar_generation_receipt.json"):
        f = REPORT / name
        print(f"  {name:32s} {f.stat().st_size:>9,} bytes")
    f = REPORT / "solar_reproducibility_summary.json"
    repro = json.loads(f.read_text(encoding="utf-8"))
    n_pass = sum(1 for r in repro if r["passed"])
    calls = sum(r["attempts"] for r in repro) + sum(r.get("repairs", 0) for r in repro)
    print(f"  solar_reproducibility_summary.json  {n_pass}/{len(repro)} runs passing "
          f"({calls} Solar calls)")

    print("\n== 6. sync README.md with the receipt")
    for note in sync_readme(receipt, repro, pages):
        print(f"  {note}")

    errors = len([l for l in gate.splitlines() if re.match(r"\s*FAIL\s+\[", l)])
    warns = len([l for l in gate.splitlines() if re.match(r"\s*WARN\s+\[", l)])
    print(f"\nSUMMARY  pages={pages}  body_words={body_words}  refs={refs}  "
          f"gate={errors} errors / {warns} warnings  "
          f"receipt_hashes={'MATCH' if all_ok else 'MISMATCH'}  "
          f"reproducibility={n_pass}/{len(repro)}")
    return 0 if (all_ok and errors == 0 and warns == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
