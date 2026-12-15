/* GermanBoost service worker — offline caching */
const CACHE = "germanboost-v10";
const SHELL = "./";
const ASSETS = [
  SHELL,
  "./css/styles.css",
  "./js/data.js",
  "./js/course.js",
  "./js/app.js",
  "./manifest.json",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/maskable-512.png",
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(ASSETS.map((u) => new Request(u, { cache: "reload" }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Only store plain, same-origin, non-redirected 200s. A redirected response must
// never be served for a navigation (Chrome shows an error page instead), which is
// what happened when "/index.html" (redirected to "/" by the host) was cached.
function cacheable(resp) {
  return resp && resp.status === 200 && resp.type === "basic" && !resp.redirected;
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // analytics, ads, fonts: straight to network

  // Page loads (incl. "/index.html", "/?source=pwa", the installed app's start URL):
  // network-first so updates ship immediately; fall back to the cached shell offline.
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then((resp) => {
          if (cacheable(resp) && url.pathname === "/") {
            const copy = resp.clone();
            caches.open(CACHE).then((c) => c.put(SHELL, copy));
          }
          if (resp.redirected) {
            // Re-wrap so the browser accepts it for a navigation.
            return resp.blob().then((b) => new Response(b, { status: resp.status, statusText: resp.statusText, headers: resp.headers }));
          }
          return resp;
        })
        .catch(() => caches.match(SHELL))
    );
    return;
  }

  // Static assets: cache-first, with a network fallback that also fills the cache.
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((cached) => {
      if (cached) return cached;
      return fetch(req).then((resp) => {
        if (cacheable(resp)) {
          const copy = resp.clone();
          caches.open(CACHE).then((c) => c.put(req, copy));
        }
        return resp;
      });
    })
  );
});
