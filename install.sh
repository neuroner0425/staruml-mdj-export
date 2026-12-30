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
사용법: ./install.sh [--uninstall | --check] <대상>...
대상: codex (~/.agents/skills), claude (~/.claude/skills),
      antigravity (~/.gemini/config/skills), all
옵션:
  --check      설치 상태와 레거시 링크 존재 여부만 확인 (변경 없음)
  --uninstall  이 저장소의 스킬을 가리키는 링크 제거
EOF
}
for arg in "$@"; do
  case "$arg" in
    --uninstall) uninstall=1 ;;
    --check) check_only=1 ;;
    codex|claude|antigravity) selected+=("$arg") ;;
    all) selected+=(codex claude antigravity) ;;
    -h|--help) usage; exit 0 ;;
    *) echo "알 수 없는 인자: $arg" >&2; usage >&2; exit 1 ;;
  esac
done
if [ "$uninstall" -eq 1 ] && [ "$check_only" -eq 1 ]; then
  echo "오류: --uninstall 과 --check 는 함께 사용할 수 없습니다." >&2
  exit 1
fi
if [ "${#selected[@]}" -eq 0 ]; then usage >&2; exit 1; fi
if [ ! -f "$skill_dir/SKILL.md" ]; then
  echo "오류: 스킬 디렉터리를 찾을 수 없음: $skill_dir" >&2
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
      echo "[$agent] 구버전 링크 감지(루트 경로): $link — bash install.sh $agent 실행 권장"
      failed=1
    elif [ -e "$link" ] || [ -L "$link" ]; then
      echo "[$agent] 충돌: 다른 파일 또는 링크가 존재함: $link" >&2
      failed=1
    else
      echo "[$agent] 미설치: $link"
      failed=1
    fi
    if [ -L "$legacy_link" ] && { [ "$legacy_link" -ef "$skill_dir" ] || [ "$legacy_link" -ef "$repo_dir" ]; }; then
      echo "[$agent] 경고: 이전 이름의 링크가 남아 있음: $legacy_link"
    fi
    continue
  fi
  if [ "$uninstall" -eq 1 ]; then
    if [ -L "$link" ] && { [ "$link" -ef "$skill_dir" ] || [ "$link" -ef "$repo_dir" ]; }; then
      rm "$link"
      echo "[$agent] 제거: $link"
    else
      echo "[$agent] 건너뜀: 이 스킬을 가리키는 링크가 없음"
    fi
  elif [ -L "$link" ] && [ "$link" -ef "$skill_dir" ]; then
    echo "[$agent] 이미 설치됨: $link"
  elif [ -L "$link" ] && [ "$link" -ef "$repo_dir" ]; then
    ln -sfn "$skill_dir" "$link"
    echo "[$agent] 링크 갱신(skills/ 구조): $link -> $skill_dir"
  elif [ -e "$link" ] || [ -L "$link" ]; then
    echo "[$agent] 설치 실패: 다른 파일 또는 링크가 존재함: $link" >&2
    failed=1
  else
    mkdir -p "$dir"
    ln -s "$skill_dir" "$link"
    echo "[$agent] 설치: $link -> $skill_dir"
  fi
  if [ "$uninstall" -eq 0 ] && [ -L "$link" ] && [ "$link" -ef "$skill_dir" ] &&
     [ -L "$legacy_link" ] && { [ "$legacy_link" -ef "$skill_dir" ] || [ "$legacy_link" -ef "$repo_dir" ]; }; then
    rm "$legacy_link"
    echo "[$agent] 이전 이름의 링크 제거: $legacy_link"
  fi
done
exit "$failed"
