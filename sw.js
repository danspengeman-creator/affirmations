// Offline support.
// Pages and the phrase list: try the network first so updates show up, fall back to the saved copy.
// Recorded voice files (audio/*.mp3): use the saved copy first. Each file URL carries a version
// code, so a re-recorded phrase gets a new URL and is downloaded fresh.
const CACHE = "affirmations-v2";
const AUDIO_CACHE = "affirmations-audio";
const FILES = ["./", "index.html", "manifest.json", "icon-192.png", "icon-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE && k !== AUDIO_CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin === location.origin && /\/audio\/[^/]+\.mp3$/.test(url.pathname)) {
    e.respondWith(caches.open(AUDIO_CACHE).then(async c => {
      const hit = await c.match(e.request);
      if (hit) return hit;
      const r = await fetch(e.request);
      if (r.ok && r.status === 200) {
        // Drop older versions of the same phrase so the cache does not grow forever.
        const old = await c.keys();
        await Promise.all(old.filter(k => new URL(k.url).pathname === url.pathname).map(k => c.delete(k)));
        await c.put(e.request, r.clone());
      }
      return r;
    }));
    return;
  }
  e.respondWith(
    fetch(e.request).then(r => { if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); } return r; })
      .catch(() => caches.match(e.request).then(r => r || (e.request.mode === "navigate" ? caches.match("./") : Response.error())))
  );
});
