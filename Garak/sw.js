// 홈 화면 설치용 서비스워커 (v71)
// 페이지는 항상 인터넷에서 새로 받고, 인터넷이 안 될 때만 마지막으로 받은 페이지를 보여 줘요.
// 시트·Apps Script 같은 다른 주소 요청은 건드리지 않아요.
const CACHE = 'team-page-v1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if(req.method !== 'GET') return;
  const url = new URL(req.url);
  if(url.origin !== self.location.origin) return;
  const isPage = req.mode === 'navigate';
  if(!isPage && url.search) return;
  const key = url.origin + url.pathname;
  e.respondWith(
    fetch(req).then(res => {
      if(res && res.ok && res.type === 'basic'){ const copy = res.clone(); caches.open(CACHE).then(c => c.put(key, copy)); }
      return res;
    }).catch(() => caches.match(key).then(r => r || (isPage ? caches.match(self.registration.scope) : undefined)).then(r => r || Response.error()))
  );
});
