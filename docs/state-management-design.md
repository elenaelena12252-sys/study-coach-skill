# Stateful Agent Engineering: 4 Patterns for Long-Horizon Exam Prep

Standard chat sessions are stateless beyond a single context window. Preparing for a 6-month certification requires treating an AI coding/workspace agent like a **stateful software system with strict memory hierarchy and write-through guarantees**.

---

## Pattern 1: Tiered Memory Hierarchy (Hot vs. Cold State)

| Memory Tier | File | Size Cap | Read Frequency |
| :--- | :--- | :--- | :--- |
| **Hot State** | `status_summary.md` | Strict `<= 50 lines` | Every session cold start |
| **Warm State** | `error_log_<subject>.md` (Active Queue only) | Bounded by open misses | Daily drills for current subject |
| **Cold State** | `study_roadmap.md`, `progress_log.md`, Mastered Archive | Unbounded | Weekly Sunday checkpoint only |

**Why it matters**: Loading a 22-week syllabus + 200 historical notes into every drill session burns context tokens, raises latency, and induces "lost-in-the-middle" instruction decay. Enforcing a `<= 50 line` summary header (verified programmatically via `scripts/check_due_reviews.py`) keeps every new session fast, cheap, and razor-sharp.

---

## Pattern 2: Mandatory 48-Hour Spaced-Repetition Gate

Passive re-reading creates high fluency illusion and low exam retention. Instead of trusting learner willpower, the cold-start protocol places a **deterministic gate** at session start:
- Every missed or lucky-guess item receives `status = 🟡` and `due_date = today + 2 days`.
- On any subsequent session where `due_date <= today`, the agent intercepts the flow with 2–3 variant recall drills before unlocking new topics.
- Graduation to `🟢` (and archiving out of the Hot/Warm working set) requires BOTH passing a variant question AND a 2-sentence plain-language teach-back.

---

## Pattern 3: Four-Way Root-Cause Separation

Especially for non-native English candidates sitting English-language exams (CFA, GRE, USMLE, IELTS), conflating vocabulary failures with conceptual gaps leads to wasted re-watching of lectures. Tagging every error strictly into:
1. `Language/Vocab` (did not recognize exam phrasing)
2. `Stem Misread` (missed qualifiers like *least likely*, *except*, *net of*)
3. `Concept Gap` (underlying model/formula not understood)
4. `Calculation Slip` (sign/unit/calculator input error)

turns the error log into actionable diagnostic data at weekly checkpoints.

---

## Pattern 4: Immediate Write-Through + Context-Rotation Guard

Long study chats suffer two silent failure modes:
1. **Lost Progress**: Relying on "summarize and save at the end" fails whenever a user closes the laptop mid-session. **Fix**: Write to disk in the *same turn* after each batch, paired with a single-line verifiable data receipt (`[Saved: ...]`).
2. **Context Drift & Multimodal Bloat**: Uploading 10+ question screenshots causes severe token cost spikes and accuracy degradation. **Fix**: Enforce a proactive rotation threshold at **15–20 turns or 8–10 screenshots** — flush state cleanly and hand the user a 1-line resume command (`Continue <Subject> <Module>`) for a fresh context window.
