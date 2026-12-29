// 경기 영상 대본 만들기: 시즌 기록(<팀폴더>/seasons/<연도>.json)에서 명장면을 골라 spec JSON으로 저장해요.
//   node video/plan.mjs <팀폴더> <YYYY-MM-DD> <출력.json> [시험용 명단·일정.json]
//   node video/plan.mjs --pending            아직 영상이 없는 새 경기 목록 (JSON 한 줄)
// 이닝·주자 상황은 페이지의 경기 다시보기와 같은 계산(src/page.html의 paParse·pbBuild)을 그대로 불러 써요.
import { readFileSync, writeFileSync, existsSync, readdirSync } from 'node:fs';

import { loadTab, parseDate } from '../scripts/sheet.mjs';

const START = '2026-12-27';   // 이 날짜부터의 경기는 자동으로 만들어요
const TEAMS = JSON.parse(readFileSync('src/teams.json', 'utf8'));
const N = v => parseFloat(v) || 0;
const iso = s => { const d = parseDate(s); return d ? `${d[0]}-${String(d[1]).padStart(2, '0')}-${String(d[2]).padStart(2, '0')}` : ''; };
const unpack = t => t ? t.rows.map(r => Object.fromEntries(t.head.map((h, i) => [h, r[i] ?? '']))) : [];
const season = (dir, y) => { const f = `${dir}/seasons/${y}.json`; if (!existsSync(f)) return null; const j = JSON.parse(readFileSync(f, 'utf8')); return Object.fromEntries(['boxBat', 'boxPit', 'innings', 'pa'].map(k => [k, unpack(j[k])])); };

function replay(team) {
  const src = readFileSync('src/page.html', 'utf8');
  const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); if (i < 0 || j < 0) throw new Error(`src/page.html에서 ${a} 를 찾지 못함 (다시보기 코드가 바뀌었는지 확인)`); return src.slice(i, j); };
  const code = cut('function paParse(', 'const SPRAY_XY') + cut('const PB_DIR', 'function pbOpen(');
  return data => new Function('CONFIG', 'N', 'keyOf', 'byDate', 'esc', 'fmtDate', code + ';return { pbBuild, paParse };')({ TEAM_NAME: team }, N, d => d, (k, key) => data[k].filter(r => iso(r['날짜']) === key), s => String(s ?? ''), d => d);
}
const ready = (d, date) => { const inn = d.innings.filter(r => iso(r['날짜']) === date); return inn.length >= 2 && inn.some(r => N(r.R)) && d.boxBat.some(r => iso(r['날짜']) === date) && d.pa.some(r => iso(r['날짜']) === date); };

function pending() {
  const out = [];
  for (const { dir } of TEAMS) {
    if (!existsSync(`${dir}/seasons`)) continue;
    const done = existsSync(`${dir}/videos/index.json`) ? JSON.parse(readFileSync(`${dir}/videos/index.json`, 'utf8')) : {};
    for (const f of readdirSync(`${dir}/seasons`).filter(f => /^\d{4}\.json$/.test(f))) {
      const d = season(dir, f.slice(0, 4));
      for (const date of new Set(d.innings.map(r => iso(r['날짜'])))) if (date >= START && !done[date] && ready(d, date)) out.push({ team: dir, date });
    }
  }
  return out;
}

