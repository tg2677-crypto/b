---
name: 사회인 야구팀 페이지
description: 네 사회인 야구팀(가락불스·카리스·래틀러스·OBP브라더스)의 일정·라인업·기록 모바일 페이지
colors:
  board-night: "#0E2418"
  board-night-dark: "#06100B"
  dugout-green: "#1F5A3A"
  dugout-green-dark: "#4FAE7C"
  scoreboard-amber: "#F5B82E"
  crest-red: "#C8262F"
  win-green: "#1F7A4D"
  win-green-dark: "#3FA06C"
  loss-clay: "#B3412E"
  loss-clay-dark: "#D4604B"
  draw-slate: "#6B7A72"
  draw-slate-dark: "#7F8F86"
  turf-field: "#163A27"
  chalk-bg: "#F3F6F1"
  chalk-bg-dark: "#0B1510"
  surface: "#FFFFFF"
  surface-dark: "#13221A"
  ink: "#14201A"
  ink-dark: "#EAF1EC"
  mute: "#5A6A60"
  mute-dark: "#9AAC9F"
  line: "#E2E8E1"
  line-dark: "#20332A"
typography:
  dday:
    fontFamily: "Pretendard Variable, Pretendard, Noto Sans KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif"
    fontSize: "56px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "-0.04em"
  score:
    fontFamily: "Pretendard Variable, Pretendard, sans-serif"
    fontSize: "26px"
    fontWeight: 800
    letterSpacing: "0em"
  headline:
    fontFamily: "Pretendard Variable, Pretendard, sans-serif"
    fontSize: "19px"
    fontWeight: 800
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Pretendard Variable, Pretendard, sans-serif"
    fontSize: "18px"
    fontWeight: 700
    letterSpacing: "-0.02em"
  body:
    fontFamily: "Pretendard Variable, Pretendard, Noto Sans KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.55
    letterSpacing: "-0.01em"
  label:
    fontFamily: "Pretendard Variable, Pretendard, sans-serif"
    fontSize: "12px"
    fontWeight: 600
rounded:
  sm: "8px"
  md: "12px"
  lg: "16px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  section: "32px"
components:
  button-primary:
    backgroundColor: "{colors.dugout-green}"
    textColor: "{colors.surface}"
    rounded: "{rounded.md}"
    padding: "11px"
  button-board:
    backgroundColor: "{colors.scoreboard-amber}"
    textColor: "#1A1A12"
    rounded: "{rounded.md}"
    padding: "7px 12px"
  segment:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "9px"
  segment-on:
    backgroundColor: "{colors.dugout-green}"
    textColor: "{colors.surface}"
    rounded: "{rounded.md}"
  chip:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "8px 14px"
  chip-on:
    backgroundColor: "{colors.dugout-green}"
    textColor: "{colors.surface}"
    rounded: "{rounded.pill}"
  card:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.lg}"
    padding: "16px"
  board:
    backgroundColor: "{colors.board-night}"
    textColor: "{colors.ink-dark}"
    rounded: "{rounded.lg}"
    padding: "20px"
  result-badge-win:
    backgroundColor: "{colors.win-green}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: "3px 9px"
  result-badge-loss:
    backgroundColor: "{colors.loss-clay}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: "3px 9px"
  input-search:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "12px 14px"
---

# Design System: 사회인 야구팀 페이지

> 현재 배포된 v70 코드(팀 페이지, 지금은 원본 `src/page.html`)에서 뽑았습니다. 기본 색은 첫 `<style>`의 `:root`, Impeccable 다듬기 값은 `</head>` 앞 `<style id="impeccable">` 블록에 있습니다. 두 곳이 다르면 뒤쪽(impeccable 블록) 값이 실제 화면 값이며, 위 토큰은 그 값을 적었습니다.

## Overview

**Creative North Star: "야간 경기 전광판"**

