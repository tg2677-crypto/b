// 유니크플레이 리그 화면(https://unique-play.com/league/{id})의 "기록 → 팀 순위" 표를 읽어, 시트 "리그순위" 탭에 붙일 줄로 돌려줘요.
// 로그인된 브라우저에서 리그 화면을 연 상태로, 맨 아래 괄호 안의 리그(조) 이름·사이트 팀 이름·시트 팀 이름을 바꿔 실행해요. 로그인 정보는 읽지 않아요.
await (async (league, siteName, myName) => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const leaves = () => [...document.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim() && e.getClientRects().length).map(e => { const b = e.getBoundingClientRect(); return { e, t: e.textContent.trim(), x: b.x + b.width / 2, y: b.y + b.height / 2 }; });
  const until = async f => { for (let i = 0; i < 20; i++) { const v = f(leaves()); if (v) return v; await wait(500); } throw new Error('화면에서 순위표를 찾지 못했어요'); };
  const head = L => L.find(l => /^게임수/.test(l.t));
  if (!head(leaves())) (await until(L => L.find(l => l.t === '기록'))).e.click();
  const season = await until(L => head(L) && L.find(l => /^\d{4}시즌$/.test(l.t)));
  const cur = await until(L => L.find(l => Math.abs(l.y - season.y) < 10 && l.x > season.x + 50 && /[가-힣A-Za-z]/.test(l.t)));
  if (cur.t !== league) {
    cur.e.click();
    (await until(L => L.filter(l => l.t === league && l.y > cur.y + 5).at(-1))).e.click();
    await until(L => L.find(l => Math.abs(l.y - season.y) < 10 && l.t === league)); await wait(2000);
  }
  const L = leaves(), h = head(L), cols = L.filter(l => Math.abs(l.y - h.y) < 8 && l.x >= h.x - 5);
  const col = k => cols.find(c => c.t.replace(/\s*▼$/, '') === k).x, out = [];
  const today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
  for (const g of L.filter(l => Math.abs(l.x - h.x) < 15 && l.y > h.y + 10 && /^\d+$/.test(l.t)).sort((a, b) => a.y - b.y)) {
    const row = L.filter(l => Math.abs(l.y - g.y) < 12), left = row.filter(l => l.x < h.x - 20).sort((a, b) => a.x - b.x);
    if (left.length < 2 || !/^\d+$/.test(left[0].t)) break;   // 순위표 끝
    const v = k => row.find(l => Math.abs(l.x - col(k)) < 15).t, n = left.at(-1).t;
    out.push([today, season.t.slice(0, 4), league, left[0].t, n === siteName ? myName : n, v('게임수'), v('승'), v('패'), v('무'), v('승점')]);
  }
  const me = out.find(r => r[4] === myName);
  if (!me) throw new Error('순위표에 우리 팀이 없어요');
  for (const r of out) if (+r[5] !== +r[6] + +r[7] + +r[8]) throw new Error('경기 수가 맞지 않아요: ' + r.join(' '));
  return JSON.stringify(out);
})('토요 성곡', '카리스', '카리스')
