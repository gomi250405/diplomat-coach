# CHANGELOG

새 항목은 맨 위에 쓴다. 형식: 날짜 · 버전 · 바뀐 것 · 예인이 할 일.

## 2026-12-08 · v0.9 (플러그인 0.9.0) · [필기] 손필기풍 PDF + 카드 규칙 보강
**바뀐 것**
- [필기] 정리본을 손필기풍 PDF로 준다: 모눈종이 바탕, 강원교육모두체, 형광펜(노랑·파랑·분홍), 남색 번호 제목, 정사각형 그래프(x·y 같은 눈금), 빨간 확인 필요 박스, 코치 보충은 회색. 카드마다 한 쪽, 한 번 올린 노트는 PDF 한 파일.
- 스킬에 `scripts/note_pdf.py`(reportlab), `assets/fonts/GangwonEduModu-Bold.ttf`, `assets/note-example.json` 추가. SKILL.md에 사용법.
- 참고_05: 2절 출력 순서에 PDF·학습기록 추가, 「코치 보충」 라벨(「교재 보완」 금지), 이해 확인 질문은 노트 한 번에 2개, 4절 기출 연결을 참고_03 + 기출문항 DB 발문 요약 + 전공 원문까지 찾도록, 답안 활용 문장 카드마다(기초 정의 카드는 생략 가능), 6절 PDF 형식, 7절 [필기] 학습기록 1장.
- 지침 v0.8 → v0.9: [필기] 행에 위 흐름 반영. v0.8은 archive/로.
- 사용가이드: 필기 PDF 한 줄 추가.

**예인이 할 일**
- [ ] 없음(자동 업데이트). 다음 [필기] 때 PDF가 안 나오면 "버전 뭐야?"로 0.9인지 확인
- [ ] 기출문항 DB 2025경제-2-2 발문 요약의 「오쿈」 → 「오쿤」 오타 고치기(프로젝트에서 "고쳐 줘")

## 2026-12-08 · coach-admin 0.1.1 (diplomat-coach 그대로) · 클라우드에서 노션 직접 호출 안내
**바뀐 것**
- coach-admin README 2-1절: 클라우드 프로젝트에서는 환경 네트워크 시크릿으로 api.notion.com을 curl로 직접 호출. 읽기(학습 DB·하위 DB 4개·주간 리포트) 검증 완료, 쓰기 거절은 미판별.

**예인이 할 일**
- [ ] 노션 통합 「승우-읽기전용」 기능(Capabilities)이 「콘텐츠 읽기」만인지 확인

## 2026-12-07 · coach-admin 0.1.0 (diplomat-coach 0.8.0 그대로) · 승우 전용 노션 조회 플러그인
**바뀐 것**
- 마켓플레이스에 두 번째 플러그인 `coach-admin` 추가(`defaultEnabled: false`). 예인 플러그인 `diplomat-coach`는 내용·버전 그대로.
- `plugins/coach-admin/`: MCP 서버 `notion-yein`(노션 공식 로컬 서버 `@notionhq/notion-mcp-server@2.6.1`, 예인이 만든 읽기 전용 통합 토큰 사용), 쓰기 도구 차단 훅, README(설치·토큰 발급·읽기 전용 원칙·확인 필요 목록).
- 공식 호스티드 MCP(mcp.notion.com)는 게스트 연결이 막혀 있어(노션 공식 FAQ) 토큰 방식으로 감.
- CI: 버전 검사를 플러그인별로(diplomat-coach는 plugins/diplomat-coach·docs·예인 지침, coach-admin은 자기 폴더만). skills 없는 플러그인 허용, `.mcp.json` JSON 검사 추가.
- `scripts/bump_version.sh`: 두 번째 인자로 플러그인 이름(기본 diplomat-coach).

**예인이 할 일**
- [ ] 노션에서 읽기 전용 내부 통합을 만들어 「외교원 2차 학습 DB」에 연결하고 토큰을 승우에게 전달 (`plugins/coach-admin/README.md` 1절)
- [ ] Plugins 목록에 coach-admin이 보여도 설치하지 않기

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
