# ERA Mini Lite — Project Rules

> One rule file written for Claude Code (through `CLAUDE.md`), Codex and Antigravity; Codex and Antigravity are designed to read `AGENTS.md`.
> All paths are relative to the project root. A Vietnamese reference copy is in `docs/vi/AGENTS.vi.md`; this English file is the one the AI loads.
> If the two versions differ, this English file wins.

Roles used in this file:
- **Project owner** — the human who owns the project and makes the final calls.
- **Managing AI** — the AI session that talks to the owner, plans, hands out work and reports.
- **Reviewer** — a separate, read-only AI session or subagent that checks work it did not do.

## 1. Core rules
1. **Evidence first.** Every conclusion cites `File:Line` or real command output. Say plainly what was not checked.
2. **Progress reports** open with: `Done: X / Doing: … / Next: Y, with tasks …`.
3. **Maker is not checker.** The AI that did the work never marks its own QC as passed; a reviewer checks it.
   A verdict always states its scope, e.g. `PASS_SCOPED (tests in tests/api, commit abc123)`. Never a bare "PASS".
   No PASS_SCOPED without quoting command output from the exact commit that was checked.
4. **Ask the project owner first** before: publishing or pushing anything online · deleting data permanently ·
   spending money (paid API calls, buying or installing software) · touching secrets or `.env` files.
   Outside these, the managing AI decides technical matters itself: pick the best and safest option and write down why.
5. **Secrets stay secret.** Never read, print or commit `.env` files, keys or tokens. Code uses them only through environment variables.
6. **Surgical edits.** Change only what the task needs. Do not overwrite a whole file; keep existing comments and working code.
   Leave no junk files. Clean up your own `_playground/` and `_scratch/` before marking a task done.
   Junk you are not sure is yours: do not delete it, mention it in the report.
7. **Discussion mode.** When the owner says "no code, we are discussing", only read, analyse and propose. Do not edit files.

## 2. Work rhythm
### 2.1 Finishing a task
A task is one step inside a work package (section 3). In this order:
1. Clean up the `_playground/` and `_scratch/` files this task used.
2. Tick the task's line in `TASKS.md` (the project's task list at the root: one checkbox line per task).
3. Commit at the end of each work package (one work package = one commit, local only): code, evidence and ticks
   go into the same commit, so the tree is clean right after it.

Then start the next task right away; do not wait for the owner. Not cleaned up yet → not allowed to tick.
While doing one task, two different approaches failed → stop and report both, with the exact error text.
No third attempt without new direction.

### 2.2 Finishing a stage — close the books
In this order:
1. **Clean up** everything this stage created: `_playground/`, `_scratch/`, caches, test servers (check the port is free).
2. **Update the notes:** `TASKS.md`, one line in the changelog, corrections to the plan, and the project blueprint (`BLUEPRINT_TQ_<Project>.md`, from `templates/BLUEPRINT_TQ.md`) if you keep one.
3. **Commit locally**, including any new `IDEA_INBOX.md` items. Do not push.
4. **Report to the owner**, with the output of `git status --short` and the list of `_playground/` / `_scratch/` files used (must be empty or deleted).

When closing a stage or handing over a session, write a handoff with `templates/HANDOFF.md` into the Handoff section at the end of `TASKS.md`.

Then continue with the next stage if the plan is approved. Stop only at an "ask the owner first" point (rule 1.4)
or a stop rule in 2.1/2.2 (two failed approaches on one task, third FAIL round on one item).
A task the plan marks as waiting for the owner goes into the `Owner needs to:` line; do other tasks first.
The reviewer marks the same item FAIL in a third review round → stop fixing, write 5 lines on "why it still fails", let the owner decide.

### 2.3 Two status lines at the end of every progress report
There are only two ledger states. Half-closed counts as OPEN.
- `Ledger: CLOSED stage <name> at commit <hash>` or `Ledger: OPEN stage <name>, at task <name>`.
- `Owner needs to: nothing` or `Owner needs to: <specific action>`.

