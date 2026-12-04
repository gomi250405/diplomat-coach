# 외교원 2차 학습 코칭 시스템

예인의 외교관후보자 2차(학제통합논술 + 국제정치학·국제법·경제학) 학습을 돕는 Claude 코칭 시스템의 원본 저장소.
예인은 claude.ai 프로젝트 「외교원 합격 코칭 시스템」에서 쓰고, 이 저장소는 그 프로젝트의 지침·참고 문서·스킬을 버전 관리한다.

## 구조
```
CLAUDE.md                         코치 지침 (예인을 코칭하는 Claude가 읽음)
CHANGELOG.md                      버전별 변경 기록
instructions/
  예인_프로젝트_지침_v0.7.md       예인 프로젝트 지침 칸에 붙여 넣을 원본
  오빠_프로젝트_지침.md            승우의 유지보수용 프로젝트 지침
docs/
  참고_01_채점기준표.md ~ 참고_09_합격로드맵_2027.md
  예인_사용가이드.md
  기출원문/                        기출 원문 텍스트 (현재 2026만)
.claude/skills/diplomat-essay-coach/   스킬 원본 (현재 v0.4 — 동기화 필요)
scripts/build_skill.sh            스킬 → dist/diplomat-essay-coach.skill
archive/                          옛 버전 (v0.4 zip, v0.4 .skill)
```

---

## 승우가 할 일

### A. 저장소 세팅 (처음 한 번)
1. GitHub에 **비공개(private)** 저장소를 만든다. 이름 예: `diplomat-coach`
2. 이 폴더를 올린다.
   ```bash
   cd 이_폴더
   git init -b main
   git add .
   git commit -m "v0.7 첫 등록"
   git remote add origin https://github.com/<승우계정>/diplomat-coach.git
   git push -u origin main
   ```
3. 저장소 Settings → Collaborators → 예인 GitHub 계정 초대 (예인이 수락해야 함)
4. Claude GitHub App(https://github.com/apps/claude)을 이 저장소에 설치
5. claude.ai/code → Projects → 새 프로젝트 → Context에 이 저장소 추가 → **Project instructions** 칸에 `instructions/오빠_프로젝트_지침.md` 내용을 붙여 넣기
6. 예인에게 저장소 주소(`<승우계정>/diplomat-coach`) 알려 주기

### B. 프로젝트에서 Claude에게 시킬 첫 작업 (우선순위 순)
아래 문장을 그대로 프로젝트에 보내면 된다.

1. **스킬 v0.7 동기화** — 가장 급함
   > 스킬(.claude/skills/diplomat-essay-coach)이 v0.4라 지침 v0.7이랑 안 맞아. SKILL.md를 지침 v0.7 기준으로 다시 쓰고(경제풀이 모드, 기출원문 문서 우선, 수식 원본 판독 절차, 노션 실제 ID 4개, 참고_08·09 반영), references/는 docs의 참고_01~06 최신본으로 바꾸고, 참고_07·08·09도 references에 추가해 줘. 끝나면 build_skill.sh로 .skill 만들고 PR 열어 줘.

2. **기출원문 2013~2025 채우기**
   > docs/기출원문에 2013~2022 통논, 2013~2025 전공 3과목 원문 텍스트가 빠져 있어. 참고_04의 드라이브 파일 ID로 PDF를 받아 pdftotext로 뽑아서, 예인 프로젝트와 같은 파일 이름(기출원문_통논_2013-2022.md, 기출원문_전공_국제정치학_2013-2025.md, 기출원문_전공_국제법_2013-2025.md, 기출원문_전공_경제학_2013-2025.md)으로 넣어 줘. 각 파일 맨 위에 "경제 수식·표는 빠질 수 있으니 계산 문항은 원본 이미지 판독"이라는 안내를 달아 줘.
   - 드라이브 커넥터가 없거나 폴더 권한이 없으면 이 작업은 예인 쪽 Claude에게 넘겨도 된다.

3. **예인_사용가이드 갱신**
   > docs/예인_사용가이드.md가 v0.4 기준이야(「클로드용」 폴더, 노션 세팅 안내, [경제풀이] 없음). 지금 구조(프로젝트 + 노션 DB 이미 구축 + 저장소 반영 흐름)에 맞게 고쳐 줘.

4. **이름 정리 (선택)**
   > 참고_07 파일 이름은 2023-2025인데 2026까지 들어 있어. 이름을 바꿀지 검토하고, 바꾸면 지침·스킬·다른 문서의 참조도 전부 같이 고쳐 줘.

### C. 고친 뒤 예인 쪽 반영
PR을 main에 합치고 예인에게 알려 주면, 예인이 자기 프로젝트에서 "최신으로 반영해 줘"라고 한다. 지침·스킬이 바뀌었으면 PR 설명의 「예인이 할 일」에 꼭 적어 줘.

---

## 예인이 할 일 (지금)
- [ ] `instructions/예인_프로젝트_지침_v0.7.md` 내용을 claude.ai 프로젝트 「외교원 합격 코칭 시스템」 → 지침 칸에 통째로 붙여 넣기 (지금 칸에는 v0.5가 들어 있음)
- [ ] GitHub 계정 만들고 승우 초대 수락
