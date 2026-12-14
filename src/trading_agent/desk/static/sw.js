// Trading desk service worker: keeps the page shell for a fast start. Live data (/api/) is never cached.
const SHELL = "desk-shell-v1";
const FILES = ["/", "/static/desk.css", "/static/desk.js", "/static/lightweight-charts.js",
               "/static/icon-192.png", "/manifest.webmanifest"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(SHELL).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== SHELL).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== self.location.origin || url.pathname.startsWith("/api/")) return;
  // network first, so a new version shows at once; the cached copy only when offline
  e.respondWith(fetch(e.request).then((r) => {
    if (r.ok) { const copy = r.clone(); caches.open(SHELL).then((c) => c.put(url.pathname === "/" ? "/" : e.request, copy)); }
    return r;
  }).catch(() => caches.match(url.pathname === "/" ? "/" : e.request)));
});
