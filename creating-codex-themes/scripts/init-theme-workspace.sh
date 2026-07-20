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

case "$mode" in
  ''|--offline) ;;
  *) printf 'invalid mode: %s\n' "$mode" >&2; exit 64 ;;
esac

for command_name in git node; do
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
  command -v npx >/dev/null 2>&1 || {
    printf '%s\n' 'missing command: npx' >&2
    exit 69
  }
  npx --yes skills add CodeDrobe/skills --skill codedrobe-theme --global --agent codex --yes
fi

if command -v codedrobe >/dev/null 2>&1; then
  core_runner=codedrobe
  core_version=$(codedrobe --version)
elif [ "$mode" = '--offline' ]; then
  printf '%s\n' 'CodeDrobe Core runner unavailable offline' >&2
  exit 69
else
  command -v npx >/dev/null 2>&1 || {
    printf '%s\n' 'missing CodeDrobe Core runner and npx fallback' >&2
    exit 69
  }
  core_runner='npx --yes @codedrobe/core@latest'
  core_version=$(npx --yes @codedrobe/core@latest --version)
fi

starter="$theme_skill/assets/theme-starter"
test -f "$starter/theme.json"
test -f "$starter/codex.css"

if [ -e "$project_dir/theme.json" ] || [ -e "$project_dir/codex.css" ]; then
  printf '%s\n' 'theme project already contains starter files' >&2
  exit 73
fi

CODEDROBE_SKILLS_REPO_URL=${CODEDROBE_SKILLS_REPO_URL-}
QQ2007_REPO_URL=${QQ2007_REPO_URL-}
test -n "$CODEDROBE_SKILLS_REPO_URL" || CODEDROBE_SKILLS_REPO_URL=https://github.com/CodeDrobe/skills.git
test -n "$QQ2007_REPO_URL" || QQ2007_REPO_URL=https://github.com/Backtthefuture/qq2007theme.git

mkdir -p "$project_dir/references"

sync_reference() {
  destination=$1
  url=$2
  if [ -d "$destination/.git" ]; then
    if [ -n "$(git -C "$destination" status --porcelain)" ]; then
      printf 'reference dirty; not updating: %s\n' "$destination" >&2
      return 73
    fi
    origin_url=$(git -C "$destination" remote get-url origin 2>/dev/null || true)
    if [ "$origin_url" != "$url" ]; then
      printf 'reference remote mismatch: %s\n' "$destination" >&2
      printf 'expected: %s\nactual: %s\n' "$url" "$origin_url" >&2
      return 73
    fi
    test "$mode" = '--offline' || git -C "$destination" pull --ff-only
  elif [ -e "$destination" ]; then
    printf 'reference path exists but is not a Git repository: %s\n' "$destination" >&2
    return 73
  elif [ "$mode" = '--offline' ]; then
    printf 'reference unavailable offline: %s\n' "$destination" >&2
  else
    clone_root=$(mktemp -d "$project_dir/references/.clone.XXXXXX")
    clone_checkout="$clone_root/repository"
    if git clone --depth 1 "$url" "$clone_checkout"; then
      mv "$clone_checkout" "$destination"
      rmdir "$clone_root"
    else
      rm -rf "$clone_root"
      return 74
    fi
  fi
}

sync_reference "$project_dir/references/codedrobe-skills" \
  "$CODEDROBE_SKILLS_REPO_URL"
sync_reference "$project_dir/references/qq2007theme" \
  "$QQ2007_REPO_URL"

mkdir -p "$project_dir/assets" "$project_dir/dist" "$project_dir/snapshots"
mkdir -p "$project_dir/tests" "$project_dir/verification"

temp_manifest="$project_dir/.theme.json.init.$$"
temp_css="$project_dir/.codex.css.init.$$"
cleanup_starter() {
  test ! -e "$temp_manifest" || rm -f "$temp_manifest"
  test ! -e "$temp_css" || rm -f "$temp_css"
}
trap cleanup_starter 0

cp "$starter/theme.json" "$temp_manifest"
cp "$starter/codex.css" "$temp_css"
node "$script_dir/rewrite-manifest.mjs" "$temp_manifest" "$theme_slug"

test -d "$project_dir/.git" || git -C "$project_dir" init -b main >/dev/null
mv "$temp_manifest" "$project_dir/theme.json"
mv "$temp_css" "$project_dir/codex.css"

printf 'runner: %s\nversion: %s\n' "$core_runner" "$core_version" \
  > "$project_dir/verification/environment.md"

printf 'theme workspace initialized: %s\n' "$project_dir"
