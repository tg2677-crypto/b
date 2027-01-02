/**
 * 팀 구글 캘린더 자동 반영 (카리스·가락불스·래틀러스 공용, 한 번만 설치)
 *
 * 하는 일: 30분마다 세 팀 시트의 "일정" 탭을 읽어 팀 전용 구글 캘린더에 반영해요.
 *          새 경기는 넣고, 바뀐 날짜·시간·장소·결과는 고치고, 시트에서 사라진 앞으로의 경기는 지워요.
 *          설명에 "팀 페이지: 주소"가 적힌 일정만 다뤄요. 캘린더에 손으로 넣은 다른 일정은 건드리지 않아요.
 *
 * 설치 (처음 한 번만, 캘린더 주인 계정으로):
 *   1. https://script.google.com/create 를 열고 이 파일 내용 전체를 붙여넣기 → 저장
 *   2. 위쪽 함수 선택에서 setupCalendarSync 선택 → ▶ 실행 → 권한 허용 (시트·캘린더 접근)
 *   3. 아래 실행 기록에 팀마다 "추가 · 수정 · 삭제" 개수가 나오면 끝
 *
 * 끄려면 removeCalendarSync 를 실행하세요.
 * 해가 바뀌어 새 캘린더를 만들면 CAL_TEAMS의 calendar와 CAL_FROM을 고치고,
 * 저장소 src/teams/<폴더>.config.js의 GCAL_ID도 같이 고쳐요.
 */
const CAL_FROM = '2027-01-01';   // 이 날짜부터의 경기만 캘린더에 넣어요
const CAL_PAGE = 'https://tg2677-crypto.github.io/b/';
const CAL_TEAMS = [
  { dir: 'charis', name: '카리스', sheet: '1dAe6YaJHM7gcgrobXn9Hzi-9ki4nqmmfSMf0aMYm2dc',
    calendar: '92f8ecbaae58f4940081e3da2f86789d5a823dfcab94c1505925fe72e385a509@group.calendar.google.com' },
  { dir: 'Garak', name: '가락불스', sheet: '1t5ckHfUYsqVeMXTZypEHrIyhc9yDUT4JYqF3wD9x594',
    calendar: '6b2440333cf41cae827ec5096c95f38505d0e2124c440490329f45782d449ec1@group.calendar.google.com' },
  { dir: 'rattlers', name: '래틀러스', sheet: '1_eHRVsDQxtLlhan0I7DW6hCH8jUqthxxUGM1_eVUpxg',
    calendar: 'cee0e2b108baeda2bbb814d422fb0d6d840e558b104fbf56e51926f096dc00bf@group.calendar.google.com' }
];

function setupCalendarSync() {
  removeCalendarSync();
  syncCalendars();
  ScriptApp.newTrigger('syncCalendars').timeBased().everyMinutes(30).create();
  console.log('30분마다 자동 반영을 켰어요');
}

function removeCalendarSync() {
  ScriptApp.getProjectTriggers()
    .filter(function (t) { return t.getHandlerFunction() === 'syncCalendars'; })
    .forEach(function (t) { ScriptApp.deleteTrigger(t); });
}

function syncCalendars() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  const errors = [];
  try {
    CAL_TEAMS.forEach(function (team) {
      try { console.log(team.name + ': ' + syncTeam_(team)); }
      catch (e) { errors.push(team.name + ': ' + e.message); }   // 한 팀이 실패해도 다른 팀은 계속
    });
  } finally { lock.releaseLock(); }
  if (errors.length) throw new Error(errors.join(' / '));   // 구글이 실패 메일을 보내 줘요
}

function syncTeam_(team) {
  const cal = CalendarApp.getCalendarById(team.calendar);
  if (!cal) throw new Error('캘린더를 찾지 못했어요');
  const games = readGames_(team), mark = '팀 페이지: ' + CAL_PAGE + team.dir + '/';
  const from = new Date(CAL_FROM + 'T00:00:00+09:00'), now = new Date();
  const events = cal.getEvents(from, new Date(from.getTime() + 2 * 366 * 86400e3))
    .filter(function (e) { return plain_(e.getDescription()).indexOf(plain_(mark)) >= 0; })
    .map(function (e) {
      return { e: e, day: kst_(e.isAllDayEvent() ? e.getAllDayStartDate() : e.getStartTime(), 'yyyy-MM-dd'), title: e.getTitle() };
    });
  const isOpp = function (ev, g) { return ev.title === g.head || ev.title.indexOf(g.head + ' (') === 0; };
  const take = function (test) {
    for (let i = 0; i < events.length; i++) if (test(events[i])) return events.splice(i, 1)[0];
    return null;
  };

  // 1) 날짜·상대가 같은 일정  2) 상대만 같은 앞으로의 일정(날짜가 바뀐 경기)  3) 나머지는 새로 추가
  games.forEach(function (g) { g.ev = take(function (ev) { return ev.day === g.day && ev.title === g.title; }); });
  games.forEach(function (g) { if (!g.ev) g.ev = take(function (ev) { return ev.day === g.day && isOpp(ev, g); }); });
  games.forEach(function (g) { if (!g.ev) g.ev = take(function (ev) { return isOpp(ev, g) && startOf_(ev.e) > now; }); });

  // 시트를 잘못 읽었을 때 한꺼번에 지우지 않도록 막아요
  const gone = events.filter(function (ev) { return startOf_(ev.e) > now; });
  if (gone.length > 3) throw new Error('사라진 경기가 ' + gone.length + '개라 멈췄어요. 시트 일정 탭을 확인해 주세요');

  let added = 0, changed = 0;
  games.forEach(function (g) {
    if (g.ev) { if (update_(g.ev.e, g)) changed++; }
    else { create_(cal, g); added++; }
  });
  gone.forEach(function (ev) { ev.e.deleteEvent(); });
  return '추가 ' + added + ' · 수정 ' + changed + ' · 삭제 ' + gone.length + ' (경기 ' + games.length + '개)';
}

