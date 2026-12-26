// Keeps a copy of the app on the phone so it opens without internet.
const NAME = 'ride-the-wave-08d24e8c8d', FILES = ["./", "cheatsheet.html", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "art.jpg", "fonts/fonts.css", "fonts/font1.woff2", "fonts/font2.woff2"];
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('ride-the-wave-') && k != NAME).map(k => caches.delete(k)))).then(() => self.clients.claim())));
// Pages come from the network when there is one, so updates arrive; everything falls back to the saved copy.
self.addEventListener('fetch', e => {
  if (e.request.method != 'GET' || new URL(e.request.url).origin != location.origin) return;
  const saved = () => caches.match(e.request, {ignoreSearch: true});
  e.respondWith(e.request.mode == 'navigate' ? fetch(e.request).then(r => r.ok ? r : saved().then(s => s || r)).catch(saved) : saved().then(r => r || fetch(e.request)));
});
