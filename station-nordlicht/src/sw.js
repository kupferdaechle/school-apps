// Service Worker der Spielseite: Nach dem ersten Aufruf funktioniert die Seite
// auch ohne Netz. build.py setzt CACHE und ASSETS ein.
// Wichtig: Alles unter lehrkraft/ (und Cloudflare-Access-Pfade) wird NIE
// abgefangen oder gespeichert, das geht immer direkt ans Netz.
const CACHE = "__CACHE__";
const ASSETS = __ASSETS__;
const SCOPE = new URL(self.registration.scope);
const HOME = new URL("./", SCOPE).href;

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(ASSETS.map((a) => new Request(new URL(a, SCOPE), { cache: "reload" }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("nordlicht-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Sofort aus dem Speicher antworten, im Hintergrund aktualisieren.
function cacheFirst(e, key) {
  const fresh = fetch(e.request)
    .then((res) => {
      if (res.ok && res.type === "basic" && !res.redirected) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(key, copy));
      }
      return res;
    })
    .catch(() => undefined);
  e.respondWith(caches.match(key).then((hit) => hit || fresh.then((res) => res || Response.error())));
  e.waitUntil(fresh);
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== SCOPE.origin || !url.pathname.startsWith(SCOPE.pathname)) return;
  const rel = url.pathname.slice(SCOPE.pathname.length).toLowerCase();
  if (rel.startsWith("lehrkraft") || rel.startsWith("cdn-cgi")) return;

  // Nur die Startseite kommt aus dem Speicher. Jede andere Adresse geht ans
  // Netz, auch ein Tippfehler wie "lehrkräfte": Der bekommt dort die
  // Fehlerseite statt stillschweigend die Spielseite mit der Code-Abfrage.
  if (req.mode === "navigate") {
    if (rel === "" || rel === "index.html") return cacheFirst(e, HOME);
    return;
  }
  if (ASSETS.some((a) => new URL(a, SCOPE).pathname === url.pathname)) return cacheFirst(e, url.href);
});
