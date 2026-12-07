# 외교원 2차 학습 코칭 시스템

예인의 외교관후보자 2차(학제통합논술 + 국제정치학·국제법·경제학) 학습을 돕는 Claude 코칭 시스템의 원본 저장소.
예인은 claude.ai 프로젝트 「외교원 합격 코칭 시스템」에서 쓰고, 이 저장소는 그 프로젝트의 지침·참고 문서·스킬을 버전 관리한다.

## 구조
이 저장소 자체가 **Claude 플러그인 마켓플레이스**다. 예인 계정이 이걸 자동 동기화로 구독하므로, main에 합치고 버전만 올리면 예인 쪽에 저절로 반영된다.
```
.claude-plugin/marketplace.json   마켓플레이스 목록 + 플러그인 버전 (버전 올려야 예인 쪽 업데이트)
plugins/diplomat-coach/           플러그인
  skills/diplomat-essay-coach/    스킬 (SKILL.md + references/ ← docs·지침 자동 복사)
plugins/coach-admin/              승우 전용: 예인 노션 DB 읽기 전용 조회(notion-yein). 예인은 설치 안 함. README 참고
.claude/skills/diplomat-essay-coach  → 위 스킬로 가는 링크 (Claude Code용)
CLAUDE.md                         코치 지침 (예인을 코칭하는 Claude가 읽음)
CHANGELOG.md                      버전별 변경 기록
instructions/
  예인_프로젝트_지침_v0.9.md       코치 지침 원본 (→ references/coach-instructions.md)
  예인_프로젝트_지침_고정.md       예인 프로젝트 지침 칸에 한 번만 붙여 넣는 고정판
  오빠_프로젝트_지침.md            승우의 유지보수용 프로젝트 지침
docs/
  참고_01_채점기준표.md ~ 참고_09_합격로드맵_2027.md
  기출원문/                        기출 원문 텍스트 (현재 2026만)
  예인_사용가이드.md
  예인_1회세팅_자동업데이트.md     예인이 처음 한 번 할 세팅
scripts/
  sync_references.sh              docs·지침 → 스킬 references 복사
  bump_version.sh                 플러그인 버전 올리기
  build_skill.sh                  예비용 .skill 패키징
.github/workflows/plugin.yml      PR 검사 + main 합치면 릴리스에 .skill 첨부
archive/                          옛 버전
```

## 고칠 때 순서 (매번)
1. 브랜치에서 docs/지침/SKILL.md 고치기
2. `bash scripts/sync_references.sh` → `bash scripts/bump_version.sh` (patch, 큰 변경은 minor)
3. CHANGELOG 맨 위에 한 줄, PR → CI 초록 → main에 합치기 → 끝 (예인 쪽 자동)

---

## 승우가 할 일

### A. 저장소 세팅 (처음 한 번)
1. GitHub에 **비공개(private)** 저장소 `diplomat-coach`를 만들고 이 폴더를 올린다.
2. 저장소 Settings → Collaborators → 예인 GitHub 계정 초대 (예인이 수락해야 함)
3. Claude GitHub App(https://github.com/apps/claude)을 이 저장소에 설치 (예인 쪽 자동 동기화에 필요)
4. claude.ai/code → Projects → 이 저장소 연결 → Project instructions 칸에 `instructions/오빠_프로젝트_지침.md` 붙여 넣기
5. 예인에게 `docs/예인_1회세팅_자동업데이트.md`를 보내고 저장소 주소(`<승우계정>/diplomat-coach`)를 알려 주기

### B. 프로젝트에서 Claude에게 시킬 첫 작업 (우선순위 순)
아래 문장을 그대로 프로젝트에 보내면 된다.

1. **스킬 v0.7 동기화** — 가장 급함
   > 스킬(plugins/diplomat-coach/skills/diplomat-essay-coach)의 SKILL.md 본문이 v0.4라 지침 v0.8이랑 안 맞아. SKILL.md를 지침 v0.8 기준으로 다시 쓰고(경제풀이 모드, 기출원문 문서 우선, 수식 원본 판독 절차, 노션 실제 ID 4개, 참고_08·09 반영), references는 sync_references.sh로 이미 자동 복사되니 SKILL.md 본문만 고치면 돼. 끝나면 bump_version.sh로 버전 올리고 PR 열어 줘.

2. **기출원문 2013~2025 채우기**
   > docs/기출원문에 2013~2022 통논, 2013~2025 전공 3과목 원문 텍스트가 빠져 있어. 참고_04의 드라이브 파일 ID로 PDF를 받아 pdftotext로 뽑아서, 예인 프로젝트와 같은 파일 이름(기출원문_통논_2013-2022.md, 기출원문_전공_국제정치학_2013-2025.md, 기출원문_전공_국제법_2013-2025.md, 기출원문_전공_경제학_2013-2025.md)으로 넣어 줘. 각 파일 맨 위에 "경제 수식·표는 빠질 수 있으니 계산 문항은 원본 이미지 판독"이라는 안내를 달아 줘.
   - 드라이브 커넥터가 없거나 폴더 권한이 없으면 이 작업은 예인 쪽 Claude에게 넘겨도 된다.

3. **예인_사용가이드 갱신**
   > docs/예인_사용가이드.md가 v0.4 기준이야(「클로드용」 폴더, 노션 세팅 안내, [경제풀이] 없음). 지금 구조(프로젝트 + 노션 DB 이미 구축 + 저장소 반영 흐름)에 맞게 고쳐 줘.

4. **이름 정리 (선택)**
   > 참고_07 파일 이름은 2023-2025인데 2026까지 들어 있어. 이름을 바꿀지 검토하고, 바꾸면 지침·스킬·다른 문서의 참조도 전부 같이 고쳐 줘.

### C. 고친 뒤 예인 쪽 반영
버전 올린 PR을 main에 합치면 끝. 예인 계정이 자동으로 가져간다. 고정 지침이나 노션 구조가 바뀐 경우만 PR 「예인이 할 일」에 적고 알려 준다.

---

## 예인이 할 일 (처음 한 번)
- [ ] `docs/예인_1회세팅_자동업데이트.md` 순서대로 (GitHub 초대 수락 → 마켓플레이스 추가 + Sync automatically → 옛 스킬 끄기 → 고정 지침 붙여 넣기)
