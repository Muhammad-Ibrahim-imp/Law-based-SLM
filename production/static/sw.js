// Only the public offline notice is stored. Never cache conversations or account pages.
const cacheName = "laya-offline-v1";
const notice = "/static/offline.html";
self.addEventListener("install", event => {
  event.waitUntil(caches.open(cacheName).then(cache => cache.add(notice)));
});
self.addEventListener("activate", event => {
  event.waitUntil(self.clients.claim());
});
self.addEventListener("fetch", event => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.mode !== "navigate" || request.method !== "GET" ||
      url.origin !== self.location.origin || !["/", "/chat"].includes(url.pathname)) return;
  event.respondWith(fetch(request).catch(async () => {
    const cache = await caches.open(cacheName);
    return await cache.match(notice) || Response.error();
  }));
});
