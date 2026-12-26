# Changelog

## 1.0.3 — 2026-12-26
- `install.cmd`, `install.ps1`: the "target is inside the package folder" check follows junctions and symlinks first, so a link that points into the package (or a folder below such a link) is refused too. `install.sh` already did this (`pwd -P`); now a test shows it.
- `install.cmd`, `install.sh`: the check also works when the package sits at the root of a drive (`D:\`) or at `/`. `install.cmd` run from a drive root now copies the skills too (before, it skipped them).
- Tests: links into the package and a package at a drive root (Windows `subst`) for all three installers; `install.sh` check with `/` as the package. The `install.ps1`/`install.sh` case that tries a folder inside the package now runs on a copy of the package, not on the package itself.

## 1.0.2 — 2026-12-26
- `install.cmd`, `install.ps1`, `install.sh` refuse a target folder inside the package folder (before, `install.cmd` copied package files into the package). `install.cmd` still refuses the package folder itself; `install.ps1` and `install.sh` only make links there, as before.
- `tests/test_install_cmd.py`: new cases for a project folder named `dự án (a&b)` (install, then run again), for `.gitignore` lines with `"`, `&`, `%`, `!`, `^` and `)`, and for a target inside the package. `tests/test_install.py`: the target-inside-the-package case for `install.ps1` and `install.sh`.
- README (EN, VI) "To remove it": remove a skill link with `cmd /c rmdir <link>` on Windows or `rm <link>` on macOS and Linux; never `Remove-Item -Recurse` or `rmdir /s` on a link, which can delete the real files in `skills/`.
- README (EN, VI): the package folder example is `D:\ERA-Mini-Lite` everywhere, as in `INSTALL_FOR_AI.md`.

## 1.0.1 — 2026-12-25
- New `install.cmd`: installer in plain cmd.exe for Windows. A default Windows (PowerShell execution policy `Restricted`) refuses to run `install.ps1`; `install.cmd` runs there without turning any protection off. Same behaviour as `install.ps1`: never overwrites, keeps your `.gitignore`/`.gitattributes` and prints the missing lines, `--dry-run`, safe to run again, never deletes. Double-click it to be asked for the project folder. Tests in `tests/test_install_cmd.py`.
- README: Windows uses `install.cmd` first; what "running scripts is disabled" means; manual copy for Windows (File Explorer, PowerShell commands typed by hand).
- `.gitattributes`: `*.cmd` files use CRLF line endings.
- New `INSTALL_FOR_AI.md` (English, Vietnamese below): what an AI does when asked to install Lite. Default package folder `D:\ERA-Mini-Lite`, else `E:\ERA-Mini-Lite`, else `%USERPROFILE%\Downloads\ERA-Mini-Lite` (macOS, Linux: `~/ERA-Mini-Lite`); ask the user once before writing outside the project; dry run first; never switch a protection off. README Quick start points to it. The installers do not copy it.
- README and blueprint: new section "Where it installs": per project only, the package folder just keeps the package, fine with one or two of the three tools, how to remove it.

## 1.0.0 — 2026-12-25
- Installers `install.ps1` (Windows) and `install.sh` (macOS, Linux, Git Bash): copy the package into a project without overwriting anything, put `LICENSE` and `NOTICE.md` in `docs/era-mini-lite/`, and link `.claude/skills/` and `.agents/skills/` to the one real copy in `skills/`. Dry-run mode, safe to run again, never deletes. Tests in `tests/test_install.py`.
- `BLUEPRINT_TQ_ERAMini_Lite.md` (Vietnamese copy in `docs/vi/`): map of the package with the standard folder tree; `templates/BLUEPRINT_TQ.md` for your own project.
- `AGENTS.md`: `BLUEPRINT_TQ_*.md` allowed at the project root; closing a stage also updates the project blueprint, if you keep one.
- README: Install section uses the installers, manual copy kept as a fallback. `.gitignore` ignores the skill links.

## 0.1.0 — 2026-12-25
- First release of ERA Mini Lite: rules (`AGENTS.md`, Vietnamese copy in `docs/vi/`), `TASKS.md`, `IDEA_INBOX.md`, three templates, read-only `reviewer` agent with a Codex/Antigravity guide, skills `surgeon-editor` and `kiss-trimmer`, README in English and Vietnamese, MIT license and `NOTICE.md`.
- Deliverables for the owner go in `reports/`, so they never clash with `docs/` on Windows and macOS (folder names there ignore case).
