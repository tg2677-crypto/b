// 유니크플레이 박스스코어 화면(https://unique-play.com/game/{id}/boxscore)에서 보이는 글자를 읽어 줄 글로 돌려줘요.
// 로그인된 브라우저에서 그 화면을 연 상태로 이 파일 내용을 그대로 실행해요. 로그인 정보(토큰)는 읽지 않아요.
await (async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const shown = e => getComputedStyle(e).visibility !== 'hidden';
  // 화면의 글자와 위치: 표가 <table>이 아니라서 좌표로 줄·칸을 맞춰요
  const leaves = () => {
    const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) {
      const t = n.nodeValue.replace(/[\u200B\s]+/g, ' ').trim(), p = n.parentElement;
      if (!t || /SCRIPT|STYLE/.test(p.tagName) || !shown(p)) continue;
      const r = document.createRange(); r.selectNodeContents(n);
      const b = r.getBoundingClientRect();
      if (b.width) out.push({ x: b.x + b.width / 2, y: b.y + b.height / 2, t });
    }
    return out;
  };
  const rowsOf = (L, y0, y1) => {
    const rows = [];
    for (const l of L.filter(l => l.y > y0 + 5 && l.y < y1 - 5).sort((a, b) => a.y - b.y)) {
      const last = rows.at(-1);
      if (last && Math.abs(last.y - l.y) < 8) last.c.push(l); else rows.push({ y: l.y, c: [l] });
    }
    return rows.map(r => r.c.sort((a, b) => a.x - b.x));
  };
  // 제목 줄(이름 칸 뒤)의 x 좌표에 맞춰 한 줄을 {제목: 값}으로
  const byHead = (cells, head) => {
    const o = {}; let who = [];
    for (const c of cells) {
      const h = head.find(h => Math.abs(h.x - c.x) < 30);
      if (h) o[h.t] = c.t; else who.push(c.t);
    }
    return { who, o };
  };
  const tables = L => {
    const bh = L.find(l => l.t === '타자');
    // '투수'는 포지션 글자로도 나와서, 타자 표 '합계' 아래에 있는 것을 골라요
    const sum = L.filter(l => l.t === '합계').sort((a, b) => a.y - b.y);
    const pHead = L.find(l => l.t === '투수' && l.y > sum[0].y);
    const heads = y => L.filter(l => Math.abs(l.y - y) < 8 && !['타자', '투수'].includes(l.t));
    const HB = heads(bh.y), HP = heads(pHead.y);
    const bat = rowsOf(L, bh.y, sum[0].y).map(c => byHead(c, HB)).map(({ who, o }) => ({
      order: who[0], pos: who[1], name: who[2],
      n: ['타수', '안타', '타점', '도루', '득점'].map(k => o[k] ?? ''),
      pa: Object.fromEntries(Object.entries(o).filter(([k]) => /^\d+$/.test(k)).map(([k, v]) => [k, v.replace(/\s*,\s*/g, ',')]))
    }));
    const pit = rowsOf(L, pHead.y, sum[1].y).map(c => byHead(c, HP)).map(({ who, o }) => ({
      name: who[0], res: who.find(w => /^(승|패|세|홀)/.test(w))?.[0] || '',
      n: ['이닝', '피안타', '실점', '자책', '4사구', '삼진'].map(k => o[k] ?? '')
    }));
    const total = byHead(L.filter(l => Math.abs(l.y - sum[0].y) < 8), HB).o;
    return { bat, sum: ['타수', '안타', '타점', '도루', '득점'].map(k => total[k] ?? ''), pit };
  };

  let L = leaves();
  const R = L.find(l => l.t === 'R'), head = L.filter(l => Math.abs(l.y - R.y) < 8);
  const inn = rowsOf(L, R.y, R.y + 75).map(c => byHead(c, head)).map(({ who, o }) => ({ team: who[0], o }));
  const top = L.filter(l => l.y < R.y).sort((a, b) => a.y - b.y).map(l => l.t);
  const when = top.findIndex(t => /^\d\d\.\d\d \/ \d\d:\d\d$/.test(t));
  const extra = Object.fromEntries(['2루타', '3루타', '홈런'].map(k => {
    const lab = L.find(l => l.t === k && l.x < R.x - 300 && l.y > R.y + 100);
    const v = lab && L.filter(l => l.x > lab.x + 20 && /\(\d+회\)/.test(l.t)).sort((a, b) => Math.abs(a.y - lab.y) - Math.abs(b.y - lab.y))[0];
    return [k, v ? (v.t.match(/\(\d+회\)/g) || []).length : 0];
  }));
  const teams = {};
  for (const i of inn) {   // 팀 단추를 눌러 두 팀 표를 차례로 읽어요
    const tab = [...document.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim() === i.team && shown(e)).at(-1);
    tab.click(); await sleep(1500);
    teams[i.team] = tables(leaves());
  }
  // 줄마다 하나씩: G 경기, X 장타 요약, I 이닝 점수, B 타자, S 타자 합계, P 투수 (build.mjs가 읽어요)
  const line = (...a) => a.join('|');
  return [
    line('G', location.pathname.match(/\d+/)[0], top[when], top.slice(when + 1, when + 3).join(' '), top[when + 3]),
    line('X', extra['2루타'], extra['3루타'], extra['홈런']),
    ...inn.map(({ team, o }) => line('I', team, Object.entries(o).filter(([k]) => /^\d+$/.test(k)).map(([k, v]) => k + ':' + v).join(';'), o.R, o.H, o.E, o.B)),
    ...inn.flatMap(({ team }) => [
      ...teams[team].bat.map(b => line('B', team, b.order, b.pos, b.name, b.n, Object.entries(b.pa).map(([k, v]) => k + ':' + v).join(';'))),
      line('S', team, teams[team].sum),
      ...teams[team].pit.map(p => line('P', team, p.name, p.res, p.n))
    ])
  ].join('\n');
})()
