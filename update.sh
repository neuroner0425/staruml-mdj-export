#!/usr/bin/env bash
# Pull latest changes (when inside a git clone) and verify installed skill links.
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")" && pwd -P)"
cd "$repo_dir"

if [ -d "$repo_dir/.git" ]; then
  git pull --ff-only
else
  echo "알림: git 저장소가 아니므로 pull을 건너뜁니다."
fi

targets=("$@")
if [ "${#targets[@]}" -eq 0 ]; then
  bash "$repo_dir/install.sh" --check all || {
    echo "설치되지 않았거나 갱신이 필요한 링크가 있습니다. 예: bash install.sh all"
    exit 1
  }
else
  bash "$repo_dir/install.sh" "${targets[@]}"
fi
