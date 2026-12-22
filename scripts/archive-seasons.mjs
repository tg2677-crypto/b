// 시즌별 기록 보관: 시트의 이번 시즌 기록을 <팀폴더>/seasons/<연도>.json 으로 저장해요.
// 새 시즌 기록이 시트를 덮어써도 지난 시즌 파일은 그대로 남고, 페이지가 이 파일로 지난 시즌을 보여 줘요.
// GitHub Actions(.github/workflows/calendars.yml)가 3시간마다 실행해요.
import { writeFileSync, readFileSync, existsSync, mkdirSync, readdirSync } from 'node:fs';
import { loadTab, parseDate } from './sheet.mjs';

// need: 이 제목이 모두 있어야 맞는 탭 (없는 탭을 부르면 구글이 첫 번째 탭을 대신 줘요)
const SEASON = { seasonBat: ['시즌_타자', ['이름', '타석']], seasonPit: ['시즌_투수', ['이름', 'ERA']], team: ['팀기록', ['항목', '값']] };
const DATED = { boxBat: ['박스스코어', ['날짜', '이름', '타수']], boxPit: ['박스_투수', ['날짜', '이름', '자책']], innings: ['이닝스코어', ['날짜', 'R']], pa: ['타석기록', ['날짜', '이름', '결과']] };

const num = v => parseFloat(v) || 0;
const pack = rows => { const head = [...new Set(rows.flatMap(r => Object.keys(r)))].filter(Boolean); return { head, rows: rows.map(r => head.map(h => r[h] ?? '')) }; };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const teamGames = t => { const i = t ? t.head.indexOf('팀게임') : -1; return i < 0 ? 0 : Math.max(0, ...t.rows.map(r => num(r[i]))); };
const gameDays = t => { const i = t ? t.head.indexOf('날짜') : -1; return i < 0 ? 0 : new Set(t.rows.map(r => r[i])).size; };
const yearOf = v => { const d = parseDate(v); return d ? String(d[0]) : ''; };

// 이번에 읽은 내용(tabs)과 보관해 둔 내용(old)을 합쳐요. 보관하면 안 되는 상황이면 이유를 돌려줘요.
export function merge(year, tabs, old, prev) {
  if (!tabs.seasonBat?.length) return { skip: '시즌 기록이 비어 있음' };
  const next = {};
  for (const [k, rows] of Object.entries(tabs)) if (rows?.length) next[k] = pack(rows);
  // 새해 첫 경기 점수만 먼저 적힌 때: 시즌 탭은 아직 작년 기록
  if (prev && same(prev.seasonBat, next.seasonBat)) return { skip: '시즌 기록이 아직 지난 시즌 것' };
  if (old) {
    // 경기 수가 크게 줄었으면 새 시즌 기록이 들어온 것이라 덮어쓰지 않아요
    if (teamGames(next.seasonBat) < teamGames(old.seasonBat) * .7) return { skip: '경기 수가 보관본보다 크게 적음' };
    for (const k of Object.keys(old)) if (k !== 'year' && (!next[k] || (k in DATED && gameDays(next[k]) < gameDays(old[k]) * .7))) next[k] = old[k];
  }
  return { data: { year, ...next } };
}

async function readTeam(sheet) {
  const get = async ([tab, need]) => { const rows = await loadTab(sheet, tab); return rows.length && need.every(h => h in rows[0]) ? rows : []; };
  const now = new Date(Date.now() + 9 * 3600e3).getUTCFullYear();   // 한국 시간 기준 연도
  const played = (await loadTab(sheet, '일정')).filter(g => /\d+\s*[:\-–]\s*\d+/.test(g['점수'] || '')).map(g => +yearOf(g['날짜'])).filter(y => y && y <= now);
  if (!played.length) return null;
  const year = String(Math.max(...played)), tabs = {};
  for (const k in SEASON) tabs[k] = (await get(SEASON[k])).filter(r => !r['연도'] || r['연도'].includes(year)).map(({ 연도, ...r }) => r);
  for (const k in DATED) {
    let prev = null;   // 날짜가 빈 줄은 바로 위 경기 것 (이닝스코어의 상대팀 줄)
    tabs[k] = (await get(DATED[k])).map(r => { if (!r['날짜'] && prev) return { ...r, 날짜: prev['날짜'], 상대팀: r['상대팀'] || prev['상대팀'] }; prev = r; return r; }).filter(r => yearOf(r['날짜']) === year);
  }
  return { year, tabs };
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  let failed = 0;
  for (const { dir } of JSON.parse(readFileSync('src/teams.json', 'utf8'))) {
    try {
      const sheet = readFileSync(`src/teams/${dir}.config.js`, 'utf8').match(/SHEET_ID: '([^']+)'/)[1];
      const got = await readTeam(sheet);
      if (!got) { console.log(`${dir}: 점수가 있는 경기가 없음`); continue; }
      const file = y => `${dir}/seasons/${y}.json`, read = y => existsSync(file(y)) ? JSON.parse(readFileSync(file(y), 'utf8')) : null;
      const old = read(got.year), res = merge(got.year, got.tabs, old, read(got.year - 1));
      if (res.skip) { console.log(`${dir} ${got.year}: 그대로 둠 (${res.skip})`); continue; }
      if (same(old, res.data)) { console.log(`${dir} ${got.year}: 변경 없음`); continue; }
      mkdirSync(`${dir}/seasons`, { recursive: true });
      writeFileSync(file(got.year), JSON.stringify(res.data) + '\n');
      writeFileSync(`${dir}/seasons/index.json`, JSON.stringify(readdirSync(`${dir}/seasons`).map(f => (f.match(/^(\d{4})\.json$/) || [])[1]).filter(Boolean).sort()) + '\n');
      console.log(`${dir} ${got.year}: 저장 - ${Object.entries(res.data).filter(([, t]) => t.rows).map(([k, t]) => `${k} ${t.rows.length}줄`).join(', ')}`);
    } catch (e) { failed++; console.log(`${dir}: 실패 - ${e.message}`); }   // 실패하면 보관본 유지
  }
  if (failed) process.exit(1);
}
