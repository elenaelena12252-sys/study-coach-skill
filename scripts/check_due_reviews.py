#!/usr/bin/env python3
"""
study-coach-skill — Zero-Dependency Cold-Start & Spaced-Repetition Auditor

Checks:
  1. Whether `status_summary.md` obeys the strict `<= 50 lines` cold-start token cap.
  2. All `error_log_*.md` files (Active Review Queue section only — ignores Mastered Archive)
     to list overdue 48-hour spaced-repetition items (`due_date <= today`).

Usage:
  python scripts/check_due_reviews.py --dir ./templates [--date YYYY-MM-DD] [--json]
"""

import argparse
import datetime as dt
import json
import re
from pathlib import Path


def parse_active_errors(md_path: Path) -> list[dict]:
    text = md_path.read_text(encoding="utf-8", errors="ignore")
    # Only scan the Active Review Queue (stop before Mastered Archive)
    active_part = re.split(r"^##\s+(?:Mastered Archive|已通关归档区)", text, maxsplit=1, flags=re.M)[0]
    blocks = re.split(r"(?=^###\s+)", active_part, flags=re.M)

    items = []
    for blk in blocks:
        blk = blk.strip()
        if not blk.startswith("### "):
            continue
        header = blk.splitlines()[0].lstrip("#").strip()
        m_status = re.search(r"\*\*Status\*\*\s*[:：]\s*`?([^`\n]+)`?", blk)
        m_due = re.search(r"\*\*(?:Due Date|复测日)\*\*\s*[:：]\s*`?(\d{4}-\d{2}-\d{2})`?", blk)
        m_cause = re.search(r"\*\*(?:Root Cause|错因)\*\*\s*[:：]\s*`?([^`\n]+)`?", blk)
        status = m_status.group(1).strip() if m_status else "🟡"
        due = m_due.group(1).strip() if m_due else ""
        cause = m_cause.group(1).strip() if m_cause else "Unspecified"
        if "🟢" in status:
            continue
        items.append({
            "file": md_path.name,
            "title": header,
            "status": status,
            "due_date": due,
            "root_cause": cause,
        })
    return items


def main():
    parser = argparse.ArgumentParser(description="Audit Study Coach token budget and due 48h reviews.")
    parser.add_argument("--dir", required=True, help="Path to local study tracker directory")
    parser.add_argument("--date", default="", help="Reference date YYYY-MM-DD (defaults to today)")
    parser.add_argument("--max-summary-lines", type=int, default=50, help="Max allowed lines in status_summary.md")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    tracker = Path(args.dir)
    ref_date = dt.date.fromisoformat(args.date) if args.date else dt.date.today()

    # 1. Check status_summary.md line budget
    summary_candidates = [tracker / "status_summary.md", tracker / "当前状态摘要.md"]
    summary_file = next((p for p in summary_candidates if p.exists()), None)
    summary_lines = 0
    summary_ok = None
    if summary_file:
        summary_lines = len(summary_file.read_text(encoding="utf-8", errors="ignore").splitlines())
        summary_ok = summary_lines <= args.max_summary_lines

    # 2. Scan error logs
    err_files = sorted(
        list(tracker.glob("error_log*.md")) + list(tracker.glob("错题_*.md"))
    )
    all_active = []
    due_now = []
    upcoming = []
    for ef in err_files:
        for item in parse_active_errors(ef):
            all_active.append(item)
            if item["due_date"]:
                d = dt.date.fromisoformat(item["due_date"])
                if d <= ref_date:
                    due_now.append(item)
                else:
                    upcoming.append(item)
            else:
                due_now.append(item)

    due_now.sort(key=lambda x: x["due_date"] or "0000-00-00")

    result = {
        "reference_date": ref_date.isoformat(),
        "summary_file": summary_file.name if summary_file else None,
        "summary_lines": summary_lines,
        "summary_budget_limit": args.max_summary_lines,
        "summary_budget_ok": summary_ok,
        "error_files_scanned": len(err_files),
        "active_error_count": len(all_active),
        "due_now": due_now,
        "upcoming": upcoming,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"=== Study Coach Cold-Start Audit ({ref_date.isoformat()}) ===")
    if summary_file:
        tag = "OK" if summary_ok else "OVER BUDGET — TRIM NOW!"
        print(f"Status Summary Budget : {summary_lines} / {args.max_summary_lines} lines [{tag}] ({summary_file.name})")
    else:
        print("Status Summary Budget : [NOT FOUND] Expected status_summary.md")
    print(f"Active Error Logs     : {len(err_files)} file(s) scanned, {len(all_active)} open error(s)")
    if due_now:
        print(f"Overdue Reviews       : {len(due_now)} item(s) DUE NOW -> Run 3-5 min spaced-repetition gate first!")
        for it in due_now:
            print(f"  - [DUE {it['due_date'] or 'UNSET'} | {it['status']} | {it['root_cause']}] {it['file']} :: {it['title']}")
    else:
        print("Overdue Reviews       : 0 items due -> Clear to start new module!")


if __name__ == "__main__":
    main()
