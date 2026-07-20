#!/bin/sh
set -eu

project_dir=${1-}
theme_slug=${2-}
mode=${3-}
skills_dir=${CODEX_SKILLS_DIR-}
test -n "$skills_dir" || skills_dir="$HOME/.codex/skills"
theme_skill="$skills_dir/codedrobe-theme"
script_dir=$(CDPATH= cd -- "$(dirname "$0")" && pwd)

case "$project_dir" in
  /*) ;;
  *) printf '%s\n' 'project directory must be absolute' >&2; exit 64 ;;
esac

case "$theme_slug" in
  ''|*[!a-z0-9-]*) printf '%s\n' 'invalid theme slug' >&2; exit 64 ;;
esac

for command_name in git node npx; do
  command -v "$command_name" >/dev/null 2>&1 || {
    printf 'missing command: %s\n' "$command_name" >&2
    exit 69
  }
done

if [ ! -f "$theme_skill/SKILL.md" ]; then
  if [ "$mode" = '--offline' ]; then
    printf '%s\n' 'codedrobe-theme unavailable offline' >&2
    exit 69
  fi
  npx --yes skills add CodeDrobe/skills --skill codedrobe-theme --global --agent codex --yes
fi

starter="$theme_skill/assets/theme-starter"
test -f "$starter/theme.json"
test -f "$starter/codex.css"

if [ -e "$project_dir/theme.json" ] || [ -e "$project_dir/codex.css" ]; then
  printf '%s\n' 'theme project already contains starter files' >&2
  exit 73
fi

mkdir -p "$project_dir/assets" "$project_dir/dist" "$project_dir/snapshots"
mkdir -p "$project_dir/tests" "$project_dir/verification" "$project_dir/references"
cp "$starter/theme.json" "$project_dir/theme.json"
cp "$starter/codex.css" "$project_dir/codex.css"

node "$script_dir/rewrite-manifest.mjs" "$project_dir/theme.json" "$theme_slug"

test -d "$project_dir/.git" || git -C "$project_dir" init -b main >/dev/null

CODEDROBE_SKILLS_REPO_URL=${CODEDROBE_SKILLS_REPO_URL-}
QQ2007_REPO_URL=${QQ2007_REPO_URL-}
test -n "$CODEDROBE_SKILLS_REPO_URL" || CODEDROBE_SKILLS_REPO_URL=https://github.com/CodeDrobe/skills.git
test -n "$QQ2007_REPO_URL" || QQ2007_REPO_URL=https://github.com/Backtthefuture/qq2007theme.git

sync_reference() {
  destination=$1
  url=$2
  if [ -d "$destination/.git" ]; then
    git -C "$destination" diff --quiet || {
      printf 'reference dirty; not updating: %s\n' "$destination" >&2
      return
    }
    test "$mode" = '--offline' || git -C "$destination" pull --ff-only
  elif [ "$mode" = '--offline' ]; then
    printf 'reference unavailable offline: %s\n' "$destination" >&2
  else
    git clone --depth 1 "$url" "$destination"
  fi
}

sync_reference "$project_dir/references/codedrobe-skills" \
  "$CODEDROBE_SKILLS_REPO_URL"
sync_reference "$project_dir/references/qq2007theme" \
  "$QQ2007_REPO_URL"

printf 'theme workspace initialized: %s\n' "$project_dir"
