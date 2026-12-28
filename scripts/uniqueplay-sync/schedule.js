// 유니크플레이 팀 화면(https://unique-play.com/team/{id})에서 "일정/결과 → 게임일정"을 눌러 예정 경기를 읽어요.
// 로그인된 브라우저에서 그대로 실행해요. 한 줄 = 날짜|시간|상대팀|장소|선후공|대회
await (async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const seen = e => getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width;
  const find = t => [...document.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim() === t && seen(e)).at(-1);
  const us = document.querySelector('#common-page-container')?.innerText.trim().split('\n')[0].trim();
  for (const t of ['일정/결과', '게임일정']) { const e = find(t); if (!e) return '못 찾음: ' + t; e.click(); await sleep(3000); }
  const cards = () => [...new Set((document.body.innerText.match(/\d\d\/\d\d [일월화수목금토] \d\d:\d\d\n[\s\S]*?\n라인업 확인/g) || []))];
  for (let n = -1; cards().length > n;) {   // 아래로 내리며 더 불러와요
    n = cards().length;
    [...document.querySelectorAll('div')].filter(e => e.scrollHeight > e.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(e).overflowY)).forEach(e => { e.scrollTop = e.scrollHeight; });
    await sleep(2000);
  }
  const now = new Date(Date.now() + 9 * 3600e3), today = now.toISOString().slice(5, 10), y = now.getUTCFullYear();
  const out = cards().map(c => {
    const l = c.split('\n').map(s => s.trim()).filter(Boolean), [md, , hm] = l[0].split(' ');
    const [league, , place, , , , away, , home] = l.slice(1), d = md.replace('/', '-');
    if (away !== us && home !== us) return '확인 필요: ' + l.join(' / ');
    return [`${d >= today ? y : y + 1}-${d}`, hm, away === us ? home : away, place, away === us ? '선공' : '후공', league].join('|');
  });
  return [us + ' 예정 ' + out.length + '경기', ...out].join('\n');
})()
