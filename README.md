# ERA Mini Lite

A small set of rules, templates and two skills that ask an AI coding assistant to work with discipline:
evidence for every claim, small work packages, a separate read-only reviewer, and a clean repo after each task.
One rule file written for Claude Code, Codex and Antigravity.
Tested on: not yet checked end to end on each tool (2026-12-24). Use Quick start step 3 to check your own setup.

Vietnamese version: [`docs/vi/README.vi.md`](docs/vi/README.vi.md).
Map of the whole package, with the standard folder tree: [`BLUEPRINT_TQ_ERAMini_Lite.md`](BLUEPRINT_TQ_ERAMini_Lite.md).

## What is inside
| Path | What it is |
|---|---|
| `AGENTS.md` | The project rules. Codex is designed to read it directly; Antigravity should (see Quick start). |
| `CLAUDE.md` | One line, `@AGENTS.md`, so Claude Code loads the same rules. |
| `TASKS.md` | Task list template: one checkbox line per task, plus a Handoff section. |
| `IDEA_INBOX.md` | Inbox for ideas and rules not settled yet (format in `AGENTS.md` section 4). |
| `templates/` | `REPORT.md` (progress report), `HANDOFF.md` (session handoff), `BUG_REPORT.md` (plain-language bug report), `BLUEPRINT_TQ.md` (map of your own project). |
| `.claude/agents/reviewer.md` | Read-only reviewer subagent for Claude Code (tools: Read, Grep, Glob). |
| `docs/CODEX_REVIEW.md` | How to run the same read-only review on Codex and Antigravity. |
| `skills/surgeon-editor/` | Skill: edit exactly where needed, never rewrite a whole file. Has a checker script and tests. |
| `skills/kiss-trimmer/` | Skill: trim long functions, deep nesting, duplicate and "just in case" code. |
| `docs/vi/AGENTS.vi.md` | Vietnamese reference copy of the rules. The English `AGENTS.md` wins if they differ. |
| `install.ps1`, `install.sh` | Installers for Windows and for macOS/Linux (section Install). Tests: `tests/test_install.py`. |
| `BLUEPRINT_TQ_ERAMini_Lite.md` | Map of the package: folder tree, how the parts connect, a day with Lite. |

The two skills are written in Vietnamese; the AI reads them fine, and their names and commands are in English.

## Quick start
1. **Install into your project** with the installer (next section). It copies the files and links the two skills.
2. **Open the project in your AI tool.**
   - **Claude Code:** start it in the project root. `CLAUDE.md` contains `@AGENTS.md`, so the rules load automatically.
   - **Codex:** start it in the project root. Codex is designed to read `AGENTS.md` by itself.
   - **Antigravity:** open the project folder. It should read `AGENTS.md`; if not, ask it to read `AGENTS.md` first.
3. **Check that the rules are loaded.** Ask: "Where do markdown drafts go in this project?"
   The answer should be `_scratch/` (`AGENTS.md` section 5, Rule 2).
4. **Plan your first task in `TASKS.md`**, then let the AI work. Each work package ends in one local commit.

## Install
Unpack the package anywhere, then run the installer from the package folder with your project folder as the target.
Try it first with `-WhatIf` (PowerShell) or `--dry-run` (bash): it prints what it would do and writes nothing.

Windows (PowerShell):
```powershell
.\install.ps1 -Target ..\your-project
```
macOS / Linux (also Git Bash on Windows):
```bash
bash install.sh ../your-project
```
What it does:
- Copies the rules, task list, idea inbox, templates, reviewer and the two skills into your project.
  A file you already have is never overwritten; the installer says `skipped`.
- Leaves your own `.gitignore` and `.gitattributes` as they are and prints the lines to add yourself.
- Puts `LICENSE` and `NOTICE.md` in `docs/era-mini-lite/`, so they do not clash with your project's own license.
- Links `.claude/skills/<skill>` (Claude Code) and `.agents/skills/<skill>` (Codex, Antigravity) to the one real copy
  in `skills/<skill>`: junctions on Windows (no admin rights needed), relative symlinks on macOS and Linux.
  Edit a skill once and every tool sees the change.
