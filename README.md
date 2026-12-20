# study-coach-skill

**A token-disciplined, stateful spaced-repetition AI Agent Skill for long-horizon certification & exam prep (CFA, CPA, Bar Exam, IELTS, GRE, Medical Boards).**

[中文文档 (README_CN.md)](./README_CN.md) · [Stateful Agent Design Notes](./docs/state-management-design.md)

---

## The Problem With Using AI for Multi-Month Exam Prep

Using general-purpose AI chat to prepare for a 3–12 month exam almost always breaks down in week 3:

1. **Context Explosion & Amnesia**: Long study threads hit context limits, silently drop earlier mistakes, or force the model to re-read massive roadmaps every turn.
2. **Illusion of Competence**: AI happily explains concepts and praises your progress without enforcing spaced retrieval — so you nod along today and miss the exact same trap 48 hours later.
3. **Unstructured Error Logs**: Mixing language/reading errors, conceptual gaps, and arithmetic slips under "careless mistake" prevents targeted fixes.
4. **Silent State Loss**: Waiting until "end of session" to save progress means closing a tab loses your entire drill batch.

---

## Core Engineering Patterns (4-Mechanism State Loop)

```mermaid
flowchart LR
    S["New Session Cold Start"] --> R1["1. Minimal Read: status_summary <= 50 lines + Active Queue"]
    R1 --> G{"Overdue >= 48h Reviews?"}
    G -->|"Yes"| REV["2. Spaced-Repetition Gate: 2-3 Due Drills First"]
    G -->|"No"| PRE["3. Pre-Drill Bilingual Map & Trap Terms"]
    REV --> PRE
    PRE --> GR["4. Strict 3-Column Grading + 4-Way Root Cause"]
    GR --> WT["5. Immediate Write-Through + Single-Line Receipt"]
    WT --> ROT{"Turns >= 15-20 or Images >= 8-10?"}
    ROT -->|"Yes"| NEW["Flush State & Prompt Clean Session Rotation"]
    ROT -->|"No"| PRE
```

| Mechanism | Engineering Purpose |
| :--- | :--- |
| **1. Minimal Cold-Start Read (`≤ 50 lines`)** | Daily sessions load ONLY `status_summary.md` (strictly capped at 50 lines) + the current subject's Active Error Queue. Macro roadmaps are touched ONLY on weekly checkpoints. |
| **2. 48-Hour Spaced-Repetition Gate** | Every new session checks `due_date <= today`; overdue misses trigger a 3–5 minute recall quiz before unlocking new modules. |
| **3. Four-Way Error Taxonomy + Mastery Loop** | Every miss is tagged `Language / Misread / Concept / Calculation`. Mastery (`🟢`) requires passing a variant follow-up + 2-sentence plain-language teach-back; otherwise stays `🟡` for 48h re-test. |
| **4. Immediate Write-Through + Context Rotation** | Disk state updates in the *same turn* after each batch with a single-line verification receipt (`[Saved: Module X 8/10 · +2 errors · Next review YYYY-MM-DD]`), plus proactive session rotation at 15–20 turns or 8–10 screenshots. |

---

## Quick Start

### 1. Copy the Skill to Your Desktop AI Agent
Copy [`skill/SKILL.md`](./skill/SKILL.md) to your platform's skills directory and customize the exam profile block at the top (exam name, target date, pass threshold, tracker folder):
- **Antigravity**: `~/.gemini/config/skills/study-coach/SKILL.md`
- **Claude Code**: `~/.claude/skills/study-coach/SKILL.md`
- **Codex**: `~/.codex/skills/study-coach/SKILL.md`

### 2. Initialize Your Local Tracker Workspace
Copy the 4 starter files from [`templates/`](./templates/) into your local tracker folder (e.g., `~/study-tracker/`):
- `status_summary.md` — Active state header (strictly `≤ 50 lines`)
- `error_log_subject.md` — Two-zone error log (`Active Queue` + `Mastered Archive`)
- `study_roadmap.md` — Macro weekly plan (weekly checkpoint only)
- `progress_log.md` — Cumulative mastery & hours log

### 3. Run the Zero-Dependency State & Due-Review Auditor
Verify your `≤ 50 line` cold-start token budget and list all overdue 48-hour spaced-repetition items automatically:

```bash
python scripts/check_due_reviews.py --dir ./templates --date 2026-05-10
```

Example output:
```text
=== Study Coach Cold-Start Audit (2026-05-10) ===
Status Summary Budget : 34 / 50 lines [OK]
Active Error Logs     : 1 file scanned
Overdue Reviews       : 2 item(s) DUE NOW -> Run 3-5 min spaced-repetition gate before new material!
  - [DUE 2026-05-08 | 🟡 | Concept] error_log_subject.md :: E001 — Revenue Recognition: Principal vs. Agent
  - [DUE 2026-05-10 | 🟡 | Language] error_log_subject.md :: E002 — Free from Material Misstatement phrasing
```

---

## Repository Structure

```text
study-coach-skill/
├── skill/
│   └── SKILL.md                       # Generalized multi-exam Agent Skill protocol
├── templates/
│   ├── status_summary.md              # <=50-line cold-start state summary template
│   ├── error_log_subject.md           # Two-zone (Active / Mastered) error log template
│   ├── study_roadmap.md               # Weekly macro plan template
│   └── progress_log.md                # Longitudinal accuracy & hours log
├── scripts/
│   └── check_due_reviews.py           # Zero-dependency Python spaced-repetition & token-budget auditor
└── docs/
    └── state-management-design.md     # Deep dive on stateful long-horizon Agent design
```

---

## License

MIT