밤 구장의 짙은 초록 전광판과 호박색 숫자가 기준입니다. 헤더·다음 경기 카드·KBO 중계식 라인업처럼 "경기 정보"는 어두운 전광판 면에 호박색 강조로, 나머지 목록·기록·팀원은 밝은 분필색 바탕 위 흰 카드로 조용하게 놓습니다. 화면은 휴대폰 세로 640px 폭 한 줄 구성이며, 정보가 많은 기록 화면도 표와 카드로 촘촘하게 보여 줍니다.

v68 다듬기(Impeccable 기준)로 장식은 덜고 정리했습니다. 굵기는 800/700 두 단계, 반경은 8/12/16px 세 단계, 카드 옆줄 강조·배너 장식 빛·알약 테두리 링크는 뺐습니다.

**Key Characteristics:**
- 어두운 전광판 면 + 호박색 숫자 / 밝은 분필색 면 + 흰 카드, 두 가지 면만 씁니다.
- 승·패·무는 정해진 세 색으로만 표시합니다.
- 숫자는 모두 고정폭 숫자(`tabular-nums`).
- 네 팀이 같은 색·같은 컴포넌트를 씁니다. 팀 차이는 로고·이름·문구뿐입니다.
- 라이트/다크는 기기 설정을 따릅니다.

## Colors

밤 구장 초록을 바탕으로, 호박색 하나만 소리 내는 차분한 팔레트입니다.

### Primary
- **더그아웃 그린** (dugout-green): 선택된 칩·세그먼트·저장 버튼, 하단 탭 현재 아이콘 배경(16% 섞음), 수치 강조 글자. 다크에서는 더 밝은 dugout-green-dark로 바뀌고 그 위 글자는 board-night-dark.
- **전광판 나이트** (board-night): 헤더, 다음 경기 전광판, KBO 라인업 판, 로딩 화면, `theme-color`.

### Secondary
- **전광판 호박** (scoreboard-amber): 전광판 위 D-day 숫자, 타순 번호, 전광판 안 링크·버튼, 포커스 테두리(3px). 밝은 면 위 글자색으로는 쓰지 않습니다(대비 부족). 다크 모드 배너 문구에는 씁니다.

### Tertiary
- **크레스트 레드** (crest-red): 헤더 아래 2px 줄, KBO 라인업 머리띠 그라데이션, 선발투수 라벨. 면을 채우는 용도로 넓게 쓰지 않습니다.

### Neutral
- **분필 바탕** (chalk-bg / 다크 chalk-bg-dark): 페이지 바탕, 표 머리줄, 시트 안 버튼 바탕.
- **표면** (surface / 다크 surface-dark): 카드, 표, 입력칸, 하단 탭(88% + 블러).
- **잉크** (ink / 다크 ink-dark): 본문 글자. 전광판 위 글자도 ink-dark.
- **흐림** (mute / 다크 mute-dark): 날짜·보조 설명·표 머리 글자.
- **선** (line / 다크 line-dark): 카드 테두리, 표 줄, 목록 구분선.
- **잔디** (turf-field): 라인업 그라운드 SVG 바탕.

### 결과 색
- **승** win-green, **패** loss-clay, **무** draw-slate (다크는 각 `-dark`). 결과 배지, 참석 요약 점(참석=승색, 불참=패색), 승리확률 표의 오름/내림에 씁니다.

### Named Rules
**The One Amber Rule.** 호박색은 어두운 전광판 면 위에서만 숫자·링크·포커스에 씁니다. 밝은 면에서 강조가 필요하면 더그아웃 그린을 씁니다.

**The Three Results Rule.** 승·패·무에는 정해진 세 색만 쓰고, 다른 의미에 그 색을 빌려 쓰지 않습니다.

**The Shared Palette Rule.** 네 팀 `:root` 값은 똑같이 유지합니다. 한 팀만 색을 바꾸지 않습니다.

## Typography

**Display Font:** Pretendard Variable (Pretendard → Noto Sans KR → Apple SD Gothic Neo → Malgun Gothic 순 대체)
**Body Font:** 같은 Pretendard
**Label/Mono Font:** 따로 없음. 숫자는 `font-variant-numeric: tabular-nums`.

**Character:** 한 글꼴로 굵기만 바꿔 위계를 만드는, 스포츠 중계 자막처럼 단단하고 또렷한 조합입니다.

