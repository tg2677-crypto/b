// 이번에 만들 경기의 대본을 폴더에 저장하고 목록을 GitHub Actions 출력 형식으로 알려 줘요 (videos.yml에서 사용)
//   TEAM=rattlers DATE=2026-03-15 node video/queue.mjs specs   그 경기만 (다시 만들기 포함)
//   node video/queue.mjs specs                                 아직 영상이 없는 새 경기 (한 번에 최대 3경기, 나머지는 다음 실행 때)
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync } from 'node:fs';

const out = process.argv[2], { TEAM, DATE } = process.env, run = (...a) => execFileSync('node', ['video/plan.mjs', ...a], { encoding: 'utf8' });
mkdirSync(out, { recursive: true });
if (TEAM && !JSON.parse(readFileSync('src/teams.json', 'utf8')).some(t => t.dir === TEAM)) throw new Error('모르는 팀: ' + TEAM);
if (TEAM && !/^\d{4}-\d{2}-\d{2}$/.test(DATE)) throw new Error('날짜는 2026-03-15처럼 적어 주세요');
const list = TEAM ? [{ team: TEAM, date: DATE }] : JSON.parse(run('--pending')), games = [];
let failed = 0;
for (const { team, date } of list) {
  if (games.length === 3) break;
  const id = `${team}_${date}`;
  try { console.error(run(team, date, `${out}/${id}.json`)); games.push(id); } catch (e) { failed++; console.error(`::warning::${id} 대본을 만들지 못함: ${e.message}`); }
}
console.log('games=' + JSON.stringify(games));
if (failed && !games.length) process.exit(1);
