#!/usr/bin/env bash
# 스킬 폴더를 claude.ai에 올릴 .skill 파일로 묶는다.
# 사용: bash scripts/build_skill.sh  → dist/diplomat-essay-coach.skill
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/diplomat-essay-coach.skill
( cd .claude/skills && zip -qr ../../dist/diplomat-essay-coach.skill diplomat-essay-coach -x '*.DS_Store' )
echo "만듦: dist/diplomat-essay-coach.skill"