### Hierarchy
- **D-day** (800, 56px, 줄간 1, 자간 -0.04em): 전광판 남은 날짜 숫자. 호박색.
- **Score** (800, 26px): 경기 카드 점수.
- **Headline** (800, 19px, 자간 -0.02em): 섹션 제목 `h2`, 헤더 팀 이름. 위 여백 32px.
- **Title** (700, 18px): 상대팀 이름, 전광판 "vs" 줄(22px).
- **Body** (400, 15px, 줄간 1.55, 자간 -0.01em): 기본 글. 입력칸은 16px(아이폰 확대 방지).
- **Label** (600~700, 11~13px): 날짜, 배지, 표 머리, 탭 글자.

### Named Rules
**The Two Weights Rule.** 제목·숫자는 800, 강조는 700, 버튼·라벨은 600. 900은 쓰지 않습니다.

**The Korean Wrap Rule.** 본문은 `word-break: keep-all` + `overflow-wrap: anywhere`, 제목은 `text-wrap: balance`, 문단은 `text-wrap: pretty`.

## Layout

- 본문 폭 최대 640px 가운데 정렬, 좌우 여백 16px. 바텀 시트도 최대 640px.
- 섹션 제목 위 32px, 카드 사이 12px, 카드 안 16px, 전광판 안 20px.
- 하단 고정 탭(5개: 일정·분석·라인업·기록·팀원) 높이만큼 본문 아래에 72px + 안전영역을 비웁니다. 헤더는 위에 고정(sticky), 아이폰 노치 안전영역 반영.
- 라인업: 그라운드 58% + KBO 타순판 나머지, 560px 이상에서 60%로 넓힘.
- 2열 그리드(시상 카드, MVP 후보)는 380px 이하에서 1열로 접힘. 배지는 3열.
- 넓은 표는 가로 스크롤, 첫 열(이름) 고정.

## Elevation & Depth

거의 평평합니다. 깊이는 면 색(분필 바탕 → 흰 카드 → 어두운 전광판)으로 나눕니다. 라이트 모드 카드에만 아주 옅은 그림자를 깔고, 다크 모드에서는 그림자를 끄고 테두리 선으로만 구분합니다.

### Shadow Vocabulary
- **카드 기본** (`box-shadow: 0 1px 2px rgba(20,32,26,.05), 0 2px 8px rgba(20,32,26,.04)`): 라이트 모드 카드. 다크는 `none`.
- **로고 테두리** (`0 0 0 2px rgba(255,255,255,.22)`): 헤더 팀 로고 원.
- **선택 테두리** (`inset 0 0 0 1px` 선택 색): MVP 후보·배지 선택 표시.

### Named Rules
**The Flat Dark Rule.** 다크 모드에는 그림자를 쓰지 않습니다.

## Shapes

반경 세 단계: 작은 배지·링크 버튼 8px, 버튼·입력칸·세그먼트·표 12px, 카드·전광판 16px. 칩·닫기 버튼·탭 아이콘 배경은 완전 둥근 알약(999px). 바텀 시트는 위쪽만 18px. 로고는 원. 카드 왼쪽 굵은 색 줄 같은 옆줄 강조는 쓰지 않습니다.

## Components

### Buttons
- **Shape:** 12px 둥근 모서리.
- **Primary (저장·공유·캘린더 연결):** 더그아웃 그린 바탕 + 흰 글자, 700. 시트 안 큰 버튼은 높이 46~50px.
- **Board (전광판 안 "상대 분석 보기" 등):** 호박색 바탕 + 거의 검은 글자.
- **Secondary:** 분필 바탕 또는 흰 바탕 + 선 테두리.
- **누름 반응:** `scale(.98)` 0.12s, 이징 `cubic-bezier(.25,1,.5,1)`. 포커스는 호박색 3px 테두리 + 2px 띄움.

### Chips
- **Style:** 흰 바탕, 선 테두리, 알약 모양, 14px.
- **State:** 선택 시 더그아웃 그린 바탕 + 흰 글자 + 700. `aria-pressed`로 상태 표시.

