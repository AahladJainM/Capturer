// Caches the app and OCR engine on first online visit; afterwards everything loads offline.
// If you edit any file, change CACHE (e.g. v2) so phones pick up the update.
const CACHE = "cheque-capture-v3";
const ASSETS = [
  "./",
  "index.html",
  "manifest.webmanifest",
  "icon.svg",
  "lib/tesseract.min.js",
  "lib/worker.min.js",
  "lib/tesseract-core.wasm.js",
  "lib/tesseract-core-simd.wasm.js",
  "lib/tesseract-core-lstm.wasm.js",
  "lib/tesseract-core-simd-lstm.wasm.js",
  "lib/eng.traineddata.gz",
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => Promise.allSettled(ASSETS.map((a) => c.add(a))))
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

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then(
      (hit) =>
        hit ||
        fetch(e.request)
          .then((res) => {
            if (res.ok && new URL(e.request.url).origin === location.origin) {
              const copy = res.clone();
              caches.open(CACHE).then((c) => c.put(e.request, copy));
            }
            return res;
          })
          .catch(() => caches.match("index.html"))
    )
  );
});
