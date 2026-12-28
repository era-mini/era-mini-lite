#!/usr/bin/env bash
# Install ERA Mini Lite into a project folder (macOS, Linux; Git Bash on Windows also works).
# Run it from the unpacked package folder:   bash install.sh [--dry-run] [TARGET]
# Remove it again:                           bash install.sh --uninstall [--apply] TARGET
# TARGET is the project folder (default: the current folder).
# It copies the package files into TARGET without overwriting anything (an existing file is
# reported as "skipped"), puts LICENSE and NOTICE.md in docs/era-mini-lite/, then links
# .claude/skills/<skill> and .agents/skills/<skill> to the one real copy in skills/<skill>
# (relative symlinks; junctions on Windows). Each file it copies and each link it makes is
# written, with the file's SHA-256, to docs/era-mini-lite/installed.sha256. Installing never
# deletes anything, needs no network and changes no machine-wide settings. Running it again is
# safe. --dry-run only prints. --uninstall shows what that record lists; with --apply it deletes
# a file only while its SHA-256 is unchanged (a file you edited is kept and listed), a link only
# while it still points to skills/<skill> here, then the folders left empty. It never goes into
# a link.
set -eu

DRY=0
UNI=0
APPLY=0
TARGET=.
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    --uninstall) UNI=1 ;;
    --apply) APPLY=1 ;;
    -h|--help) sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "Unknown option: $arg" >&2; exit 2 ;;
    *) TARGET=$arg ;;
  esac
done

if [ "$APPLY$UNI" = 10 ]; then echo "--apply goes with --uninstall" >&2; exit 2; fi
SOURCE=$(cd "$(dirname "$0")" && pwd -P)
[ -d "$TARGET" ] || { echo "Target folder not found: $TARGET" >&2; exit 1; }
TARGET=$(cd "$TARGET" && pwd -P)   # pwd -P follows symlinks (and junctions in Git Bash)

inside_package() {  # inside_package <folder> <package folder>: true when the folder is below it
  base=${2%/}   # "" when the package is /, so "$base"/* still means "below it"
  case "$1" in "$base"/*) [ "$1" != "$2" ] ;; *) return 1 ;; esac
}

one_form() {  # one_form <real path>: Git Bash has two names for one folder (/tmp/x and /c/Users/.../Temp/x),
  # so where cygpath exists compare its C:/... form (long names, not 8.3 ones) in lower case (ASCII letters only);
  # elsewhere the pwd -P path as it is
  if ! command -v cygpath >/dev/null 2>&1; then printf '%s\n' "$1"; return; fi
  form=$(cygpath -aml "$1") && [ -n "$form" ] ||
    { echo "cygpath could not read the folder path $1; stopping without installing." >&2; return 1; }
  printf '%s\n' "$form" | tr 'A-Z' 'a-z'
}

TARGET_FORM=$(one_form "$TARGET") && SOURCE_FORM=$(one_form "$SOURCE") || exit 1
if [ "$TARGET_FORM" = "$SOURCE_FORM" ]; then TARGET=$SOURCE; fi   # the package itself, by its other name
if inside_package "$TARGET_FORM" "$SOURCE_FORM"; then
  echo "The target is inside the package folder; give your project folder instead." >&2; exit 1
fi
WARNINGS=0
FAILED=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WINDOWS=1 ;; *) WINDOWS=0 ;; esac

say() { printf '%-8s %s\n' "$1" "$2"; }
RECORD=docs/era-mini-lite/installed.sha256
PLAIN="AGENTS.md CLAUDE.md TASKS.md IDEA_INBOX.md .claude/agents/reviewer.md docs/CODEX_REVIEW.md docs/vi/AGENTS.vi.md _playground/.gitkeep _scratch/.gitkeep"   # files copied as they are
MOVED="docs/era-mini-lite/LICENSE docs/era-mini-lite/NOTICE.md"   # where package files go under another name

sha() {  # sha <file>: its SHA-256 in lower case
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1"; else shasum -a 256 "$1"; fi |
    cut -d' ' -f1 | tr -d '\\' | tr 'A-F' 'a-f'
}

record() {  # record <line>: add it to the install record (never kept inside the package itself)
  [ "$TARGET" = "$SOURCE" ] && return
  mkdir -p "$(dirname "$TARGET/$RECORD")"
  printf '%s\n' "$1" >> "$TARGET/$RECORD"
}

in_link() {  # in_link <project path>: true when it, or a folder on the way to it, is a link
  c=$TARGET; rest=$1
  while [ -n "$rest" ]; do
    part=${rest%%/*}
    if [ "$part" = "$rest" ]; then rest=; else rest=${rest#*/}; fi
    c="$c/$part"
    [ -L "$c" ] && return 0
    [ -e "$c" ] || return 1
  done
  return 1
}

