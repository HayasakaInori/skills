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

CODEDROBE_CORE_VERSION=${CODEDROBE_CORE_VERSION-0.6.1}
CODEDROBE_SKILLS_REPO_URL=${CODEDROBE_SKILLS_REPO_URL-https://github.com/CodeDrobe/skills.git}
CODEDROBE_SKILLS_REF=${CODEDROBE_SKILLS_REF-b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4}
QQ2007_REPO_URL=${QQ2007_REPO_URL-https://github.com/Backtthefuture/qq2007theme.git}
QQ2007_REF=${QQ2007_REF-bda2ce35528bbad428ac2c660d85c7beabf41c00}

validate_commit_ref() {
  commit_label=$1
  commit_ref=$2
  printf '%s\n' "$commit_ref" | grep -Eq '^[0-9a-f]{40}$' || {
    printf 'invalid pinned commit for %s: %s\n' "$commit_label" "$commit_ref" >&2
    exit 64
  }
}

validate_commit_ref CodeDrobe/skills "$CODEDROBE_SKILLS_REF"
validate_commit_ref Backtthefuture/qq2007theme "$QQ2007_REF"

checkout_reference() {
  checkout_destination=$1
  checkout_url=$2
  checkout_ref=$3
  git init -q "$checkout_destination" || return 74
  git -C "$checkout_destination" remote add origin "$checkout_url" || return 74
  git -C "$checkout_destination" fetch --quiet --depth 1 origin "$checkout_ref" || return 74
  git -C "$checkout_destination" checkout --quiet --detach FETCH_HEAD || return 74
  checkout_actual_ref=$(git -C "$checkout_destination" rev-parse HEAD)
  if [ "$checkout_actual_ref" != "$checkout_ref" ]; then
    printf 'reference commit mismatch: %s\nexpected: %s\nactual: %s\n' \
      "$checkout_destination" "$checkout_ref" "$checkout_actual_ref" >&2
    return 74
  fi
}

if [ ! -f "$theme_skill/SKILL.md" ]; then
  if [ "$mode" = '--offline' ]; then
    printf '%s\n' 'codedrobe-theme unavailable offline' >&2
    exit 69
  fi
  command -v npx >/dev/null 2>&1 || {
    printf '%s\n' 'missing command: npx' >&2
    exit 69
  }
  install_root=$(mktemp -d "${TMPDIR:-/tmp}/codedrobe-skills.XXXXXX")
  install_checkout="$install_root/repository"
  if checkout_reference "$install_checkout" "$CODEDROBE_SKILLS_REPO_URL" \
      "$CODEDROBE_SKILLS_REF" && \
    npx --yes skills add "$install_checkout" --skill codedrobe-theme \
      --global --agent codex --yes
  then
    rm -rf "$install_root"
  else
    install_status=$?
    rm -rf "$install_root"
    exit "$install_status"
  fi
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
  core_runner="npx --yes @codedrobe/core@$CODEDROBE_CORE_VERSION"
  core_version=$(npx --yes "@codedrobe/core@$CODEDROBE_CORE_VERSION" --version)
fi

starter="$theme_skill/assets/theme-starter"
test -f "$starter/theme.json"
test -f "$starter/codex.css"

if [ -e "$project_dir/theme.json" ] || [ -e "$project_dir/codex.css" ]; then
  printf '%s\n' 'theme project already contains starter files' >&2
  exit 73
fi

mkdir -p "$project_dir/references"

sync_reference() {
  reference_destination=$1
  reference_url=$2
  reference_ref=$3
  if [ -d "$reference_destination/.git" ]; then
    if [ -n "$(git -C "$reference_destination" status --porcelain)" ]; then
      printf 'reference dirty; not updating: %s\n' "$reference_destination" >&2
      return 73
    fi
    reference_origin_url=$(git -C "$reference_destination" remote get-url origin 2>/dev/null || true)
    if [ "$reference_origin_url" != "$reference_url" ]; then
      printf 'reference remote mismatch: %s\n' "$reference_destination" >&2
      printf 'expected: %s\nactual: %s\n' "$reference_url" "$reference_origin_url" >&2
      return 73
    fi
    if [ "$mode" != '--offline' ]; then
      git -C "$reference_destination" fetch --quiet --depth 1 origin "$reference_ref"
      git -C "$reference_destination" checkout --quiet --detach FETCH_HEAD
    fi
    reference_actual_ref=$(git -C "$reference_destination" rev-parse HEAD)
    if [ "$reference_actual_ref" != "$reference_ref" ]; then
      printf 'reference commit mismatch: %s\nexpected: %s\nactual: %s\n' \
        "$reference_destination" "$reference_ref" "$reference_actual_ref" >&2
      return 73
    fi
  elif [ -e "$reference_destination" ]; then
    printf 'reference path exists but is not a Git repository: %s\n' "$reference_destination" >&2
    return 73
  elif [ "$mode" = '--offline' ]; then
    printf 'reference unavailable offline: %s\n' "$reference_destination" >&2
  else
    clone_root=$(mktemp -d "$project_dir/references/.clone.XXXXXX")
    clone_checkout="$clone_root/repository"
    if checkout_reference "$clone_checkout" "$reference_url" "$reference_ref"; then
      mv "$clone_checkout" "$reference_destination"
      rmdir "$clone_root"
    else
      rm -rf "$clone_root"
      return 74
    fi
  fi
}

sync_reference "$project_dir/references/codedrobe-skills" \
  "$CODEDROBE_SKILLS_REPO_URL" "$CODEDROBE_SKILLS_REF"
sync_reference "$project_dir/references/qq2007theme" \
  "$QQ2007_REPO_URL" "$QQ2007_REF"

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

printf 'runner: %s\nversion: %s\ncodedrobe_skills_ref: %s\nqq2007_ref: %s\n' \
  "$core_runner" "$core_version" "$CODEDROBE_SKILLS_REF" "$QQ2007_REF" \
  > "$project_dir/verification/environment.md"

printf 'theme workspace initialized: %s\n' "$project_dir"
