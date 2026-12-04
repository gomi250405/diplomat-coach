# CHANGELOG

새 항목은 맨 위에 쓴다. 형식: 날짜 · 버전 · 바뀐 것 · 예인이 할 일.

## 2026-12-04 · v0.8 (플러그인 0.8.0) · 자동 업데이트 배포 구조
**바뀐 것**
- 저장소를 Claude 플러그인 마켓플레이스로 바꿈: `.claude-plugin/marketplace.json`, `plugins/diplomat-coach/`. 스킬은 `plugins/diplomat-coach/skills/diplomat-essay-coach/`로 옮김(`.claude/skills/`는 링크).
- `scripts/sync_references.sh`: docs 참고_01~09·기출원문·코치 지침을 스킬 references로 복사. 이번에 references를 docs 최신본으로 맞추고 참고_07·08·09·기출원문·코치 지침을 새로 넣음. SKILL.md에 참고 파일 대응표 추가.
- `scripts/bump_version.sh`, CI(`.github/workflows/plugin.yml`): PR마다 references 동기화·JSON·버전 올림 검사, main에 합치면 릴리스에 .skill 첨부.
- 지침 v0.7 → v0.8: 8절을 「플러그인 자동 업데이트」 흐름으로 바꿈(스킬 references가 기준). 고정 지침 `instructions/예인_프로젝트_지침_고정.md` 추가. v0.7은 archive/로.
- 예인 1회 세팅 문서 `docs/예인_1회세팅_자동업데이트.md`, 오빠 지침·README 갱신.

**아직 안 된 것**
- SKILL.md 본문 규칙은 아직 v0.4 기준(경제풀이 모드 등은 references/coach-instructions.md로만 들어감).

**예인이 할 일 (처음 한 번만)**
- [ ] `docs/예인_1회세팅_자동업데이트.md` 순서대로 세팅. 이후로는 할 일 없음.

## 2026-12-04 · v0.7 · 저장소 첫 등록
**바뀐 것**
- 예인 claude.ai 프로젝트 「외교원 합격 코칭 시스템」의 지침·참고 문서·스킬을 저장소로 옮김.
- 지침 v0.6 → v0.7: 문서 목록에 참고_08·09와 기출원문 추가, 기출은 프로젝트 기출원문 문서를 먼저 보고 드라이브는 그다음, [복습]에 참고_09 단계별 기본값 비교 추가, 8절 「시스템 관리(GitHub 저장소)」 추가.
- 유지보수용 `instructions/오빠_프로젝트_지침.md`, `scripts/build_skill.sh` 추가.

**아직 안 된 것 (README 「승우가 할 일」 참고)**
- 스킬은 v0.4 그대로라 지침 v0.7과 어긋남.
- `docs/기출원문/`에 2013~2025 원문 텍스트가 없음(2026만 있음).

**예인이 할 일**
- [ ] instructions/예인_프로젝트_지침_v0.7.md를 프로젝트 지침 칸에 붙여 넣기 (지금 칸에는 v0.5가 들어 있음)
