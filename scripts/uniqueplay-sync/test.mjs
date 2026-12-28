// 이미 시트에 있던 2026-11-21 경기로 읽기·변환·검산을 점검해요 (node scripts/uniqueplay-sync/test.mjs)
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { parse, check, toRows } from './build.mjs';

const text = readFileSync(new URL('./sample-2026-11-21.txt', import.meta.url), 'utf8'), date = '2026-11-21', US = '카리스';
const old = JSON.parse(readFileSync(new URL('../../charis/seasons/2026.json', import.meta.url), 'utf8'));
const flat = rows => rows.map(r => r.map(v => String(v).replace(/\u200B/g, '')).join('|')).sort();
const g = parse(text);
assert.deepEqual(check(g, US), []);
const { schedule, tabs } = toRows(date, g, US);
assert.equal(schedule.결과, '승');
for (const [tab, key] of [['박스스코어', 'boxBat'], ['박스_투수', 'boxPit'], ['이닝스코어', 'innings'], ['타석기록', 'pa']])
  assert.deepEqual(flat(tabs[tab]), flat(old[key].rows.filter(r => r[0] === date)), tab);
assert.ok(check(parse(text.replace('이지환|5,3,', '이지환|5,2,')), US).length, '잘못 읽은 값을 잡아야 함');
// 가락불스 이름으로 바꿔도 똑같이 되는지
const g2 = parse(text.replaceAll('카리스', '가락불스'));
assert.deepEqual(check(g2, '가락불스'), []);
assert.equal(toRows(date, g2, '가락불스').tabs['박스스코어'][0][2], '가락불스');
console.log('유니크플레이 기록 변환 점검 통과');