copy_file() {  # copy_file <package path> <project path>
  if [ -e "$TARGET/$2" ] || [ -L "$TARGET/$2" ]; then say skipped "$2 (already exists)"; return; fi
  if in_link "$2"; then say warning "$2 is inside a link (junction or symlink); left as it is"; WARNINGS=$((WARNINGS + 1)); return; fi
  if [ "$DRY" = 1 ]; then say would "copy $2"; return; fi
  mkdir -p "$(dirname "$TARGET/$2")"
  cp -p "$SOURCE/$1" "$TARGET/$2"
  say copied "$2"
  record "$(sha "$TARGET/$2") $2"
}

merge_file() {  # keep the project's own file, print the lines it lacks
  if [ ! -e "$TARGET/$1" ]; then copy_file "$1" "$1"; return; fi
  missing=$(grep -v '^[[:space:]]*$' "$SOURCE/$1" | tr -d '\r' | while IFS= read -r line; do
    tr -d '\r' < "$TARGET/$1" | grep -qxF -- "$line" || printf '           %s\n' "$line"
  done)
  if [ -z "$missing" ]; then say ok "$1 (has every line it needs)"; return; fi
  say check "$1 already exists and was not changed; add these lines yourself:"
  printf '%s\n' "$missing"
}

same_place() {  # same_place <link> <real folder>
  if [ "$WINDOWS" = 1 ]; then
    a=$(cygpath -w "$(readlink -f "$1")" | tr 'A-Z' 'a-z'); b=$(cygpath -w "$2" | tr 'A-Z' 'a-z')
    [ "$a" = "$b" ]
  else
    [ "$(readlink "$1")" = "../../skills/$3" ]
  fi
}

link_skill() {  # link_skill <tool folder> <skill>
  rel="$1/skills/$2"; link="$TARGET/$rel"; real="$TARGET/skills/$2"
  if in_link "$1/skills"; then say warning "$1/skills is a link (junction or symlink); $rel left as it is"; WARNINGS=$((WARNINGS + 1)); return; fi
  if [ -L "$link" ]; then
    if same_place "$link" "$real" "$2"; then say ok "$rel (already linked)"; return; fi
    say warning "$rel is a link to $(readlink "$link"); left as it is"; WARNINGS=$((WARNINGS + 1)); return
  fi
  if [ -e "$link" ]; then
    say warning "$rel is a real folder or file; left as it is (delete it yourself, then run again, to use one copy)"
    WARNINGS=$((WARNINGS + 1)); return
  fi
  if [ "$DRY" = 1 ]; then say would "link $rel -> skills/$2"; return; fi
  mkdir -p "$TARGET/$1/skills"
  if [ "$WINDOWS" = 1 ]; then
    MSYS2_ARG_CONV_EXCL='*' cmd /c mklink /J "$(cygpath -w "$link")" "$(cygpath -w "$real")" >/dev/null || {
      say error "$rel could not be linked (run install.cmd instead)"; FAILED=$((FAILED + 1)); return; }
  else
    ln -s "../../skills/$2" "$link" || { say error "$rel could not be linked"; FAILED=$((FAILED + 1)); return; }
  fi
  say linked "$rel -> skills/$2"
  record "link $rel"
}

