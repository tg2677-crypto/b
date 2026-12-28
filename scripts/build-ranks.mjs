// 리그 순위: <팀폴더>/ranks.json 을 만들어요. 일정 탭 맨 위 순위 한 줄과 기록 탭 순위표가 이 파일을 읽어요.
// GitHub Actions(.github/workflows/ranks.yml)가 3시간마다 실행해요.
// - 래틀러스: 나이스캐치 순위표 + 리그 전체 경기 결과로 날짜별 순위를 다시 계산
// - 카리스·가락불스: 시트 "리그순위" 탭 (기록 가져오기 때 순위표를 그날 날짜로 덧붙임, README "리그 순위" 참고)
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { loadTab, parseDate } from './sheet.mjs';

const NICE = { rattlers: '64e27925-0159-4c86-a3f3-857cf74ae716' };   // 나이스캐치 팀 ID
const FROM = 2026;   // 이 연도부터 보여 줘요
const num = v => parseFloat(v) || 0;
const day = v => { const d = parseDate(v); return d ? `${d[0]}-${String(d[1]).padStart(2, '0')}-${String(d[2]).padStart(2, '0')}` : ''; };

// 끝난 경기 [{date, a, b, win}] (win = 이긴 팀, 무승부는 빈칸) 로 날짜마다 us의 순위를 계산 (승점이 같으면 공동 순위)
export function history(games, teams, us, pt) {
  const p = Object.fromEntries(teams.map(t => [t, 0])), out = [];
  for (const date of [...new Set(games.map(g => g.date))].sort()) {
    for (const g of games) if (g.date === date) {
      p[g.a] += !g.win ? pt.draw : g.win === g.a ? pt.win : pt.lose;
      p[g.b] += !g.win ? pt.draw : g.win === g.b ? pt.win : pt.lose;
    }
    out.push([date, 1 + teams.filter(t => p[t] > p[us]).length]);
  }
  return out;
}

// 점수가 아니라 사이트가 정한 승리 팀으로 세요 (몰수 등으로 점수와 승패가 다른 경기가 있어요)
async function nice(team) {
  const get = async path => {
    const r = await fetch('http://www.nicecatch.kr' + path, { signal: AbortSignal.timeout(30000) });
    const j = await r.json(); if (!j.ok) throw new Error(`${path}: ${j.error || r.status}`); return j.data;
  };
  const now = new Date(Date.now() + 9 * 3600e3).getUTCFullYear(), out = [];
  for (const s of await get(`/api/team/${team}/all_leagues`)) {
    const year = num(String(s.beginDate).slice(0, 4));
    if (year < Math.max(FROM, now - 1)) continue;
    const pt = { win: 3, draw: 1, lose: 0, ...JSON.parse(s.rule || '{}').points };
    for (const l of s.leagues.filter(l => l.leagueType === 'P')) {   // P = 정규 리그 (T = 대회, 토너먼트)
      const rank = await get(`/api/game/rank/team/${s.seasonId}/${l.leagueId}`);
      const me = rank.find(r => r.teamId === team);
      if (!me || !me.count) continue;
      const games = (await get(`/api/league/league/${l.leagueId}/scheduleGame`))
        .filter(g => !g.isCancel && g.game && (g.game.winTeamId || g.game.gameDraw))
        .map(({ game: g }) => ({ date: new Date(Date.parse(g.startTime) + 9 * 3600e3).toISOString().slice(0, 10), a: g.visitTeamId, b: g.homeTeamId, win: g.gameDraw ? '' : g.winTeamId }));
      const ids = rank.map(r => r.teamId), known = games.filter(g => ids.includes(g.a) && ids.includes(g.b));
      let hist = history(known, ids, team, pt);
      // 다시 계산한 마지막 순위가 사이트 순위와 다르면(몰수·벌점 등) 흐름은 믿을 수 없으니 지금 순위만 써요
      if (!hist.length || hist.at(-1)[1] !== me.rank) { console.log(`${l.leagueName}: 계산한 순위(${hist.at(-1)?.[1]})와 사이트 순위(${me.rank})가 달라 순위 흐름은 뺌`); hist = hist.length ? [[hist.at(-1)[0], me.rank]] : []; }
      out.push({ year, name: l.leagueName.trim(), asof: hist.at(-1)?.[0] || '', hist, table: rank.map(r => ({ r: r.rank, t: r.teamName.trim(), g: r.count, w: r.win, l: r.lose, d: r.draw, p: r.point, ...(r.teamId === team && { us: 1 }) })) });
    }
  }
  return out;
}

export function fromRows(rows, us) {
  const by = {};
  for (const r of rows) {
    const date = day(r['날짜']); if (!date || !r['팀'] || !num(r['순위'])) continue;
    const L = by[r['연도'] + '|' + r['리그']] ??= { year: num(r['연도']), name: r['리그'], days: {} };
    (L.days[date] ??= []).push({ r: num(r['순위']), t: r['팀'], g: num(r['경기']), w: num(r['승']), l: num(r['패']), d: num(r['무']), p: num(r['승점']), ...(r['팀'] === us && { us: 1 }) });
  }
  return Object.values(by).map(({ year, name, days }) => {
    const ds = Object.keys(days).sort().filter(d => days[d].some(t => t.us));
    return ds.length && { year, name, asof: ds.at(-1), hist: ds.map(d => [d, days[d].find(t => t.us).r]), table: days[ds.at(-1)].sort((a, b) => a.r - b.r) };
  }).filter(Boolean);
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  let failed = 0;
  for (const { dir, name } of JSON.parse(readFileSync('src/teams.json', 'utf8'))) {
    const file = `${dir}/ranks.json`;
    try {
      let got;
      if (NICE[dir]) got = await nice(NICE[dir]);
      else { const rows = await loadTab(readFileSync(`src/teams/${dir}.config.js`, 'utf8').match(/SHEET_ID: '([^']+)'/)[1], '리그순위'); got = rows.length && '순위' in rows[0] && '리그' in rows[0] ? fromRows(rows, name) : []; }
      // 이번에 못 읽은 리그(지난 시즌 등)는 예전 것을 그대로 둬요
      const old = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')).leagues : [], key = l => l.year + '|' + l.name, have = new Set(got.map(key));
      const leagues = [...old.filter(l => !have.has(key(l))), ...got].sort((a, b) => b.year - a.year || b.asof.localeCompare(a.asof));
      if (!leagues.length) { console.log(`${dir}: 순위 자료 없음`); continue; }
      const txt = JSON.stringify({ leagues }) + '\n';
      if (existsSync(file) && readFileSync(file, 'utf8') === txt) { console.log(`${dir}: 변경 없음`); continue; }
      writeFileSync(file, txt);
      console.log(`${dir}: 저장 - ${leagues.map(l => `${l.year} ${l.name} ${l.table.find(t => t.us).r}위/${l.table.length}팀`).join(', ')}`);
    } catch (e) { failed++; console.log(`${dir}: 실패 - ${e.message}`); }   // 실패하면 예전 파일 유지
  }
  if (failed) process.exit(1);
}
