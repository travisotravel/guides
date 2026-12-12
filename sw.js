// The old GoDaddy site installed a service worker at /sw.js that kept serving cached GoDaddy pages.
// This replacement clears those caches, removes itself and reloads open tabs onto the new site.
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (event) {
  event.waitUntil((async function () {
    var keys = await caches.keys();
    await Promise.all(keys.map(function (k) { return caches.delete(k); }));
    await self.registration.unregister();
    var clients = await self.clients.matchAll({ type: 'window' });
    clients.forEach(function (c) { try { c.navigate(c.url); } catch (e) {} });
  })());
});
