# Changelog

## 1.0.0 — 2026-12-25
- Installers `install.ps1` (Windows) and `install.sh` (macOS, Linux, Git Bash): copy the package into a project without overwriting anything, put `LICENSE` and `NOTICE.md` in `docs/era-mini-lite/`, and link `.claude/skills/` and `.agents/skills/` to the one real copy in `skills/`. Dry-run mode, safe to run again, never deletes. Tests in `tests/test_install.py`.
- `BLUEPRINT_TQ_ERAMini_Lite.md` (Vietnamese copy in `docs/vi/`): map of the package with the standard folder tree; `templates/BLUEPRINT_TQ.md` for your own project.
- `AGENTS.md`: `BLUEPRINT_TQ_*.md` allowed at the project root; closing a stage also updates the project blueprint, if you keep one.
- README: Install section uses the installers, manual copy kept as a fallback. `.gitignore` ignores the skill links.

## 0.1.0 — 2026-12-25
- First release of ERA Mini Lite: rules (`AGENTS.md`, Vietnamese copy in `docs/vi/`), `TASKS.md`, `IDEA_INBOX.md`, three templates, read-only `reviewer` agent with a Codex/Antigravity guide, skills `surgeon-editor` and `kiss-trimmer`, README in English and Vietnamese, MIT license and `NOTICE.md`.
- Deliverables for the owner go in `reports/`, so they never clash with `docs/` on Windows and macOS (folder names there ignore case).
