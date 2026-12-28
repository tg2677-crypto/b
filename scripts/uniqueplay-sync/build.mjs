// 유니크플레이에서 읽은 경기 글(extract.js 결과) → 팀 시트에 넣을 줄로 바꿔요. (카리스·가락불스)
// 실행: node scripts/uniqueplay-sync/build.mjs charis 2027-02-13 game.txt "상대팀 이름"   (연도는 화면에 없어서 날짜를 같이 줘요)
// 값이 서로 안 맞으면 아무것도 내놓지 않고 이유를 알려요. 시즌 기록은 보관본(<팀폴더>/seasons)과 합쳐서 새로 계산해요.
import { readFileSync, existsSync } from 'node:fs';

const TEAMS = { charis: '카리스', Garak: '가락불스' }, ERA_INN = 7;   // 팀 폴더: 유니크플레이와 시트에 적힌 우리 팀 이름
const num = v => parseFloat(v) || 0;
const r3 = x => x.toFixed(3), r2 = x => x.toFixed(2);
const outsOf = ip => { const [a, b] = String(ip).split('.'); return num(a) * 3 + num(b); };   // 3.1 = 3⅓이닝
const ipOf = o => Math.floor(o / 3) + (o % 3 ? '.' + o % 3 : '');
const sum = (a, f) => a.reduce((t, x) => t + f(x), 0);
const clean = s => String(s ?? '').replace(/\u200B/g, '');

// 타석 결과 한 칸("볼넷,도루,좌안")을 낱말별로 세요
const NOT_PA = /^(도루자?|주자아웃|대타|대주자|대수비|견제사|폭투|보크|포일|런다운|주루사|패스트볼)$/;
export function kind(t) {
  if (NOT_PA.test(t)) return '';
  if (/^고의?4구$|^볼넷$/.test(t)) return 'bb';
  if (t === '사구') return 'hbp';
  if (/^(삼진|낫아웃)/.test(t)) return 'so';
  if (/희플$/.test(t)) return 'sf';
  if (/희(번|땅|실)?$/.test(t)) return 'sh';
  if (/홈$/.test(t)) return 'hr';
  if (/[가-힣]3$/.test(t)) return 'b3';
  if (/[가-힣]2$/.test(t)) return 'b2';
  if (/안$/.test(t)) return 'b1';
  return 'out';   // 땅볼·뜬공·실책·야수선택 등
}
const HIT = ['b1', 'b2', 'b3', 'hr'];
const kinds = cells => cells.flatMap(c => clean(c).split(',')).map(kind).filter(Boolean);
const cnt = (ks, ...k) => ks.filter(x => k.includes(x)).length;

// extract.js가 내놓은 줄 글을 읽어요
export function parse(text) {
  const g = { inn: [], extra: {}, teams: {} }, cells = s => Object.fromEntries((s || '').split(';').filter(Boolean).map(c => { const i = c.indexOf(':'); return [c.slice(0, i), c.slice(i + 1)]; }));
  const T = t => g.teams[t] ??= { bat: [], sum: [], pit: [] };
  for (const l of text.split('\n').map(l => l.trim()).filter(Boolean)) {
    const [k, ...a] = l.split('|');
    if (k === 'G') [g.id, g.when, g.league, g.place] = a;
    else if (k === 'X') [g.extra['2루타'], g.extra['3루타'], g.extra['홈런']] = a;
    else if (k === 'I') g.inn.push({ team: a[0], o: { ...cells(a[1]), R: a[2], H: a[3], E: a[4], B: a[5] } });
    else if (k === 'B') T(a[0]).bat.push({ order: a[1], pos: a[2], name: a[3], n: a[4].split(','), pa: cells(a[5]) });
    else if (k === 'S') T(a[0]).sum = a[1].split(',');
    else if (k === 'P') T(a[0]).pit.push({ name: a[1], res: a[2], n: a[3].split(',') });
    else throw new Error('모르는 줄: ' + l);
  }
  return g;
}

