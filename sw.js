// Network first, so every update shows up on the next open; on a weak signal the saved copy opens after a few seconds. Only the app's own files are cached
// (never Supabase data or photos), and old caches are deleted when a new version arrives.
const CACHE = 'fitkada-v33';
const CORE = ['./', 'index.html', 'phone.html', 'supabase.js', 'manifest.webmanifest', 'icon.svg', 'icon-192.png', 'apple-touch-icon.png', 'privacy.html', 'support.html',
  'fonts/inter-latin-400-normal.woff2', 'fonts/inter-latin-500-normal.woff2', 'fonts/inter-latin-600-normal.woff2', 'fonts/inter-latin-700-normal.woff2', 'fonts/inter-latin-800-normal.woff2'];
const WAIT = 3000;
let weakUntil = 0; // after one slow answer, the rest of the page comes straight from the saved copy
self.addEventListener('install', e => {
  self.skipWaiting();
  // one missing file must not stop the rest from being saved
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(CORE.map(u => c.add(new Request(u, { cache: 'reload' })).catch(() => {})))));
});
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE && /^(form|fitkada)-/.test(k)).map(k => caches.delete(k)))).then(() => self.clients.claim())
));
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin || req.headers.has('range')) return;
  const saved = () => caches.open(CACHE).then(c => c.match(req, { ignoreSearch: req.mode === 'navigate' }));
  const net = fetch(req).then(r => {
    if (r.ok && r.status === 200 && r.type === 'basic') { const copy = r.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return r;
  });
  e.waitUntil(net.catch(() => {}));
  e.respondWith((async () => {
    const hit = await saved();
    try { return await (hit ? Promise.race([net, new Promise(ok => setTimeout(() => { weakUntil = Date.now() + 15000; ok(hit); }, Date.now() < weakUntil ? 150 : WAIT))]) : net); }
    catch (err) { return hit || (req.mode === 'navigate' && await caches.open(CACHE).then(c => c.match('index.html'))) || Response.error(); }
  })());
});
// workout reminders
self.addEventListener('push', e => {
  let d = {}; try { d = e.data.json(); } catch (err) {}
  e.waitUntil(self.registration.showNotification(d.title || 'Time to train', { body: d.body || '', icon: 'icon-192.png', tag: 'fitkada-train' }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil((async () => {
    const all = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    if (all.length) { try { await all[0].navigate('./#log'); } catch (err) {} return all[0].focus(); }
    return self.clients.openWindow('./#log');
  })());
});
