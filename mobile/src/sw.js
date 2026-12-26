// Keeps a full copy of the app on the phone, so it opens from the home screen without internet.
// "npm run build" fills in the two lists below (see vite.config.ts).
const APP = self.__APP__; //     needed to open the app: saved before anything else
const MUSIC = self.__MUSIC__; // big files: saved quietly afterwards
const CACHE = "heartecho";
const fresh = (url) => new Request(url, { cache: "reload" });
const full = (path) => new URL(path, self.registration.scope).href;

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(APP.map(fresh))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    (async () => {
      await clients.claim();
      const cache = await caches.open(CACHE);
      const wanted = new Set([...APP, ...MUSIC].map(full));
      for (const old of await cache.keys()) if (!wanted.has(old.url)) await cache.delete(old);
      for (const song of MUSIC) if (!(await cache.match(song))) await cache.add(song).catch(() => {});
    })(),
  );
});

self.addEventListener("fetch", (e) => {
  const { request } = e;
  if (request.method !== "GET" || new URL(request.url).origin !== location.origin) return;
  e.respondWith(
    (async () => {
      const cache = await caches.open(CACHE);
      if (request.mode === "navigate") {
        // the page itself: the newest one, or the saved one without internet
        return fetch(request).catch(async () => (await cache.match("./", { ignoreVary: true })) ?? Response.error());
      }
      const copy = await cache.match(request, { ignoreVary: true }); // some servers mark files in a way that hides the copy
      if (copy) return copy;
      const answer = await fetch(request);
      if (answer.status === 200 && request.url.includes("/assets/")) void cache.put(request, answer.clone());
      return answer;
    })(),
  );
});
