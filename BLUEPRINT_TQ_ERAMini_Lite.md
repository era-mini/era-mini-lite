# BLUEPRINT_TQ — ERA Mini Lite

| Item | Value |
|---|---|
| Package | ERA Mini Lite — rules, templates and two skills for disciplined AI coding |
| Version | 1.0.5 |
| Status | RELEASE |
| Works with | Claude Code, Codex, Antigravity |
| License | MIT (`LICENSE`, credits in `NOTICE.md`) |
| Name | TQ = overview (map of the whole package) |

> This blueprint is a map. It grants no rights and holds no rules of its own: if it disagrees with `AGENTS.md`, `AGENTS.md` is right.
> Vietnamese version: `docs/vi/BLUEPRINT_TQ_ERAMini_Lite.vi.md`. Changes per version: `CHANGELOG.md`.

## 0. How to read this
- Section 1 says what Lite is for. Section 2 is the folder tree: read it first if you only have one minute.
- Section 3 shows how the parts connect, section 4 a normal working day, section 5 the upgrade path.
- Want the same kind of map for your own project? Copy `templates/BLUEPRINT_TQ.md`.

## 1. What it is, and for whom
- **Goal:** make an AI coding assistant work like a careful colleague: evidence for every claim, small work packages,
  a separate read-only reviewer, a clean repo after each task.
- **For:** solo developers and small teams who use Claude Code, Codex or Antigravity on a real project.
- **Scope:** one rule file (`AGENTS.md`), a task list, an idea inbox, four templates, a read-only reviewer,
  two skills, and an install script that links the skills for each tool.
- **Not included:** servers, paid services, network calls, changes to your machine-wide settings.
- **Where it installs:** per project, only into the folder you choose; nothing for the whole machine and no change to
  the tools' own settings. The package folder only keeps the package for reinstalling and upgrading. With only one or
  two of the three tools, the other tools' parts just sit unused. Details: section "Where it installs" in `README.md`.

## 2. Standard folder tree
The package, as you download it:
```text
era-mini-lite/
├── AGENTS.md                      the project rules (the AI loads this)
├── CLAUDE.md                      one line, @AGENTS.md, so Claude Code loads the same rules
├── README.md                      start here
├── INSTALL_FOR_AI.md              steps for an AI asked to install Lite (stays in the package)
├── BLUEPRINT_TQ_ERAMini_Lite.md   this map
├── CHANGELOG.md                   what changed in each version
├── LICENSE                        MIT
├── NOTICE.md                      name and credits
├── TASKS.md                       task list: one checkbox line per task, Handoff section at the end
├── IDEA_INBOX.md                  ideas and rules not settled yet
├── install.cmd                    installer for Windows (plain cmd.exe, runs on a default Windows)
├── Cai_ERA_Mini_Lite.cmd          Windows, double-click: install into one project (asks first)
├── Go_ERA_Mini_Lite.cmd           Windows, double-click: remove from one project (asks first)
├── install.ps1                    installer for Windows PowerShell, when scripts are allowed
├── install.sh                     installer for macOS and Linux (bash)
├── .gitattributes                 line endings: LF everywhere, CRLF for .cmd files
├── .gitignore                     secrets, drafts, experiments, skill links
├── .claude/
│   └── agents/reviewer.md         read-only reviewer for Claude Code (Read, Grep, Glob)
├── docs/
│   ├── CODEX_REVIEW.md            the same review on Codex and Antigravity
│   └── vi/                        Vietnamese copies: AGENTS, README, this blueprint
├── skills/                        the one real copy of each skill
│   ├── surgeon-editor/            edit exactly where needed; checker script + 43 tests
│   └── kiss-trimmer/              trim long functions, deep nesting, "just in case" code
├── templates/
│   ├── REPORT.md                  progress report
│   ├── HANDOFF.md                 session handoff
│   ├── BUG_REPORT.md              plain-language bug report
│   └── BLUEPRINT_TQ.md            blank map for your own project
├── tests/                         installer tests: test_install.py (ps1, sh), test_install_cmd.py (cmd)
├── _playground/                   code experiments (kept out of git)
└── _scratch/                      markdown drafts (kept out of git)
```

Your project after running the installer:
```text
your-project/
├── AGENTS.md  CLAUDE.md  TASKS.md  IDEA_INBOX.md
├── BLUEPRINT_TQ_<Project>.md      optional: your own map, from templates/BLUEPRINT_TQ.md
├── skills/surgeon-editor/  skills/kiss-trimmer/        the real files
├── .claude/skills/<skill>  → skills/<skill>            link, for Claude Code
├── .agents/skills/<skill>  → skills/<skill>            link, for Codex and Antigravity
├── .claude/agents/reviewer.md
├── docs/CODEX_REVIEW.md  docs/vi/AGENTS.vi.md
├── docs/era-mini-lite/LICENSE  docs/era-mini-lite/NOTICE.md
├── .gitignore  .gitattributes    your own lines kept; missing ones printed
├── templates/
├── reports/                       deliverables for you, created when needed
└── _playground/  _scratch/
```
The installer never overwrites a file you already have; it says "skipped" instead.
Links are made fresh on each machine (junctions on Windows, relative symlinks on macOS and Linux),
so after cloning the project somewhere else, run the installer again.

## 3. How the parts connect
```mermaid
flowchart LR
  Owner[You, the project owner] -->|asks, approves| AI[Managing AI]
  AI -->|loads| Rules[AGENTS.md]
  Claude[CLAUDE.md] -->|@AGENTS.md| Rules
  AI -->|plans and ticks| Tasks[TASKS.md]
  AI -->|unsettled ideas| Inbox[IDEA_INBOX.md]
  AI -->|uses| Skills[skills/]
  Links[.claude/skills + .agents/skills] -->|link to| Skills
  AI -->|reports with| Tpl[templates/]
  Reviewer[Read-only reviewer] -->|checks the work, gives PASS_SCOPED or FAIL| AI
```
- One rule file for three tools: Claude Code reaches it through `CLAUDE.md`, Codex and Antigravity read `AGENTS.md`.
- One copy of each skill: the tool folders only link to `skills/`, so the copies can never drift apart.
- The maker is never the checker: the reviewer only reads (`.claude/agents/reviewer.md`, `docs/CODEX_REVIEW.md`).

## 4. A day with Lite
1. Open the project in your AI tool. It loads `AGENTS.md` and reads the first two lines of `IDEA_INBOX.md`.
2. You describe the job. The AI writes a plan: stages of at most 8 files, work packages of at most 200 lines of diff.
3. It works package by package: experiments in `_playground/`, drafts in `_scratch/`, real files only once they work.
4. After each package: clean up, tick `TASKS.md`, one local commit.
5. The reviewer checks the work against real command output and gives a scoped verdict.
6. At the end of a stage the AI closes the books and reports with `templates/REPORT.md`, ending in two lines:
   the ledger state and what you need to do (often nothing).
7. It stops and asks you only before pushing online, deleting data permanently, spending money or touching secrets.

## 5. Upgrade path
Lite is the free starting point of ERA Mini. Larger editions add more skills, plugging skills in and out per task,
and a fuller review board. Links will be added here when they are published.

## 6. Known limits
- Not yet checked end to end on every tool; use Quick start step 3 in `README.md` to check your setup.
- The installers were tested on Windows; macOS and Linux runs are not tested yet.
- The two skills are written in Vietnamese; their names and commands are in English.