prune() {  # prune <project path>: remove the folders above it that are empty now (never a link)
  d=$1
  while case "$d" in */*) true ;; *) false ;; esac; do
    d=${d%/*}
    in_link "$d" && return 0
    [ -d "$TARGET/$d" ] || continue
    rmdir "${TARGET:?}/$d" 2>/dev/null || return 0
    say deleted "$d/ (empty folder)"
  done
}

kept() { say kept "$1"; KEPT=$((KEPT + 1)); }

unlink_skill() {  # unlink_skill <tool>/skills/<skill>
  rel=$1; link="${TARGET:?}/$1"; name=${rel##*/}
  case "$rel" in */skills/*/*) kept "$rel (not a skill link)"; return ;; .claude/skills/?*|.agents/skills/?*) ;;
    *) kept "$rel (not a skill link)"; return ;; esac
  if in_link "${rel%/*}"; then kept "$rel (inside a link: not followed)"; return; fi
  if [ ! -L "$link" ]; then
    if [ -e "$link" ]; then kept "$rel (a real folder or file now)"; fi; return
  fi
  if ! same_place "$link" "$TARGET/skills/$name" "$name"; then kept "$rel (a link to somewhere else now)"; return; fi
  if [ "$APPLY" = 0 ]; then say would "unlink $rel"; return; fi
  if [ "$WINDOWS" = 1 ]; then MSYS2_ARG_CONV_EXCL='*' cmd /c rmdir "$(cygpath -w "$link")" >/dev/null 2>&1 || true
  else rm -- "$link" || true; fi
  if [ -L "$link" ] || [ -e "$link" ]; then say error "$rel could not be unlinked"; FAILED=$((FAILED + 1)); return; fi
  say unlinked "$rel"
}

unfile() {  # unfile <sha256> <project path>: delete the file while it is the one the installer copied
  rel=$2; f="${TARGET:?}/$2"
  if in_link "$rel"; then kept "$rel (a link, or inside a link: not followed)"; return; fi
  [ -e "$f" ] || return 0
  if [ ! -f "$f" ]; then kept "$rel (a folder now)"; return; fi
  if [ "$(sha "$f")" != "$(printf '%s' "$1" | tr 'A-F' 'a-f')" ]; then kept "$rel (changed since the install)"; return; fi
  if [ "$APPLY" = 0 ]; then say would "delete $rel"; return; fi
  rm -f -- "$f" || true
  if [ -e "$f" ]; then say error "$rel could not be deleted"; FAILED=$((FAILED + 1)); return; fi
  say deleted "$rel"
}

ours() {  # ours <key> <path>: true when this installer puts that file, or that skill link, there
  case "$2" in ""|*" "*|*..*|/*) return 1 ;; esac
  if [ "$1" = link ]; then
    case "$2" in */skills/*/*) return 1 ;; .claude/skills/?*|.agents/skills/?*) [ -f "$SOURCE/skills/${2##*/}/SKILL.md" ]; return ;; esac
    return 1
  fi
  case " $PLAIN $MOVED .gitignore .gitattributes " in *" $2 "*) return 0 ;; esac
  case "$2" in templates/*|skills/*) [ -f "$SOURCE/$2" ] ;; *) return 1 ;; esac
}

uninstall() {  # the other half of the install: only what the record lists, only while it is ours
  echo "ERA Mini Lite: remove from $TARGET"
  [ "$APPLY" = 1 ] || echo "Plan only: nothing will be deleted."
  if in_link "$RECORD"; then say stop "${RECORD%/*} is a link, or inside one: not followed, nothing was deleted"; exit 1; fi
  if [ ! -f "$TARGET/$RECORD" ]; then
    say note "no install record $RECORD here, so nothing was deleted. Installs older than this installer have none: see README, To remove it."; exit 0
  fi
  # only the characters this installer writes: a quote, a wildcard or any other sign stops it
  # grep: 1 = no such line; 0 = found, 2 = could not check: both stop (closed on error)
  rc=0
  tr -d '\r' < "$TARGET/$RECORD" | LC_ALL=C grep -q '[^A-Za-z0-9._/ -]' || rc=$?
  if [ "$rc" -eq 0 ]; then
    say stop "$RECORD has a line this installer never writes (edited, or from someone else): nothing was deleted"; exit 1
  elif [ "$rc" -ne 1 ]; then
    say stop "$RECORD could not be checked: nothing was deleted"; exit 1
  fi
  KEPT=0
  rows=$(tr -d '\r' < "$TARGET/$RECORD")
  for pass in link file; do
    while IFS=' ' read -r key rel; do
      [ -n "$rel" ] || continue
      if ! ours "$key" "$rel"; then
        if [ "$key" = link ]; then [ "$pass" = link ] && kept "$rel (not a skill link)"
        else [ "$pass" = file ] && kept "$rel (not a file this installer puts there)"; fi
        continue
      fi
      if [ "$key" = link ]; then [ "$pass" = link ] && unlink_skill "$rel"; else [ "$pass" = file ] && unfile "$key" "$rel"; fi
    done <<EOF
$rows
EOF
  done
  echo
  if [ "$FAILED" -gt 0 ]; then echo "$FAILED item(s) failed, see the errors above."; exit 1; fi
  if [ "$APPLY" = 0 ]; then echo "Plan only: nothing was deleted. Run the same command with --apply to delete."; exit 0; fi
  while IFS=' ' read -r key rel; do
    if ours "$key" "$rel"; then prune "$rel"; fi
  done <<EOF
$rows
EOF
  if [ "$KEPT" -gt 0 ]; then
    echo "$KEPT item(s) kept, listed above: they are yours to keep or delete. The install record stays, so running this again is safe."; exit 0
  fi
  rm -f -- "${TARGET:?}/${RECORD:?}"
  say deleted "$RECORD"
  prune "$RECORD"
  echo "Done. ERA Mini Lite is removed from this project."
  exit 0
}

if [ "$UNI" = 1 ]; then
  if [ "$TARGET" = "$SOURCE" ]; then echo "The target is the package folder itself; give your project folder instead." >&2; exit 1; fi
  uninstall
fi
[ "$DRY" = 1 ] && echo "Dry run: nothing will be written."
echo "ERA Mini Lite -> $TARGET"

if [ "$TARGET" = "$SOURCE" ]; then
  say note "target is the package folder itself: no files copied, only links made"
else
  for rel in $PLAIN; do copy_file "$rel" "$rel"; done
  for f in "$SOURCE"/templates/*.md; do copy_file "templates/${f##*/}" "templates/${f##*/}"; done
  (cd "$SOURCE" && find skills -type f ! -path '*/__pycache__/*' ! -path '*/.pytest_cache/*' | sort) |
    while IFS= read -r rel; do copy_file "$rel" "$rel"; done
  copy_file LICENSE docs/era-mini-lite/LICENSE
  copy_file NOTICE.md docs/era-mini-lite/NOTICE.md
  merge_file .gitignore
  merge_file .gitattributes
fi

for dir in "$SOURCE"/skills/*/; do
  name=$(basename "$dir")
  link_skill .claude "$name"
  link_skill .agents "$name"
done

echo
[ "$DRY" = 1 ] && echo "Dry run finished: nothing was written."
[ "$WARNINGS" -gt 0 ] && echo "$WARNINGS warning(s) above: those paths were left untouched."
if [ "$FAILED" -gt 0 ]; then echo "$FAILED link(s) failed, see the errors above."; exit 1; fi
if [ "$TARGET" = "$SOURCE" ]; then
  echo "Links were made inside the package only. To install into a project, run again with: bash install.sh <project folder>"; exit 0
fi
echo 'Done. Restart your AI tool so it sees the skills, then ask it:'
echo '  "Where do markdown drafts go in this project?"'
echo 'The answer should be _scratch/ (AGENTS.md section 5, Rule 2).'