function readGames_(team) {
  const sh = SpreadsheetApp.openById(team.sheet).getSheetByName('일정');
  if (!sh) throw new Error('일정 탭이 없어요');
  const rows = sh.getDataRange().getDisplayValues(), heads = rows.shift().map(clean_);
  if (heads.indexOf('날짜') < 0 || heads.indexOf('상대팀') < 0) throw new Error('일정 탭의 첫 줄에 날짜·상대팀 칸이 없어요');
  return rows.map(function (r) {
    const g = {};
    heads.forEach(function (h, i) { g[h] = clean_(r[i]); });
    const d = parseDay_(g['날짜']);
    if (!d || d < CAL_FROM) return null;
    const hm = (g['시간'] || '').match(/(\d{1,2})\s*[:시]\s*(\d{0,2})/), side = g['선후공'] || '';
    const head = '⚾ ' + team.name + ' vs ' + (g['상대팀'] || '상대팀');
    return {
      day: d, head: head,
      title: head + (g['결과'] ? ' (' + g['결과'] + (g['점수'] ? ' ' + g['점수'] : '') + ')' : ''),
      start: new Date(d + 'T' + (hm ? pad_(Math.min(23, +hm[1])) + ':' + pad_(Math.min(59, +(hm[2] || 0))) : '00:00') + ':00+09:00'),
      allDay: !hm, place: g['장소'] || '',
      desc: [g['리그'] ? '리그: ' + g['리그'] : '', side.indexOf('선') >= 0 ? '선공 (먼저 공격)' : side.indexOf('후') >= 0 ? '후공 (나중에 공격)' : '',
        '팀 페이지: ' + CAL_PAGE + team.dir + '/'].filter(Boolean).join('\n')
    };
  }).filter(Boolean);
}

function create_(cal, g) {
  const opt = { location: g.place, description: g.desc };
  const e = g.allDay ? cal.createAllDayEvent(g.title, g.start, opt) : cal.createEvent(g.title, g.start, endOf_(g), opt);
  remind_(e, g);
}

function update_(e, g) {
  let hit = false;
  const sameTime = e.isAllDayEvent() === g.allDay && (g.allDay
    ? kst_(e.getAllDayStartDate(), 'yyyy-MM-dd') === g.day
    : e.getStartTime().getTime() === g.start.getTime());
  if (!sameTime) { if (g.allDay) e.setAllDayDate(g.start); else e.setTime(g.start, endOf_(g)); remind_(e, g); hit = true; }
  if (e.getTitle() !== g.title) { e.setTitle(g.title); hit = true; }
  if (e.getLocation() !== g.place) { e.setLocation(g.place); hit = true; }
  if (plain_(e.getDescription()) !== plain_(g.desc)) { e.setDescription(g.desc); hit = true; }
  return hit;
}

// 알림: 하루 전과 2시간 전 (시간이 없는 경기는 전날 저녁 7시)
function remind_(e, g) {
  e.removeAllReminders();
  if (g.allDay) e.addPopupReminder(300);
  else { e.addPopupReminder(1440); e.addPopupReminder(120); }
}

function parseDay_(s) {
  let m = s.match(/(\d{4})\D+(\d{1,2})\D+(\d{1,2})/);
  if (m) return m[1] + '-' + pad_(m[2]) + '-' + pad_(m[3]);
  m = s.match(/(\d{1,2})\s*[\/.\-월]\s*(\d{1,2})/);
  return m ? kst_(new Date(), 'yyyy') + '-' + pad_(m[1]) + '-' + pad_(m[2]) : '';
}
function startOf_(e) { return e.isAllDayEvent() ? e.getAllDayStartDate() : e.getStartTime(); }
function endOf_(g) { return new Date(g.start.getTime() + 2 * 3600e3); }
function kst_(d, f) { return Utilities.formatDate(d, 'Asia/Seoul', f); }
function pad_(n) { return ('0' + n).slice(-2); }
function clean_(v) { return String(v == null ? '' : v).replace(/[\u200B-\u200D\u2060\uFEFF]/g, '').trim(); }
// 캘린더 화면에서 고치면 설명이 HTML로 바뀌기도 해서, 태그·줄바꿈을 빼고 비교해요
function plain_(s) { return String(s || '').replace(/<[^>]*>/g, '').replace(/\s+/g, ''); }
