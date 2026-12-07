# coach-admin (승우 전용)

예인 워크스페이스의 「외교원 2차 학습 DB」를 승우가 **읽기만** 하는 플러그인.
승우의 기본 노션 커넥터(승우 워크스페이스)는 그대로 두고, 별도 MCP 서버 `notion-yein`으로 붙는다.

> 예인은 이 플러그인을 설치하지 않는다. 예인이 쓰는 건 `diplomat-coach` 하나뿐.

## 왜 공식 호스티드 MCP(mcp.notion.com)가 아니라 토큰 방식인가
- 노션 공식 문서 FAQ: 워크스페이스 **게스트는 Notion MCP에 연결할 수 없다**(인증 거절). 승우는 예인 워크스페이스 게스트라 OAuth 방식이 막힌다.
  - 출처: https://developers.notion.com/guides/mcp/get-started-with-mcp ("Can workspace guests use Notion MCP?")
- 그래서 예인이 만든 **내부 통합(internal integration) 토큰**으로 노션 공식 로컬 서버 `@notionhq/notion-mcp-server`를 돌린다.
- 토큰 권한을 「Read content」만 주면 노션 API 단에서 쓰기가 막힌다 → 진짜 읽기 전용.

## 구성
| 파일 | 내용 |
|---|---|
| `.claude-plugin/plugin.json` | 이름, `userConfig.notion_token`(민감값, 보안 저장소에 저장) |
| `.mcp.json` | 서버 `notion-yein` = `npx -y @notionhq/notion-mcp-server@2.6.1`, `NOTION_TOKEN`은 userConfig에서 |
| `hooks/hooks.json` | 2차 안전장치: `notion-yein`의 쓰기 도구(create·delete·move·patch·post-page·update) 호출을 막음 |

## 1. 예인이 할 일 (처음 한 번, 5분)
1. https://www.notion.so/profile/integrations → **새 통합** → 유형 **내부(Internal)**, 워크스페이스 = 예인 워크스페이스, 이름 예: `승우-읽기전용`
2. **구성(Configuration)** 탭 → 기능(Capabilities)에서 **콘텐츠 읽기(Read content)만** 체크. 업데이트·삽입·댓글·사용자 정보는 끈다.
3. **액세스(Access)** 탭 → 「외교원 2차 학습 DB」 페이지 선택 (하위 DB 4개가 같이 들어감)
4. 토큰(`ntn_...`)을 복사해 승우에게 **카톡 등 개인 채널로** 보낸다. 저장소·노션 페이지에 붙이지 않는다.
- 통합 생성은 워크스페이스 소유자 권한이 필요할 수 있다(확인 필요). 예인이 소유자면 문제없음.
- 끊고 싶으면 예인이 같은 화면에서 통합을 삭제하면 즉시 끊긴다.

## 2. 승우 설치 (Claude Code, 승우 컴퓨터)
필요: Node.js(npx), Claude Code, 이 저장소 읽기 권한(`gh auth login` 등 git 자격 증명).
```bash
claude plugin marketplace add gomi250405/diplomat-coach
claude plugin install coach-admin@diplomat-coach
claude plugin enable coach-admin@diplomat-coach   # 마켓플레이스에서 기본 꺼짐으로 둠
```
- 켤 때 토큰 입력 창이 뜬다. 안 뜨면 `/plugin` → Installed → coach-admin → **Configure options**.
- 확인: 세션에서 `/mcp` → `plugin:coach-admin:notion-yein` 이 connected면 끝.
- 쓰는 법: "notion-yein으로 예인 학습기록 최근 7일 조회해 줘"처럼 서버 이름을 말한다. 승우 기본 노션과 헷갈리지 않게.
- CLI로 설치한 플러그인은 그 컴퓨터에만 남고 claude.ai 계정에 올라가지 않는다(공식 문서). 예인 쪽과 안 섞인다.

## 3. 읽기 전용 원칙
- 1차: 토큰 권한이 Read content뿐 → 노션 API가 쓰기를 거절.
- 2차: `hooks/hooks.json`이 쓰기 도구 호출을 막음(Claude Code에서만 작동).
- 예인 노션에 쓸 일(노션 구조 변경 등)은 기존 규칙대로 참고_06·지침만 고치고, 실제 반영은 예인 쪽 Claude가 한다.
- 조회한 예인의 답안·점수·노션 기록 내용은 이 저장소에 커밋하지 않는다.

## 확인 필요 (공식 문서로 확정 못 한 것)
| 항목 | 현재 판단 |
|---|---|
| claude.ai 채팅·Projects에서 이 서버가 뜨는지 | 안 뜰 가능성이 큼. 공식 문서상 로컬에서 도는 커넥터(Runs in each session)는 Claude Code와 데스크톱 Cowork에서만 작동, 채팅은 아님. 그래서 Claude Code 로컬 전용으로 설계 |
| Claude Code 클라우드 세션(claude.ai/code)에서 | 미확인. 계정 동기화 플러그인만 들어오고, 민감 userConfig 입력 경로도 불명 |
| 예인 쪽 Sync automatically가 같은 마켓플레이스의 **새 플러그인**을 자동 설치하는지 | 문서에는 "설치한 플러그인이 업데이트된다"까지만 있음. 안전장치로 마켓플레이스 항목에 `defaultEnabled: false`. 예인 Plugins 목록에 coach-admin이 보이면 설치하지 말라고만 하면 됨 |
| 쓰기 도구 이름 | `@notionhq/notion-mcp-server@2.6.1`의 OpenAPI operationId 기준. 버전 올리면 hooks 매처 다시 확인 |
