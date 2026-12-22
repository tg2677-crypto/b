// 구글 시트 탭 읽기 (build-calendars.mjs · archive-seasons.mjs가 같이 써요)
export const clean = s => String(s ?? '').replace(/[\u200B-\u200D\u2060\uFEFF]/g, '').trim();
function cellText(c){
  if(!c) return '';
  if(c.f != null && c.f !== '') return String(c.f);
  if(c.v == null) return '';
  const m = String(c.v).match(/^Date\((\d+),(\d+),(\d+)/);
  if(m) return `${m[1]}-${String(+m[2] + 1).padStart(2, '0')}-${String(m[3]).padStart(2, '0')}`;
  return String(c.v);
}
export async function loadTab(sheet, tab){
  const url = `https://docs.google.com/spreadsheets/d/${sheet}/gviz/tq?tqx=out:json&headers=1&sheet=${encodeURIComponent(tab)}`;
  const txt = await (await fetch(url)).text();
  const j = JSON.parse(txt.slice(txt.indexOf('{'), txt.lastIndexOf('}') + 1));
  if(j.status !== 'ok') throw new Error('sheet error');
  let heads = j.table.cols.map(c => clean(c.label));
  let rows = j.table.rows.map(r => (r.c || []).map(c => clean(cellText(c))));
  if(heads.every(h => !h)){ heads = rows[0] || []; rows = rows.slice(1); }
  return rows.filter(r => r.some(Boolean)).map(r => Object.fromEntries(heads.map((h, i) => [h, r[i] || ''])));
}
export function parseDate(s){
  let m = String(s || '').match(/(\d{4})\D+(\d{1,2})\D+(\d{1,2})/);
  if(m) return [+m[1], +m[2], +m[3]];
  m = String(s || '').match(/(\d{1,2})\s*[\/.\-월]\s*(\d{1,2})/);
  if(m) return [new Date().getFullYear(), +m[1], +m[2]];
  return null;
}
