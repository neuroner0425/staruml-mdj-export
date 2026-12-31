#!/usr/bin/env bash
# Link skills/staruml-mdj-export into the selected agent's skill directory.
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")" && pwd -P)"
skill_name='staruml-mdj-export'
skill_dir="$repo_dir/skills/$skill_name"
legacy_skill_name='mdj-to-markdown'
uninstall=0
check_only=0
selected=()
usage() {
  cat <<'EOF'
Usage: ./install.sh [--uninstall | --check] <target>...
Targets: codex (~/.agents/skills), claude (~/.claude/skills),
         antigravity (~/.gemini/config/skills), all
Options:
  --check      Verify symlink status and legacy links without making changes
  --uninstall  Remove skill symlinks pointing to this repository
EOF
}
for arg in "$@"; do
  case "$arg" in
    --uninstall) uninstall=1 ;;
    --check) check_only=1 ;;
    codex|claude|antigravity) selected+=("$arg") ;;
    all) selected+=(codex claude antigravity) ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $arg" >&2; usage >&2; exit 1 ;;
  esac
done
if [ "$uninstall" -eq 1 ] && [ "$check_only" -eq 1 ]; then
  echo "Error: --uninstall and --check cannot be used together." >&2
  exit 1
fi
if [ "${#selected[@]}" -eq 0 ]; then usage >&2; exit 1; fi
if [ ! -f "$skill_dir/SKILL.md" ]; then
  echo "Error: Skill directory not found: $skill_dir" >&2
  exit 1
fi
failed=0
for agent in "${selected[@]}"; do
  case "$agent" in
    codex) dir="$HOME/.agents/skills" ;;
    claude) dir="$HOME/.claude/skills" ;;
    antigravity) dir="$HOME/.gemini/config/skills" ;;
  esac
  link="$dir/$skill_name"
  legacy_link="$dir/$legacy_skill_name"
  if [ "$check_only" -eq 1 ]; then
    if [ -L "$link" ] && [ "$link" -ef "$skill_dir" ]; then
      echo "[$agent] OK: $link -> $skill_dir"
    elif [ -L "$link" ] && [ "$link" -ef "$repo_dir" ]; then
      echo "[$agent] Legacy root symlink detected: $link — run: bash install.sh $agent"
      failed=1
    elif [ -e "$link" ] || [ -L "$link" ]; then
      echo "[$agent] Conflict: another file or link exists at $link" >&2
      failed=1
    else
      echo "[$agent] Not installed: $link"
      failed=1
    fi
    if [ -L "$legacy_link" ] && { [ "$legacy_link" -ef "$skill_dir" ] || [ "$legacy_link" -ef "$repo_dir" ]; }; then
      echo "[$agent] Warning: legacy symlink still present: $legacy_link"
    fi
    continue
  fi
  if [ "$uninstall" -eq 1 ]; then
    if [ -L "$link" ] && { [ "$link" -ef "$skill_dir" ] || [ "$link" -ef "$repo_dir" ]; }; then
      rm "$link"
      echo "[$agent] Removed: $link"
    else
      echo "[$agent] Skipped: no symlink pointing to this skill"
    fi
  elif [ -L "$link" ] && [ "$link" -ef "$skill_dir" ]; then
    echo "[$agent] Already installed: $link"
  elif [ -L "$link" ] && [ "$link" -ef "$repo_dir" ]; then
    ln -sfn "$skill_dir" "$link"
    echo "[$agent] Updated symlink to skills/ layout: $link -> $skill_dir"
  elif [ -e "$link" ] || [ -L "$link" ]; then
    echo "[$agent] Install failed: another file or link exists at $link" >&2
    failed=1
  else
    mkdir -p "$dir"
    ln -s "$skill_dir" "$link"
    echo "[$agent] Installed: $link -> $skill_dir"
  fi
  if [ "$uninstall" -eq 0 ] && [ -L "$link" ] && [ "$link" -ef "$skill_dir" ] &&
     [ -L "$legacy_link" ] && { [ "$legacy_link" -ef "$skill_dir" ] || [ "$legacy_link" -ef "$repo_dir" ]; }; then
    rm "$legacy_link"
    echo "[$agent] Removed legacy symlink: $legacy_link"
  fi
done
exit "$failed"
