# 사회인 야구팀 페이지 운영 설명서

팀별 구글 시트를 읽어 일정·참석·라인업·기록을 보여 주는 휴대폰용 팀 페이지입니다.
주소: https://tg2677-crypto.github.io/b/ (GitHub Pages, `main` 브랜치에 올리면 1~2분 뒤 반영)

제품 설명은 [PRODUCT.md](PRODUCT.md), 디자인 기준은 [DESIGN.md](DESIGN.md)를 보세요.

## 팀과 폴더

| 팀 | 폴더 | 기록 가져오기 | 상태 |
|---|---|---|---|
| 카리스 | `charis/` | 수동 (유니크플레이 캡처 → `charis/update.html`) | 운영 중 |
| 가락불스 | `Garak/` | 자동, 매일 6시 (모션베이스볼) | 운영 중 |
| 래틀러스 | `rattlers/` | 자동, 매일 6시 (나이스캐치) | 운영 중 |
| OBP브라더스 | `obp/` | 수동 (대경볼파크) | **고정**: 2026-12부터 업데이트하지 않음 |

팀 폴더마다 있는 것: `index.html`(페이지 전체), `manifest.webmanifest`·`sw.js`·아이콘(홈 화면 설치), `og.png`(카톡 미리보기), `calendar.ics`(캘린더 구독, 자동 생성).

- 루트의 `charis.html`, `Garak.html`, `rattlers.html`, `obp.html`은 예전 주소로 들어온 사람을 팀 폴더로 보내는 이동 페이지입니다(카톡 미리보기용 태그 포함).
- `gharak/`, `caris/`, `gharak.html`, `caris.html`은 예전 주소를 새 주소로 넘기는 이동 페이지입니다. 덮어쓰지 마세요.

## 데이터 (구글 시트 + Apps Script)

- 팀마다 구글 시트 1개. 페이지는 시트를 직접 읽습니다(`CONFIG.SHEET_ID`). 시트는 "링크가 있는 모든 사용자 보기"여야 합니다.
- 참석·라인업·MVP 투표·승부 예측·시즌 목표(`목표` 탭) 저장과 기록 가져오기(import)는 시트에 붙인 Apps Script 웹앱이 처리합니다(`CONFIG.ATTEND_URL`).
- 용병: 팀원 탭에 없는 이름은 페이지가 `guest: true`로 보내고, 그 경기의 `참석` 탭에만 저장됩니다(시트 구조는 그대로). 팀원 탭에 없는 참석 이름은 페이지에서 용병으로 표시됩니다. 라인업은 팀원이거나 그 날짜 참석 탭에 있는 이름만 받습니다.
- Apps Script 코드 사본: [apps-script/Code.gs](apps-script/Code.gs). 비밀번호는 빈칸으로 바꿔 두었습니다.
- 주의: import는 탭 전체를 덮어씁니다. 기존 행을 합쳐서 올려야 하고, 팀원 탭과 일정의 후기·사진 열은 사람이 관리하므로 보존합니다.

## 코드 고치는 법

카리스·가락불스·래틀러스 세 팀 페이지는 **원본 하나에서 자동으로 만들어집니다.** 팀 폴더의 `index.html`을 직접 고치지 마세요.

| 고칠 것 | 파일 |
|---|---|
| 기능·디자인 (세 팀 공통) | `src/page.html` |
| 팀 이름·시트 ID·로고·날씨 위치·Apps Script 주소 | `src/teams/<폴더>.config.js` |
| 팀 목록 (팀 추가) | `src/teams.json` |

1. 위 원본을 고치고, 기능을 바꿨으면 `src/page.html`의 `const BUILD = '...'` 버전을 올립니다. 휴대폰이 새로고침할 때 이 값이 바뀌었으면 새 페이지를 받습니다.
2. 페이지를 만듭니다: `node scripts/build-pages.mjs` → `charis/`, `Garak/`, `rattlers/`의 `index.html`이 새로 써집니다.
3. 점검을 돌립니다.
   ```sh
   node scripts/build-pages.mjs --check                         # 만든 페이지가 원본과 일치하는지
   node scripts/check.mjs                                       # 문법·형식·세 팀 공통 코드 일치
   npm i --no-save playwright && node scripts/smoke.mjs         # 샘플 데이터로 탭 전부 열어 오류 확인
   ```
   PR을 올리면 GitHub Actions가 같은 점검을 자동으로 돌립니다(`.github/workflows/check.yml`). 2번을 빼먹으면 여기서 실패합니다.