- Never deletes anything, needs no network, changes no machine-wide settings. Running it again is safe.

Good to know:
- The links are not committed (`.gitignore`). After cloning the project on another machine, run the installer again.
- Restart your AI tool after installing, so it sees the skills. Antigravity: if your version does not load
  `.agents/skills/`, ask it to read `skills/<name>/SKILL.md`.
- Upgrading from 0.1.0, where the skills were copied by hand: the installer leaves those copies alone and warns.
  Delete them yourself, then run it again. Your existing `AGENTS.md` is kept too: add the 1.0.0 rule changes
  listed in `CHANGELOG.md` by hand.
- If Windows will not run the script, that is PowerShell's execution policy or Smart App Control at work. Follow
  Microsoft's guide https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies
  (for a zip you downloaded and trust, it describes `Unblock-File`). Do not turn these protections off; use the manual copy instead.

### Manual copy (fallback)
Copy only what the installer copies, and keep every file your project already has (never copy over it):
- into the project root: `AGENTS.md`, `CLAUDE.md`, `TASKS.md`, `IDEA_INBOX.md`, `.claude/agents/reviewer.md`,
  `docs/CODEX_REVIEW.md`, `docs/vi/AGENTS.vi.md`, `templates/`, `skills/`, `_playground/`, `_scratch/`;
- `LICENSE` and `NOTICE.md` into `docs/era-mini-lite/`;
- `.gitignore` and `.gitattributes`: add their lines to yours by hand.

Do not copy `README.md`, `CHANGELOG.md`, `BLUEPRINT_TQ_ERAMini_Lite.md`, the installers or `tests/`: they belong to the package.
Then copy the skills to the folders your tools load (these are copies, so keep them in step yourself;
skip a skill folder that already exists there):
```bash
mkdir -p .claude/skills .agents/skills
cp -r skills/surgeon-editor skills/kiss-trimmer .claude/skills/
cp -r skills/surgeon-editor skills/kiss-trimmer .agents/skills/
```

## Requirements
- Git, and one of Claude Code, Codex or Antigravity.
- For the installer: Windows PowerShell 5.1 (built into Windows 10 and 11), or bash on macOS and Linux.
- Python 3.9+ is needed only for the `surgeon-editor` checker script (standard library only).
- `pytest` is needed **only to run the tests** of `surgeon-editor`. Using the skills does not need it.

Run the tests:
```bash
cd skills/surgeon-editor
python -B -m pytest -p no:cacheprovider -q -rs tests
```
Installer tests (standard library only, run from the package folder):
```bash
python -B -m unittest discover -s tests -v
```

## How a task flows
1. The managing AI writes a plan: stages of at most 8 files, work packages of at most 200 lines of diff (`AGENTS.md` section 3).
2. It works package by package. Code experiments go into `_playground/`, drafts into `_scratch/`.
3. A separate reviewer checks the work: on Claude Code the `reviewer` subagent, on Codex and Antigravity a read-only
   session (`docs/CODEX_REVIEW.md`). A verdict always has a scope, e.g. `PASS_SCOPED`, never a bare "PASS".
4. The AI cleans up, ticks `TASKS.md`, commits locally and reports with `templates/REPORT.md`.
   It asks you first before pushing, deleting data permanently, spending money or touching secrets (`AGENTS.md` rule 1.4).

## Results so far (internal check, 2026-12-24)
These numbers come from building this package and were checked inside the ERA Mini project; they are not a promise.
- `surgeon-editor`: 43 tests pass. Check it yourself with the test command above.
- Installers: 11 tests pass on Windows 11 (PowerShell 5.1 and Git Bash, 2026-12-25). macOS and Linux: not tested yet.
- The `reviewer` subagent, run on the draft rules, found 9 consistency issues, then 2 in the next round, before it gave
  `PASS_SCOPED` in round 3. You can repeat this kind of review on your own files with `.claude/agents/reviewer.md`.

## License
MIT, see [`LICENSE`](LICENSE). Please keep the name "ERA Mini" and the credits when you share it, see [`NOTICE.md`](NOTICE.md).
Changes are listed in [`CHANGELOG.md`](CHANGELOG.md).