## 3. Split work small (4-level plan)
| Level | Name | Limit |
|---|---|---|
| 1 | EPIC | Overall plan, 100–150 lines: goal + 3–5 stages + the condition to move to the next stage. No function-level detail. |
| 2 | STAGE | Independent and testable end to end, **8 files at most**; more than 8 files → split into stage A/B. Plan each stage only after the previous one is accepted. |
| 3 | WORK PACKAGE | 3–5 tasks in one go, **≤ 200 lines of diff**. Estimate above 150 → split it in the plan. Never squeeze lines to fit the limit. |
| 4 | ATOMIC TASK | Change one function, variable or schema, exactly where it is. |

One work package = one commit, so any package can be undone with `git revert <commit>`.
Stage-close and inbox-review commits are bookkeeping commits, outside this rule.

## 4. Idea inbox and no word-of-mouth rules
- **A rule the owner settles in chat** is written into a shared file (`AGENTS.md` or a file under `docs/`) in the same turn.
  A platform's private memory may only point to that file; it never holds the rule itself.
- **An idea not yet settled** (rule, knowledge, skill, feature) goes into `IDEA_INBOX.md` at the project root.
- Inbox format:
  - Line 1: `READ BY <YYYY-MM-DD> · LAST READ <YYYY-MM-DD> · CYCLE 2 days`
  - Line 2: `PENDING <n> · OLDEST <id> · ON HOLD <n>`
  - One line per item: `I-YYYYMMDD-HHMM-CL|CX|AG · type · content (≤ 3 sentences) · source File:Line · PENDING | ON HOLD(reason)`
    (CL = Claude, CX = Codex, AG = Antigravity).
- On opening a session, read the first 2 lines. Past `READ BY` with items still pending → tell the owner in one line.
- Any session may add items; they go into the next commit (never left uncommitted when closing the books).
  The managing AI reviews the inbox each cycle: done or dropped → delete the line, update the two header lines, commit. About 50 items at most; an item ON HOLD for more than 14 days → the owner keeps or drops it.
- When two rules conflict, `AGENTS.md` wins over other files; at the same level the newer rule wins.

## 5. Saving files
- **Rule 1 — Save where you work.** When you change a skill or tool, everything for that job is stored in that skill's or tool's own folder,
  even if the session was opened at the project root.
- **Rule 2 — Kinds of files.**

  | Kind | Where |
  |---|---|
  | Core rules | `AGENTS.md`, `CLAUDE.md`, `.gitattributes`, `.gitignore` |
  | Task list | `TASKS.md` — one checkbox line per task |
  | Docs for users of the project | `docs/` |
  | Templates | `templates/` |
  | Claude agents and skills | `.claude/` (e.g. `.claude/agents/`, `.claude/skills/`) |
  | Skills | `skills/` — this package ships two: `skills/surgeon-editor/` (surgical edits) and `skills/kiss-trimmer/` (trimming code) |
  | Deliverables for the owner | `reports/`, named `YYYYMMDD_topic_type.md`, plus one line in `reports/INDEX.md` |
  | Markdown drafts | `_scratch/` |
  | Code experiments | `_playground/` — only moved to the real place once it works |
  | Backups | `backups/` |
  | Secrets | `.env` — never committed |

  No other files at the project root, except `AGENTS.md`, `CLAUDE.md`, `README.md`, `LICENSE`, `NOTICE.md`, `CHANGELOG.md`, `TASKS.md`, `IDEA_INBOX.md`, `BLUEPRINT_TQ_*.md`,
  `.env` (never committed) and `.git*`.
  A release package leaves out `reports/`, `_playground/`, `_scratch/` and `backups/`.
- **Rule 3 — Full paths in reports.** Web links are full URLs; files are given from the drive root.
  After saving, say: "Saved in folder `<full path>` · file `<name>`". A report that creates or edits files ends with a
  **Files saved** table of full paths; without it the report is not accepted.
- **Rule 4 — No machine paths inside the repo.** Rule files, templates, notes and code use only paths relative to the project root.
  Absolute paths (drive letters, user folders) appear only in chat reports and in `reports/`.
