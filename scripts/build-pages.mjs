// 팀 페이지 만들기 (node scripts/build-pages.mjs)
// src/page.html(공통 코드) + src/teams/<폴더>.config.js(팀 설정) → <폴더>/index.html
// 기능·디자인은 src/page.html만 고치고 이 스크립트를 돌리면 세 팀에 똑같이 들어가요.
// 팀 이름·시트 ID·로고·날씨 위치·Apps Script 주소는 src/teams/<폴더>.config.js에서 고쳐요.
// --check: 파일을 쓰지 않고, 만들어 둔 페이지가 원본과 다르면 실패 (CI용)
// OBP(obp/)는 업데이트를 멈춘 팀이라 여기서 만들지 않아요.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const check = process.argv.includes('--check');
const teams = JSON.parse(readFileSync('src/teams.json', 'utf8'));
const page = readFileSync('src/page.html', 'utf8');
if (!page.includes('/*@@TEAM_CONFIG@@*/')) throw new Error('src/page.html에 /*@@TEAM_CONFIG@@*/ 자리가 없어요');

// 투수 등판 관리: 세 팀의 이름·시트 ID (같은 선수가 다른 팀에서 던진 기록도 합치려고 모든 페이지에 똑같이 넣어요)
const pitTeams = JSON.stringify(teams.map(t => ({ name: t.name, id: readFileSync(`src/teams/${t.dir}.config.js`, 'utf8').match(/SHEET_ID: '([^']*)'/)[1] })));

let stale = [];
for (const t of teams) {
  const config = readFileSync(`src/teams/${t.dir}.config.js`, 'utf8').replace(/\n$/, '');
  const html = page
    .replaceAll('{{TEAM_NAME}}', t.name)
    .replaceAll('{{DIR}}', t.dir)
    .replace('/*@@TEAM_CONFIG@@*/', () => config)
    .replace('/*@@PIT_TEAMS@@*/[]', () => pitTeams)
    .replace('<!DOCTYPE html>\n', '<!DOCTYPE html>\n<!-- 자동으로 만든 파일이에요. 직접 고치지 말고 src/page.html(공통)이나 src/teams/<폴더>.config.js(팀 설정)를 고친 뒤 node scripts/build-pages.mjs 를 실행하세요. -->\n');
  const out = `${t.dir}/index.html`;
  const old = existsSync(out) ? readFileSync(out, 'utf8') : '';
  if (old === html) continue;
  if (check) stale.push(out);
  else { writeFileSync(out, html); console.log(`만듦: ${out}`); }
}
if (check && stale.length) {
  console.error(`원본(src/)과 다른 페이지: ${stale.join(', ')}\n→ 페이지를 직접 고치지 말고 src/를 고친 뒤 node scripts/build-pages.mjs 를 실행하세요.`);
  process.exit(1);
}
console.log(check ? '페이지가 원본과 일치해요' : '완료');
