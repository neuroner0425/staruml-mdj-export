#!/usr/bin/env bash
# Pull latest changes (when inside a git clone) and verify installed skill links.
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")" && pwd -P)"
cd "$repo_dir"

if [ -d "$repo_dir/.git" ]; then
  git pull --ff-only
else
  echo "Notice: not a git repository; skipping git pull."
fi

targets=("$@")
if [ "${#targets[@]}" -eq 0 ]; then
  bash "$repo_dir/install.sh" --check all || {
    echo "One or more links are missing or outdated. Run: bash install.sh all"
    exit 1
  }
else
  bash "$repo_dir/install.sh" "${targets[@]}"
fi