4. 캘린더 봇이 `main`에 3시간마다 커밋하므로 push 전에 `git pull` 합니다.

**OBP(`obp/index.html`)는 원본에서 만들지 않는 고정 파일입니다.** 2026-12부터 업데이트하지 않으므로 공통 기능을 바꿔도 OBP에는 들어가지 않습니다.

**팀 추가:** 팀 폴더를 만들고(manifest·sw.js·아이콘·og.png는 기존 팀 것을 복사해 이름만 바꿈), `src/teams/<폴더>.config.js`를 기존 팀 것으로 복사해 고친 뒤 `src/teams.json`에 한 줄 추가, `node scripts/build-pages.mjs`. 캘린더를 쓰려면 `scripts/build-calendars.mjs`의 TEAMS에도 추가합니다.

## 자동 작업

- `calendars.yml`: 3시간마다 시트 "일정" 탭으로 팀별 `calendar.ics`를 만들어 커밋합니다(`scripts/build-calendars.mjs`).
- 같은 `calendars.yml`이 시즌 기록도 `<팀폴더>/seasons/<연도>.json`에 보관합니다(`scripts/archive-seasons.mjs`). 새 시즌 기록이 시트를 덮어써도 페이지는 이 파일로 지난 시즌을 보여 줍니다. 지난 시즌 파일은 지우지 마세요. OBP는 보관하지 않습니다.
- `videos.yml`: 시즌 기록이 갱신될 때마다 영상이 없는 새 경기를 찾아 블렌더 3D 영상을 만들고 `<팀폴더>/videos/`에 올립니다. 아래 "경기 영상" 참고.
- `check.yml`: PR과 `main` push마다 위 점검을 돌립니다.
- 시트 쪽 자동 동기화(가락불스·래틀러스)는 Apps Script 시간 트리거(`setupAutoSync`)로 돌아갑니다.
- 시트 주간 백업: [apps-script/Backup.gs](apps-script/Backup.gs)를 팀 시트마다 설치하면 매주 월요일 새벽 드라이브 "야구팀 시트 백업" 폴더에 사본이 쌓입니다(최근 12주 보관).

## 문제가 생겼을 때

- 페이지가 깨졌으면: GitHub에서 마지막 PR을 되돌리기(Revert) 하면 1~2분 뒤 이전 상태로 돌아갑니다.
- "탭을 읽지 못했어요": 시트 공유 설정, 탭 이름(일정·팀원·박스스코어 등)이 바뀌지 않았는지 확인합니다.
- 참석 저장이 안 되면: Apps Script 웹앱 주소가 바뀌지 않았는지(새 배포를 만들면 주소가 바뀜) 확인하고 `CONFIG.ATTEND_URL`을 고칩니다. 같은 주소를 유지하려면 "배포 관리 → 수정 → 새 버전"으로 배포합니다.
- 시트 내용이 날아갔으면: 먼저 시트의 "파일 → 버전 기록"으로 되돌려 보고, 안 되면 드라이브 "야구팀 시트 백업" 폴더의 사본에서 탭을 복사해 옵니다(Backup.gs 맨 위 설명 참고).
- 카리스 기록을 잘못 반영했으면: `charis/update.html`의 되돌리기 버튼을 씁니다.

## 경기 영상 (블렌더)

새 경기의 이닝스코어·박스스코어·타석기록이 시트에 들어오면 3시간 안팎으로 기록이 보관되고, 이어서 `videos.yml`이 영상을 만들어 지난 경기 카드에 "경기 영상 보기"가 나타납니다. 기록이 다 없으면 만들지 않습니다. OBP는 만들지 않습니다.

- **지난 경기를 만들거나 다시 만들기:** GitHub의 Actions → "경기 영상 만들기 (블렌더)" → Run workflow에서 팀과 날짜를 고릅니다. 기록을 나중에 고쳤을 때도 이렇게 다시 만듭니다.
- **유니폼·로고 바꾸기:** `video/uniforms.json`의 색과 로고 글자를 고칩니다. 이후 영상부터 적용됩니다.
- **선수 얼굴:** `video/looks.json`은 같은 사람이 세 팀에서 같은 얼굴로 나오게 하는 표입니다.
- 순서: `plan.mjs`(명장면 고르기, 페이지의 다시보기 계산을 그대로 사용) → `render.py`(장면 그리기) → `compose.py`(자막·소리) → `register.mjs`(목록에 등록).
- 영상이 실제와 다른 점: 타구 궤적, 수비 동작, 관중석은 연출입니다. 점수·주자·타순은 기록에서 가져옵니다.