// 화면에 적힌 합계끼리 맞는지 (한 칸이라도 잘못 읽으면 걸려요)
export function check(g, US) {
  const bad = [], eq = (what, a, b) => { if (num(a) !== num(b)) bad.push(`${what}: ${a} ≠ ${b}`); };
  if (g.inn?.length !== 2 || !g.inn.some(i => i.team === US) || g.inn.some(i => !g.teams[i.team])) return [`이닝 점수표에서 ${US}와 상대팀을 찾지 못함`];
  const ks = {};
  for (const { team, o } of g.inn) {
    const T = g.teams[team], P = g.teams[g.inn.find(i => i.team !== team).team];
    ks[team] = T.bat.flatMap(b => kinds(Object.values(b.pa)));
    ['타수', '안타', '타점', '도루', '득점'].forEach((k, i) => eq(`${team} ${k} 합계`, sum(T.bat, b => num(b.n[i])), T.sum[i]));
    eq(`${team} 이닝 점수 합`, sum(Object.entries(o).filter(([k]) => /^\d+$/.test(k)), ([, v]) => num(v)), o.R);
    eq(`${team} 득점`, T.sum[4], o.R); eq(`${team} 안타`, T.sum[1], o.H);
    eq(`${team} 볼넷`, cnt(ks[team], 'bb'), o.B);
    eq(`${team} 상대 투수 실점`, sum(P.pit, p => num(p.n[2])), o.R);
    eq(`${team} 상대 투수 피안타`, sum(P.pit, p => num(p.n[1])), o.H);
    eq(`${team} 상대 투수 4사구`, sum(P.pit, p => num(p.n[4])), cnt(ks[team], 'bb', 'hbp'));
    eq(`${team} 상대 투수 삼진`, sum(P.pit, p => num(p.n[5])), cnt(ks[team], 'so'));
    for (const b of T.bat) {
      const k = kinds(Object.values(b.pa));
      if (!b.order || !b.pos || !b.name) bad.push(`${team} 타자 줄을 잘못 읽음: ${JSON.stringify(b)}`);
      eq(`${team} ${b.name} 타석기록 안타`, cnt(k, ...HIT), b.n[1]);
      eq(`${team} ${b.name} 타석기록 타수`, cnt(k, ...HIT, 'out', 'so'), b.n[0]);
    }
  }
  [['2루타', 'b2'], ['3루타', 'b3'], ['홈런', 'hr']].forEach(([n, k]) => eq(`${n} 요약`, cnt(Object.values(ks).flat(), k), g.extra[n]));
  return bad;
}

export function toRows(date, g, US) {
  const [a, b] = g.inn, us = a.team === US ? a : b, op = us === a ? b : a, side = us === a ? '선공' : '후공';
  const box = [], pit = [], pa = [], inn = [];
  for (const i of [us, op]) {
    const T = g.teams[i.team], tot = [0, 0];
    for (const p of T.bat) {
      const k = kinds(Object.values(p.pa)), bb = cnt(k, 'bb'), hbp = cnt(k, 'hbp');
      tot[0] += bb; tot[1] += hbp;
      const pos = p.pos === '미정' && Object.values(p.pa).some(v => /대타/.test(v)) ? '대타' : p.pos;
      box.push([date, op.team, i.team, '타자', p.order, pos, p.name, ...p.n, bb, hbp]);
      for (const [inning, v] of Object.entries(p.pa)) pa.push([date, op.team, i.team, p.order, p.name, inning, '\u200B' + v]);
    }
    box.push([date, op.team, i.team, '합계', '', '', '', ...T.sum, ...tot]);
    for (const p of T.pit) pit.push([date, op.team, i.team, p.name, p.res, ...p.n]);
    inn.push([date, op.team, side, i.team, ...[1, 2, 3, 4, 5, 6, 7].map(n => i.o[n] ?? ''), i.o.R, i.o.H, i.o.E, i.o.B]);
  }
  const A = num(us.o.R), B = num(op.o.R);
  return {
    schedule: { 날짜: date, 시간: g.when.split('/')[1].trim(), 상대팀: op.team, 장소: g.place, 선후공: side, 결과: A > B ? '승' : A < B ? '패' : '무', 점수: `\u200B${A}:${B}` },
    tabs: { 박스스코어: box, 박스_투수: pit, 이닝스코어: inn, 타석기록: pa }
  };
}

const HEAD = {
  박스스코어: ['날짜', '상대팀', '팀', '구분', '순서', '포지션', '이름', '타수', '안타', '타점', '도루', '득점', '볼넷', '사구'],
  박스_투수: ['날짜', '상대팀', '팀', '이름', '결과', '이닝', '피안타', '실점', '자책', '4사구', '삼진'],
  이닝스코어: ['날짜', '상대팀', '선후공', '팀', '1회', '2회', '3회', '4회', '5회', '6회', '7회', 'R', 'H', 'E', 'B'],
  타석기록: ['날짜', '상대팀', '팀', '순서', '이름', '이닝', '결과']
};
const KEY = { 박스스코어: 'boxBat', 박스_투수: 'boxPit', 이닝스코어: 'innings', 타석기록: 'pa' };
const objs = (head, rows) => rows.map(r => Object.fromEntries(head.map((h, i) => [h, clean(r[i])])));