const HIT = ['hr', 'ghr', 'h3', 'h2', 'h1'];
const KIND = { hr: '홈런', ghr: '그라운드 홈런', h3: '3루타', h2: '2루타', h1: '안타', sac: '희생플라이', k: '삼진', dp: '병살' };
export function build(dir, date, d, members, sched) {
  const team = TEAMS.find(t => t.dir === dir).name, { pbBuild } = replay(team)(d);
  const isUs = r => !r['팀'] || r['팀'] === team, on = k => d[k].filter(r => iso(r['날짜']) === date);
  const inn = on('innings'), usI = inn.find(isUs), thI = inn.find(r => !isUs(r)), opp = usI['상대팀'];
  // 선후공은 이닝스코어(원본 기록) 기준. 두 줄이 서로 다르면 우리 줄을 써요
  const P = pbBuild({ _d: date, 상대팀: opp, 선후공: usI['선후공'] || sched?.['선후공'] });
  if (!P) throw new Error('타석 기록이 없어 대본을 만들 수 없음');
  const us = N(usI.R), th = N(thI.R), away = P.away;
  const steps = P.steps, plays = [];
  steps.forEach((s, i) => { if (s.who && s.name && !s.ev && s.kind) { const b = steps[i - 1], k = s.kind === 'hr' && /그/.test(s.raw) ? 'ghr' : s.kind === 'out' && s.who === 'th' && /병/.test(s.raw) && b.outs < 2 && b.bases[0] ? 'dp' : s.kind; plays.push({ i, inn: s.inn, half: s.half, who: s.who, name: s.name, kind: k, dir: s.dir, runs: k === 'k' ? 0 : s.runs || 0, raw: s.raw, before: { bases: [...b.bases], outs: b.head ? 0 : Math.min(2, b.outs), score: { ...b.score } }, after: { bases: [...s.bases], outs: s.outs, score: k === 'k' ? { ...b.score } : { ...s.score } } }); } });
  // 끝내기: 말 공격으로 이긴 경기의 마지막 타석이 아웃 셋 전에 끝났고, 그 타석에서 역전 점수가 났을 때
  const L = plays.at(-1);
  if (L && !away && us > th && L.who === 'us' && L.half === '말' && L.after.outs < 3 && HIT.includes(L.kind)) {
    const need = us - th, prev = []; // 이 타석 전까지는 앞서면 안 되므로 (앞섰으면 경기가 끝났음) 마지막 타석 득점을 다시 맞춰요
    for (const p of plays.slice(0, -1).reverse()) { if (p.inn !== L.inn || p.who !== 'us') break; if (!['k', 'out', 'sac'].includes(p.kind) && !prev.includes(p.name)) prev.push(p.name); }
    const hr = /hr/.test(L.kind), ok = hr ? need <= 4 : need === 1;
    if (L.before.score.us <= th && L.runs >= need && ok) L.walkoff = true;          // 다시보기 계산과 이미 맞음
    else if (ok && prev.length >= need - 1) {                                       // 앞 타석에서 이미 앞선 것으로 계산됐으면 마지막 타석에 몰아줌
      L.walkoff = true; L.runs = need; L.before.score = { us: us - need, th }; L.after.score = { us, th };
      if (hr) { L.before.bases = [null, null, null]; prev.slice(0, need - 1).forEach((n, k) => { L.before.bases[k] = n; }); L.after.bases = [null, null, null]; }
    }
    if (L.walkoff) for (const p of plays) if (p !== L && p.inn === L.inn && p.who === 'us' && p.after.score.us > th) p.skip = true;
  }
  // 점수 매기기
  const rbi = {}; on('boxBat').filter(isUs).forEach(r => { rbi[r['이름']] = N(r['타점']); });
  for (const p of plays) {
    // 득점 수는 추정이라, 그 선수의 하루 타점보다 많으면 숫자를 쓰지 않아요
    if (p.who === 'us' && p.runs > (rbi[p.name] ?? 0) && !p.walkoff) {
      if (/hr/.test(p.kind)) { p.runs = Math.max(1, rbi[p.name] || 0); let k = p.runs - 1; p.before.bases = p.before.bases.map(b => b && k-- > 0 ? b : null); p.before.score = { ...p.after.score, us: p.after.score.us - p.runs }; }
      p.vague = true;
    }
    if (p.skip) { p.w = 0; continue; }
    const b = p.before.score, a = p.after.score, diff = b.us - b.th, late = p.inn / Math.max(1, ...plays.map(x => x.inn));
    if (p.who === 'us' && [...HIT, 'sac'].includes(p.kind)) {
      p.w = p.runs * 2 + { hr: 4.5, ghr: 4.5, h3: 2.5, h2: 1.5, h1: .5, sac: 0 }[p.kind];
      if (p.runs && diff <= 0 && a.us > a.th) p.w += 3; else if (p.runs && diff < 0 && a.us === a.th) p.w += 2;
      if (p.runs) p.w += late * 1.5 - Math.min(2, Math.abs(diff) * .2);
      if (p.walkoff) p.w += 20;
      p.turn = !!p.runs && !p.walkoff && diff < 0 && a.us > a.th ? '역전' : p.runs && diff < 0 && a.us === a.th ? '동점' : '';
    } else if (p.who === 'th' && p.kind === 'k') p.w = .8 + p.before.bases.filter(Boolean).length * .9 + (p.before.outs === 2 ? 1 : 0) + (Math.abs(diff) <= 3 ? .8 : 0) + late * .5;
    else if (p.kind === 'dp') p.w = 2 + p.before.bases.filter(Boolean).length * .9 + (Math.abs(diff) <= 3 ? .8 : 0) + late * .5;   // 호수비는 기록에 없어서 병살로 대신해요
    else p.w = 0;
  }
  // 1분에 맞게: 우리 공격 5, 수비(삼진·병살) 3까지. 한쪽이 모자라면 다른 쪽으로 채워요
  const by = (x, y) => y.w - x.w, bat = plays.filter(p => p.who === 'us' && p.w > 0).sort(by), ks = on('boxPit').some(isUs) ? plays.filter(p => p.who === 'th' && p.w).sort(by) : [];   // 투수 기록이 없으면 누가 던졌는지 몰라 수비 장면은 빼요
  const top = bat[0] && (bat[0].w > 2 || !ks[0]) ? bat[0] : ks[0], sec = p => p === top ? (p.who === 'th' ? 5 : 17) : ['k', 'dp'].includes(p.kind) ? 4.2 : p.runs ? 6.4 : 4.7;   // 대략의 길이(초), 정확한 값은 timeline.py
  const pick = [top].filter(Boolean), put = (list, max, ok = () => true) => { for (const p of list) if (pick.filter(q => list.includes(q)).length < max && !pick.includes(p) && ok(p) && [...pick, p].reduce((a, q) => a + sec(q), 0) <= 52) pick.push(p); };
  const fresh = p => pick.filter(q => q.name === p.name && q.who === p.who).length < 2;   // 한 선수는 두 번까지
  put(ks, 1); put(bat, 3, p => p.w > .9 && fresh(p)); put(ks, 2); put(bat, 5, fresh); put(ks, pick.length < 5 ? 5 : 3);
  pick.sort((x, y) => x.i - y.i);
  // 그날의 투수 (이닝 수로 교체 시점 추정)
  const pits = on('boxPit').filter(isUs), pitcher = i => { let acc = 0; for (const r of pits) { const [a, b] = String(r['이닝'] || '').split('.'); const v = N(a) + N(b) / 3; if (i - 1 < acc + v - 1e-6) return r['이름']; acc += v; } return pits.at(-1)?.['이름']; };
  // 오늘의 선수
  const rows = on('boxBat').filter(r => isUs(r) && r['구분'] !== '합계' && r['이름']);
  const hrs = n => plays.filter(p => p.who === 'us' && p.name === n && /hr/.test(p.kind)).length;
  const val = r => N(r['안타']) * 1.2 + N(r['타점']) * 1.4 + N(r['득점']) + hrs(r['이름']) * 2 + (N(r['볼넷']) + N(r['사구'])) * .5 + N(r['도루']) * .25 - N(r['타수']) * .15;
  const best = [...rows].sort((a, b) => val(b) - val(a))[0];
  const POS = { 투수: '투수', 포수: '포수', '1루': '1루수', '2루': '2루수', '3루': '3루수', 유격: '유격수', 좌익: '좌익수', 중견: '중견수', 우익: '우익수', 지명: '지명타자' };
  const line = [['타수', N(best['타수'])], ['안타', N(best['안타'])], ...(hrs(best['이름']) ? [['홈런', hrs(best['이름'])]] : []), ['타점', N(best['타점'])], ['득점', N(best['득점'])], ...(!hrs(best['이름']) ? [['도루', N(best['도루'])]] : [])];
  let star = { name: best['이름'], pos: POS[best['포지션']] || '', line };
  if (val(best) <= 1 && pits.length) { const p = [...pits].sort((a, b) => N(b['삼진']) - N(a['삼진']))[0]; star = { name: p['이름'], pos: '투수', line: [['이닝', p['이닝']], ['삼진', N(p['삼진'])], ['자책', N(p['자책'])]], pit: true }; }
  const def = {}; rows.forEach(r => { const k = { 포수: 'C', '1루': '1B', '2루': '2B', '3루': '3B', 유격: 'SS', 좌익: 'LF', 중견: 'CF', 우익: 'RF' }[r['포지션']]; if (k && !def[k]) def[k] = r['이름']; });
  const M = Object.fromEntries(members.map(m => [m['이름'], m]));
  const rat = globalThis.__rat || (globalThis.__rat = JSON.parse(readFileSync('video/looks.json', 'utf8')));
  const person = n => { const m = M[n] || {}, t = m['투타'] || ''; return { name: n, num: String(m['번호'] ?? ''), throws: /좌투/.test(t) ? 'L' : 'R', bats: /좌타/.test(t) ? 'L' : 'R', look: rat[n] || n }; };
  const people = {}, need = new Set([star.name, ...Object.values(def), ...pick.flatMap(p => p.who === 'us' ? [p.name, ...p.before.bases.filter(Boolean), ...p.after.bases.filter(Boolean)] : [pitcher(p.inn)])].filter(Boolean));
  const bench = rows.map(r => r['이름']); bench.forEach(n => need.add(n));
  need.forEach(n => { people[n] = person(n); });
  const scenes = pick.map(p => {
    const how = p.walkoff ? '끝내기 ' : p.turn ? p.turn + ' ' : '';
    const full = /hr/.test(p.kind) ? (p.runs === 4 ? '만루홈런' : (p.runs > 1 && !p.walkoff ? p.runs + '점 ' : '') + KIND[p.kind])
      : (p.runs && p.kind !== 'sac' && !how && !p.vague ? (p.runs > 1 ? p.runs + '타점 ' : '적시 ') : '') + KIND[p.kind];
    if (p.who === 'th') { const pit = pitcher(p.inn), crisis = p.kind === 'k' && p.before.outs === 2 && (p.before.bases[1] || p.before.bases[2]);
      return { kind: p.kind, dir: p.dir || 'SS', name: p.kind === 'dp' ? def[p.dir] || pit : pit, pit, half: 'th', inn: p.inn, side: p.half, runs: 0, top: p === top, before: p.before, after: p.after, title: (crisis ? '위기 탈출 ' : '') + KIND[p.kind] + '!', end: false }; }
    return { kind: p.kind, dir: p.dir || 'CF', name: p.name, half: 'us', inn: p.inn, side: p.half, runs: p.runs, top: p === top, before: p.before, after: p.after, title: how + full + '!', end: p.walkoff || false };
  });
  const lines = r => { const o = []; for (let i = 1; i <= 12; i++) { const v = String(r[i + '회'] ?? ''); if (v === '' && String((r === usI ? thI : usI)[i + '회'] ?? '') === '') break; o.push(v); } return o; };
  const res = us > th ? 'win' : us < th ? 'lose' : 'draw', [y, m, dd] = date.split('-').map(Number);
  const lead = (() => { let down = 0; for (const s of steps) if (s.score) down = Math.max(down, s.score.th - s.score.us); return down; })();
  return {
    team: dir, teamName: team, opp, date, dateText: `${y}년 ${m}월 ${dd}일`, league: String(sched?.['대회'] || '').replace(/^\d{4}\s*/, '').split('/')[0].trim(), place: sched?.['장소'] || '',
    away, us, th, usInn: lines(usI), thInn: lines(thI), res,
    headline: scenes.some(s => s.end) ? '끝내기 승리' : res === 'win' ? (lead >= 3 ? `${lead}점 차를 뒤집은 역전승` : '승리') : res === 'draw' ? '무승부' : '다음 경기에서 만나요',
    scenes, people, def, bench: [...new Set(bench)], best: star
  };
}

