#!/usr/bin/env bash
# Install ERA Mini Lite into a project folder (macOS, Linux; Git Bash on Windows also works).
# Run it from the unpacked package folder:   bash install.sh [--dry-run] [TARGET]
# TARGET is the project folder (default: the current folder).
# It copies the package files into TARGET without overwriting anything (an existing file is
# reported as "skipped"), puts LICENSE and NOTICE.md in docs/era-mini-lite/, then links
# .claude/skills/<skill> and .agents/skills/<skill> to the one real copy in skills/<skill>
# (relative symlinks; junctions on Windows). It never deletes anything, needs no network and
# changes no machine-wide settings. Running it again is safe. --dry-run only prints.
set -eu

DRY=0
TARGET=.
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    -h|--help) sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "Unknown option: $arg" >&2; exit 2 ;;
    *) TARGET=$arg ;;
  esac
done

SOURCE=$(cd "$(dirname "$0")" && pwd -P)
[ -d "$TARGET" ] || { echo "Target folder not found: $TARGET" >&2; exit 1; }
TARGET=$(cd "$TARGET" && pwd -P)   # pwd -P follows symlinks (and junctions in Git Bash)

inside_package() {  # inside_package <folder> <package folder>: true when the folder is below it
  base=${2%/}   # "" when the package is /, so "$base"/* still means "below it"
  case "$1" in "$base"/*) [ "$1" != "$2" ] ;; *) return 1 ;; esac
}

if inside_package "$TARGET" "$SOURCE"; then
  echo "The target is inside the package folder; give your project folder instead." >&2; exit 1
fi
WARNINGS=0
FAILED=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WINDOWS=1 ;; *) WINDOWS=0 ;; esac

say() { printf '%-8s %s\n' "$1" "$2"; }

copy_file() {  # copy_file <package path> <project path>
  if [ -e "$TARGET/$2" ] || [ -L "$TARGET/$2" ]; then say skipped "$2 (already exists)"; return; fi
  if [ "$DRY" = 1 ]; then say would "copy $2"; return; fi
  mkdir -p "$(dirname "$TARGET/$2")"
  cp -p "$SOURCE/$1" "$TARGET/$2"
  say copied "$2"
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
}

[ "$DRY" = 1 ] && echo "Dry run: nothing will be written."
echo "ERA Mini Lite -> $TARGET"

if [ "$TARGET" = "$SOURCE" ]; then
  say note "target is the package folder itself: no files copied, only links made"
else
  for rel in AGENTS.md CLAUDE.md TASKS.md IDEA_INBOX.md .claude/agents/reviewer.md \
             docs/CODEX_REVIEW.md docs/vi/AGENTS.vi.md _playground/.gitkeep _scratch/.gitkeep; do
    copy_file "$rel" "$rel"
  done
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
