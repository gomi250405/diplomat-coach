#!/usr/bin/env bash
# docs/ 와 코치 지침을 스킬 references/ 로 복사한다 (references는 docs의 사본).
# 사용: bash scripts/sync_references.sh          → 복사
#       bash scripts/sync_references.sh --check  → 어긋나면 실패 (CI용)
set -euo pipefail
cd "$(dirname "$0")/.."
SKILL=plugins/diplomat-coach/skills/diplomat-essay-coach
REF="$SKILL/references"
CHECK=0; [[ "${1:-}" == "--check" ]] && CHECK=1

# 원본(저장소 경로) → 사본(references 안 파일 이름)
MAP=(
  "docs/참고_01_채점기준표.md|rubric.md"
  "docs/참고_02_답안구조틀.md|answer-structure.md"
  "docs/참고_03_기출분석.md|exam-analysis.md"
  "docs/참고_04_기출파일색인.md|exam-index.md"
  "docs/참고_05_필기정리규칙.md|handwriting-notes.md"
  "docs/참고_06_노션DB.md|notion-db.md"
  "docs/참고_07_경제수식보충_2023-2025.md|econ-formulas.md"
  "docs/참고_08_경제풀이.md|econ-practice.md"
  "docs/참고_09_합격로드맵_2027.md|roadmap-2027.md"
  "docs/참고_10_교재문항색인.md|textbook-problem-index.md"
)
# 코치 지침 원본: instructions/ 의 가장 높은 버전
INSTR=$(ls instructions/예인_프로젝트_지침_v*.md | sort -V | tail -1)
MAP+=("$INSTR|coach-instructions.md")
# 기출 원문 전부
for f in docs/기출원문/*.md; do
  [[ -e "$f" ]] && MAP+=("$f|exam-texts/$(basename "$f")")
done

fail=0
mkdir -p "$REF/exam-texts"
for pair in "${MAP[@]}"; do
  src="${pair%%|*}"; dst="$REF/${pair#*|}"
  [[ -f "$src" ]] || { echo "원본 없음: $src" >&2; fail=1; continue; }
  if (( CHECK )); then
    cmp -s "$src" "$dst" || { echo "불일치: $src ↔ $dst" >&2; fail=1; }
  else
    cp "$src" "$dst"
  fi
done
# 원본이 사라진 기출원문 사본 찾기
for f in "$REF"/exam-texts/*.md; do
  [[ -e "$f" ]] || continue
  [[ -f "docs/기출원문/$(basename "$f")" ]] || {
    if (( CHECK )); then echo "원본 없는 사본: $f" >&2; fail=1; else rm "$f"; fi; }
done
if (( CHECK )); then
  (( fail )) && { echo "→ bash scripts/sync_references.sh 를 돌려 커밋해." >&2; exit 1; }
  echo "references 동기화 OK"
else
  (( fail )) && exit 1
  echo "references 동기화 완료: $REF"
fi
