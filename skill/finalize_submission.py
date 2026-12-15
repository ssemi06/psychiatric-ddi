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

    errors = len([l for l in gate.splitlines() if re.match(r"\s*FAIL\s+\[", l)])
    warns = len([l for l in gate.splitlines() if re.match(r"\s*WARN\s+\[", l)])
    print(f"\nSUMMARY  pages={pages}  body_words={body_words}  refs={refs}  "
          f"gate={errors} errors / {warns} warnings  "
          f"receipt_hashes={'MATCH' if all_ok else 'MISMATCH'}  "
          f"reproducibility={n_pass}/{len(repro)}")
    return 0 if (all_ok and errors == 0 and warns == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
