// Keeps a copy of the app in the browser, so it opens without internet.
// Page: newest first, the copy if offline. Everything else has a unique name, so the copy is always right.
const CACHE = "heartecho-1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(clients.claim()));
self.addEventListener("fetch", (e) => {
  const { request } = e;
  if (request.method !== "GET" || new URL(request.url).origin !== location.origin) return;
  const save = async () => {
    const answer = await fetch(request);
    if (answer.status === 200) (await caches.open(CACHE)).put(request, answer.clone());
    return answer;
  };
  e.respondWith(request.url.includes("/assets/") ? caches.match(request).then((copy) => copy ?? save()) : save().catch(() => caches.match(request)));
});