// 상대 타자의 사구·홈런이 몇 회에 나왔는지로 우리 투수에게 나눠요 (한 회에 투수가 바뀌었으면 먼저 던진 투수부터)
function share(pitchers, oppPa) {
  let o = 0;
  const ps = pitchers.map(p => { const from = o; o += outsOf(p['이닝']); return { name: p['이름'], left: num(p['4사구']), from: Math.floor(from / 3) + 1, to: Math.max(Math.floor(from / 3) + 1, Math.ceil(o / 3)), hbp: 0, hr: 0 }; });
  for (const r of oppPa) for (const k of kinds([r['결과']])) if (k === 'hbp' || k === 'hr') {
    const n = num(r['이닝']), c = ps.filter(p => n >= p.from && n <= p.to), p = c.find(p => k === 'hr' || p.left > p.hbp) || c[0] || ps.at(-1);
    if (p) p[k]++;
  }
  return ps;
}

// 그 해 우리 팀 경기 전체로 시즌 기록을 다시 계산해요
export function season(T, US, status = {}) {
  const key = r => r['날짜'] + '|' + r['상대팀'];
  const games = [...new Set(T['이닝스코어'].map(key))], n = games.length, bat = {}, pit = {};
  const team = { w: 0, l: 0, d: 0, rf: 0, ra: 0 };
  for (const g of games) {
    const of = t => T[t].filter(r => key(r) === g), ours = r => r['팀'] === US;
    const A = num(of('이닝스코어').find(ours)?.R), B = num(of('이닝스코어').find(r => !ours(r))?.R);
    team.rf += A; team.ra += B; team[A > B ? 'w' : A < B ? 'l' : 'd']++;
    const seen = new Set();
    for (const r of of('박스스코어').filter(r => ours(r) && r['구분'] === '타자')) {
      const q = bat[r['이름']] ??= { g: 0, ab: 0, h: 0, rbi: 0, sb: 0, r: 0, bb: 0, hbp: 0, ks: [] };
      if (!seen.has(r['이름'])) { seen.add(r['이름']); q.g++; }
      for (const [k, c] of [['ab', '타수'], ['h', '안타'], ['rbi', '타점'], ['sb', '도루'], ['r', '득점'], ['bb', '볼넷'], ['hbp', '사구']]) q[k] += num(r[c]);
    }
    for (const r of of('타석기록').filter(ours)) if (bat[r['이름']]) bat[r['이름']].ks.push(...kinds([r['결과']]));
    const ps = of('박스_투수').filter(ours), extra = share(ps, of('타석기록').filter(r => !ours(r)));
    ps.forEach((r, i) => {
      const q = pit[r['이름']] ??= { g: 0, o: 0, w: 0, l: 0, sv: 0, hd: 0, so: 0, h: 0, hr: 0, r: 0, er: 0, bb: 0, hbp: 0 };
      q.g++; q.o += outsOf(r['이닝']); q.w += r['결과'] === '승'; q.l += r['결과'] === '패'; q.sv += r['결과'] === '세'; q.hd += r['결과'] === '홀';
      q.so += num(r['삼진']); q.h += num(r['피안타']); q.r += num(r['실점']); q.er += num(r['자책']);
      q.hr += extra[i].hr; q.hbp += extra[i].hbp; q.bb += num(r['4사구']) - extra[i].hbp;
    });
  }
  const batRows = Object.entries(bat).map(([name, q]) => {
    const [b2, b3, hr, so, sf, sh] = ['b2', 'b3', 'hr', 'so', 'sf', 'sh'].map(k => cnt(q.ks, k)), b1 = q.h - b2 - b3 - hr;
    const den = q.ab + q.bb + q.hbp + sf, obp = den ? (q.h + q.bb + q.hbp) / den : 0, slg = q.ab ? (b1 + 2 * b2 + 3 * b3 + 4 * hr) / q.ab : 0;
    return [name, status[name] || '현역', r3(q.ab ? q.h / q.ab : 0), n, q.g, den + sh, q.ab, q.h, b1, b2, b3, hr, q.rbi, q.r, q.sb, q.bb, so, r3(obp), r3(slg), r3(obp + slg)];
  }).sort((a, b) => b[5] - a[5] || b[7] - a[7]);
  const pitRows = Object.entries(pit).map(([name, q]) => {
    const ip = q.o / 3;
    return [name, ip ? r2(q.er * ERA_INN / ip) : '', n, q.g, ipOf(q.o), q.w, q.l, q.sv, q.hd, q.so, q.h, q.hr, q.r, q.bb, q.hbp, q.w + q.l ? r3(q.w / (q.w + q.l)) : 0, ip ? r2((q.h + q.bb) / ip) : ''];
  }).sort((a, b) => outsOf(b[4]) - outsOf(a[4]));
  const teamRows = [['경기', n], ['승', team.w], ['패', team.l], ['무', team.d], ['승점', team.w * 3 + team.d], ['승률', team.w + team.l ? r3(team.w / (team.w + team.l)) : '0'], ['득점', team.rf], ['실점', team.ra]];
  return { batRows, pitRows, teamRows };
}

