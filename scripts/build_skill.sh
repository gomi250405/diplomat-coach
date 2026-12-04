#!/usr/bin/env bash
# 스킬 폴더를 claude.ai 수동 업로드용 .skill 파일로 묶는다 (플러그인 경로를 못 쓸 때의 예비 수단).
# 사용: bash scripts/build_skill.sh  → dist/diplomat-essay-coach.skill
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/sync_references.sh --check
mkdir -p dist
rm -f dist/diplomat-essay-coach.skill
( cd plugins/diplomat-coach/skills && zip -qr ../../../dist/diplomat-essay-coach.skill diplomat-essay-coach -x '*.DS_Store' )
echo "만듦: dist/diplomat-essay-coach.skill"
