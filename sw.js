// The cache namespace belongs only to this application's URL scope.
const PREFIX = 'cisey-4-7:' + self.registration.scope + ':';
const CACHE = PREFIX + 'v12-native-parity-074';
const ASSETS = ['./','index.html','style.css','app.mjs','model.mjs','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/maskable-512.png'];
const allowed = new Set(ASSETS.map(p => new URL(p,self.registration.scope).href));
self.addEventListener('install',e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS.map(p => new Request(new URL(p,self.registration.scope),{cache:'reload'})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate',e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch',e => {
  if (e.request.method !== 'GET' || !allowed.has(e.request.url)) return;
  e.respondWith(caches.open(CACHE).then(async c => (await c.match(e.request)) || fetch(e.request)));
});
