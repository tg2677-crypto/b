// 화면 점검 (node scripts/smoke.mjs) - Playwright 필요
// 각 팀 페이지를 시트 대신 샘플 데이터로 열고, 하단 탭을 모두 눌러 보며
// 자바스크립트 오류가 하나라도 나면 실패로 처리해요. 외부 인터넷 요청은 모두 막아요.
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const TEAMS = ['charis', 'Garak', 'rattlers', 'obp'];
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.ics': 'text/calendar' };

// 저장소 폴더를 /b/ 아래에 띄우고, 팀 페이지는 SHEET_ID를 비워 샘플 데이터로 보여 줘요
const server = http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/b\//, '');
  let f = path.join(process.cwd(), p.endsWith('/') || p === '' ? p + 'index.html' : p);
  if (!f.startsWith(process.cwd()) || !existsSync(f)) { res.writeHead(404); return res.end(); }
  let body = readFileSync(f);
  if (f.endsWith('index.html')) body = body.toString().replace(/SHEET_ID: '[^']*'/, "SHEET_ID: ''");
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
  res.end(body);
});
const { chromium } = createRequire(import.meta.url)('playwright');
await new Promise(r => server.listen(0, r));
const origin = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch();
const problems = [];
for (const t of TEAMS) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const errs = [];
  page.on('pageerror', e => errs.push(e.message));
  await page.route(u => !u.href.startsWith(origin), r => r.abort());
  await page.goto(`${origin}/b/${t}/`, { waitUntil: 'load' });
  await page.waitForTimeout(800);
  const tabs = await page.$$eval('button[data-act="tab"]', bs => bs.map(b => b.dataset.tab));
  if (!tabs.length) errs.push('하단 탭 버튼을 찾지 못함');
  for (const k of tabs) {
    await page.click(`button[data-act="tab"][data-tab="${k}"]`);
    await page.waitForTimeout(300);
  }
  // 3D 다시보기처럼 인터넷에서 받아오는 부분은 막혀서 생기는 오류라 빼요
  const real = errs.filter(m => !/Failed to fetch|NetworkError|dynamically imported module|ERR_FAILED/i.test(m));
  console.log(`${t}: 탭 ${tabs.length}개 (${tabs.join(', ')}) ${real.length ? '오류 ' + real.length + '건' : '정상'}`);
  real.forEach(m => problems.push(`${t}: ${m}`));
  await page.close();
}
await browser.close();
server.close();
if (problems.length) { console.error('화면 점검 실패\n- ' + problems.join('\n- ')); process.exit(1); }