### Cards / Containers
- **Corner Style:** 16px.
- **Background:** 표면색, 1px 선 테두리.
- **Shadow Strategy:** Elevation 참고(라이트만 옅게).
- **Internal Padding:** 16px.
- **경기 카드:** 날짜(13px, 흐림) → 상대팀(18px/700) → 점수(26px/800) + 승패 배지.

### Inputs / Fields
- **Style:** 흰 바탕, 선 테두리, 12px 반경, 16px 글자.
- **Focus:** 호박색 3px 포커스 테두리.

### Navigation
- **헤더:** 전광판 나이트 바탕, 아래 크레스트 레드 2px 줄, 왼쪽 로고(36px 원)+팀 이름(19px/800), 오른쪽 조용한 테두리 버튼.
- **하단 탭:** 표면색 88% + 블러, 위 1px 선. 현재 탭은 글자 700 + 잉크색, 아이콘 뒤에 더그아웃 그린 16% 알약 배경. 굵은 위쪽 막대는 쓰지 않습니다.

### 다음 경기 전광판 (Signature)
전광판 나이트 면, 16px 반경, 20px 안 여백. 왼쪽 큰 호박색 D-day 숫자, 오른쪽 상대·장소·시간·날씨. 지도 링크는 밑줄 글자 링크(높이 32px), 캘린더 버튼은 호박색 테두리.

### KBO 중계식 라인업 (Signature)
전광판 면 위 타순판. 머리띠는 크레스트 레드 그라데이션, 줄 높이 27px, 짝수 줄 4% 밝게, 타순 번호 호박색, 내 이름 줄은 호박 22% 배경 + 왼쪽 3px 호박 줄. 옆에 잔디 그라운드 SVG에 수비 위치 표시.

### 참석 요약
테두리 알약 대신 색 점(8px) + 숫자. 참석은 승색, 불참은 패색, 미응답은 선 색.

### 팀원 목록
카드 나열이 아닌 한 묶음 목록: 아래 1px 선만, 등번호 20px 흐림색, 이름 16px.

### 경기 다시보기 3D (v70)
three.js 장면: 관중석, 3D 전광판, 중계 망원 카메라, 좌우 드래그 회전. 로드 실패 시 2D로 대체. 색은 위 팔레트를 따릅니다.

### 홈 화면 설치 안내 (v71)
하단 탭 바로 위에 뜨는 표면색 카드(16px 반경, 옅은 그림자): 팀 아이콘(36px, 8px 반경) + 제목(15px/700) + 한 줄 설명 + 더그아웃 그린 "설치" 버튼 + ✕. 안드로이드 크롬은 설치 버튼, 카톡 안(안드로이드)은 "크롬으로", 아이폰은 공유 버튼 안내. ✕를 누르면 다시 안 뜹니다.

### 링크 미리보기·앱 아이콘 (v71)
팀 폴더마다 `og.png`(1200×630, 전광판 나이트 바탕 + 왼쪽 로고 타일 + 호박색 SINCE + 팀 이름 Pretendard Black + 아래 크레스트 레드 줄)와 `icon-192/512`, `icon-maskable-512`, `apple-touch-icon`(로고 바탕색으로 꽉 채움). 로고를 바꾸면 이 그림들도 다시 만듭니다.

