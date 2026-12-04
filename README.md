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

- 루트의 `charis.html`, `Garak.html` 등은 예전 주소용 사본이라 팀 폴더 `index.html`과 같아야 합니다.
- `gharak/`, `caris/`, `gharak.html`, `caris.html`은 예전 주소를 새 주소로 넘기는 이동 페이지입니다. 덮어쓰지 마세요.

## 데이터 (구글 시트 + Apps Script)

- 팀마다 구글 시트 1개. 페이지는 시트를 직접 읽습니다(`CONFIG.SHEET_ID`). 시트는 "링크가 있는 모든 사용자 보기"여야 합니다.
- 참석·라인업·MVP 투표·승부 예측 저장과 기록 가져오기(import)는 시트에 붙인 Apps Script 웹앱이 처리합니다(`CONFIG.ATTEND_URL`).
- Apps Script 코드 사본: [apps-script/Code.gs](apps-script/Code.gs). 비밀번호는 빈칸으로 바꿔 두었습니다.
- 주의: import는 탭 전체를 덮어씁니다. 기존 행을 합쳐서 올려야 하고, 팀원 탭과 일정의 후기·사진 열은 사람이 관리하므로 보존합니다.

## 코드 고치는 법

1. 카리스·가락불스·래틀러스 세 팀은 `CONFIG` 블록과 머리말(팀 이름·주소)만 다르고 나머지 코드는 같습니다. 기능이나 디자인을 고치면 세 파일에 똑같이 적용합니다. OBP는 고치지 않습니다.
2. `const BUILD = '...'` 버전을 올립니다. 휴대폰이 새로고침할 때 이 값이 바뀌었으면 새 페이지를 받습니다.
3. 팀 폴더 `index.html`을 루트 사본(`charis.html` 등)에 복사합니다.
4. 점검을 돌립니다.
   ```sh
   node scripts/check.mjs                                       # 문법·형식·세 팀 공통 코드 일치
   npm i --no-save playwright && node scripts/smoke.mjs         # 샘플 데이터로 탭 전부 열어 오류 확인
   ```
   PR을 올리면 GitHub Actions가 같은 점검을 자동으로 돌립니다(`.github/workflows/check.yml`).
5. 캘린더 봇이 `main`에 3시간마다 커밋하므로 push 전에 `git pull` 합니다.

## 자동 작업

- `calendars.yml`: 3시간마다 시트 "일정" 탭으로 팀별 `calendar.ics`를 만들어 커밋합니다(`scripts/build-calendars.mjs`).
- `check.yml`: PR과 `main` push마다 위 점검을 돌립니다.
- 시트 쪽 자동 동기화(가락불스·래틀러스)는 Apps Script 시간 트리거(`setupAutoSync`)로 돌아갑니다.

## 문제가 생겼을 때

- 페이지가 깨졌으면: GitHub에서 마지막 PR을 되돌리기(Revert) 하면 1~2분 뒤 이전 상태로 돌아갑니다.
- "탭을 읽지 못했어요": 시트 공유 설정, 탭 이름(일정·팀원·박스스코어 등)이 바뀌지 않았는지 확인합니다.
- 참석 저장이 안 되면: Apps Script 웹앱 주소가 바뀌지 않았는지(새 배포를 만들면 주소가 바뀜) 확인하고 `CONFIG.ATTEND_URL`을 고칩니다. 같은 주소를 유지하려면 "배포 관리 → 수정 → 새 버전"으로 배포합니다.
- 카리스 기록을 잘못 반영했으면: `charis/update.html`의 되돌리기 버튼을 씁니다.
