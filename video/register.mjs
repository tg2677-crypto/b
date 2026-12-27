// 완성한 영상을 <팀폴더>/videos/index.json 에 적어 페이지에 버튼이 보이게 해요:  node video/register.mjs 대본.json
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
const s = JSON.parse(readFileSync(process.argv[2], 'utf8')), f = `${s.team}/videos/index.json`;
const all = existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : {};
all[s.date] = { opp: s.opp, us: s.us, th: s.th, title: s.scenes.map(x => `${x.inn}회${x.side} ${x.name} ${x.title.replace('!', '')}`).join(' · '), v: Date.now() };
writeFileSync(f, JSON.stringify(Object.fromEntries(Object.entries(all).sort()), null, 1) + '\n');
