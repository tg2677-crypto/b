// 배포 전 자동 점검 (node scripts/check.mjs)
// 1) 각 팀 페이지·update.html·sw.js 자바스크립트 문법
// 2) manifest.webmanifest JSON 형식
// 3) 공통 코드를 쓰는 세 팀(카리스·가락불스·래틀러스)이 설정(CONFIG·머리말) 말고는 똑같은지
// 4) 루트 charis.html 등이 사본이라면 팀 폴더 index.html과 같은지 (지금은 이동 페이지라 건너뜀)
// OBP는 2026-12 기준 업데이트를 멈춘 팀이라 1·2·4번만 봐요.
import { readFileSync, existsSync } from 'node:fs';
import vm from 'node:vm';

const SHARED = ['charis', 'Garak', 'rattlers'];
const FROZEN = ['obp'];
const errors = [];
const fail = m => errors.push(m);

function scripts(html) {
  return [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
}
function syntax(file, code) {
  try { new vm.Script(code, { filename: file }); }
  catch (e) { fail(`${file}: 자바스크립트 문법 오류 - ${e.message}`); }
}
// 팀마다 달라도 되는 부분(머리말의 팀 이름·주소, CONFIG 블록)을 지운 나머지
function commonPart(html) {
  const lines = html.split('\n');
  const s = lines.findIndex(l => l.startsWith('const CONFIG = {'));
  const e = lines.findIndex((l, i) => i > s && l.startsWith('};'));
  if (s < 0 || e < 0) return null;
  return lines.filter((l, i) => !(i >= s && i <= e))
    .filter(l => !/^<meta (name|property)=|^<link rel="(manifest|icon|apple-touch-icon)"|^<title>/.test(l))
    .join('\n');
}

for (const t of [...SHARED, ...FROZEN]) {
  const f = `${t}/index.html`;
  if (!existsSync(f)) { fail(`${f} 없음`); continue; }
  const html = readFileSync(f, 'utf8');
  scripts(html).forEach((c, i) => syntax(`${f} <script #${i + 1}>`, c));
  if (!/const BUILD = '[^']+'/.test(html)) fail(`${f}: BUILD 버전 줄을 찾지 못함`);
  if (existsSync(`${t}/sw.js`)) syntax(`${t}/sw.js`, readFileSync(`${t}/sw.js`, 'utf8'));
  if (existsSync(`${t}/update.html`)) scripts(readFileSync(`${t}/update.html`, 'utf8')).forEach((c, i) => syntax(`${t}/update.html <script #${i + 1}>`, c));
  const mf = `${t}/manifest.webmanifest`;
  if (existsSync(mf)) { try { JSON.parse(readFileSync(mf, 'utf8')); } catch (e) { fail(`${mf}: JSON 형식 오류 - ${e.message}`); } }
  const root = `${t}.html`;
  if (existsSync(root)) {
    const r = readFileSync(root, 'utf8');
    if (r.length > 2000 && r !== html) fail(`${root}가 ${f}와 다름 (사본을 같이 고치거나 이동 페이지로 바꾸세요)`);
  }
}

const base = commonPart(readFileSync(`${SHARED[0]}/index.html`, 'utf8'));
for (const t of SHARED.slice(1)) {
  const other = commonPart(readFileSync(`${t}/index.html`, 'utf8'));
  if (base === null || other === null) { fail(`${t}: CONFIG 블록을 찾지 못함`); continue; }
  if (base !== other) {
    const a = base.split('\n'), b = other.split('\n');
    const i = a.findIndex((l, k) => l !== b[k]);
    fail(`${SHARED[0]}와 ${t}의 공통 코드가 다름 (설정 제외 ${i + 1}번째 줄 근처)\n  ${SHARED[0]}: ${(a[i] || '').slice(0, 120)}\n  ${t}: ${(b[i] || '').slice(0, 120)}`);
  }
}

// 4) 경기 영상: 샷 목록(timeline.py)에 있는 샷이 모두 render.py에 있는지
const shots = [...readFileSync('video/timeline.py', 'utf8').matchAll(/(?:add\(|\[\(|append\(\()'(\w+)'/g)].map(m => m[1]), draw = readFileSync('video/render.py', 'utf8');
if (shots.length < 10) fail('video/timeline.py: 샷 목록을 읽지 못함');
for (const n of new Set(shots)) if (!draw.includes(`def s_${n}(`)) fail(`video/render.py: ${n} 샷을 그리는 함수가 없음`);

if (errors.length) { console.error('점검 실패\n- ' + errors.join('\n- ')); process.exit(1); }
console.log(`점검 통과: ${SHARED.length + FROZEN.length}개 팀 문법·형식, ${SHARED.length}개 팀 공통 코드 일치`);