if (process.argv[1]?.endsWith('plan.mjs')) {
  const [dir, date, out, metaFile] = process.argv.slice(2);
  if (dir === '--pending') { console.log(JSON.stringify(pending())); process.exit(0); }
  const d = season(dir, date.slice(0, 4)); if (!d || !ready(d, date)) throw new Error(`${dir} ${date}: 이닝·타석 기록이 없음`);
  let members, schedule;
  if (metaFile) ({ members, schedule } = JSON.parse(readFileSync(metaFile, 'utf8')));
  else { const sheet = readFileSync(`src/teams/${dir}.config.js`, 'utf8').match(/SHEET_ID: '([^']+)'/)[1]; members = await loadTab(sheet, '팀원'); schedule = await loadTab(sheet, '일정'); }
  const spec = build(dir, date, d, members, schedule.find(s => iso(s['날짜']) === date));
  writeFileSync(out, JSON.stringify(spec, null, 1));
  console.log(`${spec.teamName} ${date} vs ${spec.opp} ${spec.us}:${spec.th} ${spec.headline}`); spec.scenes.forEach(s => console.log(`  ${s.inn}회${s.side} ${s.name} ${s.title} ${s.runs}점 [${s.before.bases.map(b => b || '-').join(',')}] ${s.before.outs}아웃 ${s.before.score.us}:${s.before.score.th} → ${s.after.score.us}:${s.after.score.th}${s.top ? ' ★' : ''}`)); console.log('  오늘의 선수', spec.best.name, spec.best.line.map(x => x.join(' ')).join(', '));
}