### 고급 기록·순위 막대·비교 레이더 (v72)
기록 탭 "📊 고급"은 타자/투수 세그먼트 + 기록 칩 + 설명 카드 + 순위 막대(`.rkrow`) 순서입니다. 막대는 `--chip-on` 한 색, 규정 미달 선수는 점선 아래에 `--mute` 막대와 흐린 글씨로 둡니다. 세로선은 규정 채운 선수 평균입니다. 선수 카드의 고급 기록은 값 + 팀 내 순위 막대(1위 = 꽉 참) + "팀 N위 / M명"입니다. 선수 비교 레이더는 두 번째 선수 색으로 `--cmp-b`(라이트 #A86F00, 다크 #F5B82E 호박색)를 씁니다. 첫 번째 선수는 `--chip-on`입니다.

### 나의 시즌 카드 (v75)
선수별 결산 이미지(1080px 폭, 높이는 내용만큼). 전광판 나이트 세로 그라데이션 + 위쪽 크레스트 레드 줄, 별명은 호박 13% 면 위 호박색 800, 기록 타일은 흰색 7% 면. 팀 내 1위 칩만 호박색으로 채우고 2~3위는 흰색 10% 면입니다. 굵기는 800/700/600/500만 씁니다. 기록 탭 "시상·전적" 맨 위 이름 칩과 선수 카드 버튼에서 바텀 시트로 열고, 공유 버튼은 시트 아래에 붙어 있습니다. 놀리는 문구는 쓰지 않고, 기록이 적은 선수에게는 응원하는 별명을 줍니다.

### 투수 등판 관리 (v76)
기록 탭 "투수" 맨 위 카드(`.pcare`)입니다. 투수마다 이름 + 상태 태그(`.pcare-tag`: 등판 가능 = 승 초록, 주의 = 호박색, 휴식 필요 = 패 클레이, 8px 반경) + 이유 한 줄 + 팀 이닝 비중 막대(`.advbar`)를 둡니다. 상태는 색만으로 구분하지 않고 항상 글자를 같이 씁니다. 라인업 만들기의 투수 자리에는 주의·휴식 필요일 때만 `.pcare-warn` 안내를 띄웁니다.

### 예정 경기가 없을 때 (v81)
일정 탭은 전광판 자리에 "시즌 돌아보기"(`.board.season`, 성적은 호박색 34px/800) + 명경기 카드 + 시즌 목표를, 분석 탭은 "우리 팀 분석" 카드(`.tana`)를 보여 줍니다. 이닝별 막대는 득점 = `--win`, 실점 = `--loss`이고 범례와 숫자를 항상 같이 씁니다. 다음 경기가 등록되면 원래 화면으로 돌아갑니다.

### 경기 영상 (v82, 세로 v86)
지난 경기 카드와 명경기 카드에 16:9 표지 버튼(`.gvid`, `--r-md`)을 둡니다. 아래쪽 어두운 그라데이션 위에 흰 글자로 "경기 영상 보기"와 명장면 한 줄. 표지는 세로 영상의 가운데를 잘라 씁니다. 누르면 바텀 시트에서 9:16 세로로 바로 재생하고, 아래 "카톡으로 영상 보내기"가 영상 파일을 공유합니다. 영상이 없는 경기에는 아무것도 보이지 않습니다.

## Do's and Don'ts

### Do:
- **Do** 스타일 수정은 `src/page.html`의 `<style id="impeccable">` 블록에 넣고 `node scripts/build-pages.mjs`로 세 팀에 반영합니다(OBP는 고정).
- **Do** 새 색이 필요하면 먼저 기존 변수(`--chip-on`, `--board`, `--amber`, `--win/--loss/--draw`)로 풀어 봅니다.
- **Do** 반경은 `--r-sm`(8) / `--r-md`(12) / `--r-lg`(16)만 씁니다.
- **Do** 숫자에는 `tabular-nums`, 움직임에는 `--ease-out`을 쓰고 `prefers-reduced-motion`을 존중합니다.
- **Do** 누를 수 있는 것은 최소 32px, 키보드로 누를 수 있게(`role`, `tabindex`).
- **Do** 라이트와 다크 둘 다 확인합니다.

### Don't:
- **Don't** 굵기 900을 다시 쓰지 않습니다(800/700/600까지).
- **Don't** 카드 왼쪽 굵은 색 줄, 알약 테두리 링크, 배너 장식 빛을 다시 넣지 않습니다(v68에서 뺀 것).
- **Don't** 밝은 바탕 위 글자에 호박색을 쓰지 않습니다.
- **Don't** 다크 모드 카드에 그림자를 넣지 않습니다.
- **Don't** 한 팀만 색·글꼴을 바꾸지 않습니다.
- **Don't** Noto Sans KR 웹폰트를 다시 불러오지 않습니다(v69에서 제거, 대체용 이름만 남김).