if (process.argv[1]?.endsWith('build.mjs')) {
  const [dir, date, file, sheetOpp] = process.argv.slice(2), US = TEAMS[dir], fail = m => { console.error('중단: ' + m); process.exit(1); };
  if (!US || !/^\d{4}-\d\d-\d\d$/.test(date || '') || !file) fail('사용법: build.mjs charis|Garak YYYY-MM-DD game.txt [시트에 적힌 상대팀 이름] (한 번에 한 경기)');
  const g = parse(readFileSync(file, 'utf8'));
  if (g.when?.slice(0, 5) !== date.slice(5).replace('-', '.')) fail(`날짜가 다름: 화면 ${g.when}, 요청 ${date}`);
  const bad = check(g, US); if (bad.length) fail('값이 맞지 않음\n - ' + bad.join('\n - '));
  // 유니크플레이와 시트의 상대팀 이름이 다르면 시트 이름으로 통일 (페이지가 날짜+상대팀으로 일정과 기록을 이어요)
  if (sheetOpp) for (const i of g.inn) if (i.team !== US && i.team !== sheetOpp) { g.teams[sheetOpp] = g.teams[i.team]; i.team = sheetOpp; }
  const { schedule, tabs } = toRows(date, g, US), y = date.slice(0, 4);
  const read = y => existsSync(`${dir}/seasons/${y}.json`) ? JSON.parse(readFileSync(`${dir}/seasons/${y}.json`, 'utf8')) : null;
  const old = read(y), last = old || read(y - 1), all = {}, append = {};
  for (const t in HEAD) {
    const was = old?.[KEY[t]] ? objs(old[KEY[t]].head, old[KEY[t]].rows) : [];
    const has = was.some(r => r['날짜'] === date && r['상대팀'] === schedule.상대팀);
    all[t] = has ? was : [...was, ...objs(HEAD[t], tabs[t])];
    append[t] = has ? '이미 있음 (넣지 말 것)' : tabs[t];
  }
  const st = last?.seasonBat ? Object.fromEntries(objs(last.seasonBat.head, last.seasonBat.rows).map(r => [r['이름'], r['소속구분']])) : {};
  const S = season(all, US, st);
  // 지난 내용이 더 길었으면 남는 줄을 빈칸으로 덮어요
  const pad = (rows, w, min) => { while (rows.length < min) rows.push(Array(w).fill('')); return rows; };
  const out = {
    일정: schedule, 추가: append,
    '시즌_타자!A2': pad(S.batRows, 20, last?.seasonBat?.rows.length || 0),
    '시즌_투수!A2': pad(S.pitRows, 17, last?.seasonPit?.rows.length || 0),
    '팀기록(항목 이름에 맞춰)': S.teamRows
  };
  // 한 열에 글자와 숫자가 섞이면 페이지에서 빈칸이 될 수 있어서, 그 시트에 이미 있는 형식에 맞춰요
  // 카리스: 모두 글자 / 가락불스: 아래 열부터 숫자 (예전 자동 동기화가 숫자로 넣어 둠)
  const NUM_FROM = { 박스스코어: 7, 박스_투수: 6, 타석기록: 5, '시즌_타자!A2': 2, '시즌_투수!A2': 1, '팀기록(항목 이름에 맞춰)': 1 };
  const asCell = (tab, x, i) => {
    const isNum = dir === 'Garak' && i >= (NUM_FROM[tab] ?? 99) && !(tab === '시즌_투수!A2' && i === 4) && x !== '' && !isNaN(x);
    return isNum ? Number(x) : String(x);
  };
  const text = (tab, v) => JSON.stringify(Array.isArray(v) ? v.map(r => r.map((x, i) => asCell(tab, x, i))) : v);
  for (const [k, v] of Object.entries(out)) { console.log('## ' + k); if (k === '추가') for (const [t, r] of Object.entries(v)) console.log('# ' + t + '\n' + text(t, r)); else console.log(text(k, v)); }
}
