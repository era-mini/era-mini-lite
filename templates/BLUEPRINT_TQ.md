# BLUEPRINT_TQ — <Project>

> Template. Copy it to the project root as `BLUEPRINT_TQ_<Project>.md` (`<Project>` in one word, e.g. `ShopApi`),
> then fill it in. One file per project, edited in place; old versions live in git. No version or date in the file name.
> The blueprint is a map: it grants no rights. If a source file disagrees with it, the source is right; note the gap in section 6.

| Item | Value |
|---|---|
| Project | <name> — <one line: what it does> |
| Type | code / skill / content |
| Status | IN DEVELOPMENT / RELEASED / FROZEN |
| Blueprint version | 0.1.0 (MAJOR: new layout · MINOR: folder, rule or gap added/removed · PATCH: wording, numbers) |
| Measured at commit | <hash> |

## 0. How to read this
3–5 lines: what each section answers.

## 1. Overview
Goal · for whom · scope · what it does not do.

## 2. Folders and inputs
Level 1–2 folder tree: meaning of each folder, kind of files, how many files.
Names of environment variables it needs (never their values).

## 3. Touch points
Who or what uses the project and where: commands, entry points, screens.

## 4. Main flow
One line per step, each with `File:Line`.

## 5. Rules and safeguards
| Id | Rule (one line) | Source `File:Line` | Status (active / duplicate / conflict / unclear / outdated) |
|---|---|---|---|

## 6. Gaps
| # | What disagrees | Evidence | Fix |
|---|---|---|---|
Empty is good. Delete a line once it is fixed; the history is in `git log`.

Do not write here: progress (`TASKS.md`), version history (`CHANGELOG.md`, `git log`), secret values, function-level detail.

## When to update
- Closing a stage: every section that changed; measure section 2 again at the closing commit.
- Adding, renaming or removing a level 1–2 folder: section 2, in the same commit.
- Adding, changing or removing a rule: section 5, in the same commit as the rule file.
