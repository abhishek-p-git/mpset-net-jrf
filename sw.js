/* Keeps a copy of every page you open, so it opens again without internet. Online, the newest page always wins. */
var C = 'sn-pages-v1', SC = self.registration.scope;
function key(u) { u = new URL(u); u.search = ''; u.hash = ''; if (u.pathname.slice(-1) === '/') u.pathname += 'index.html'; return u.href; }
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return /^sn-/.test(x) && x !== C; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET' || e.request.url.indexOf(SC) !== 0) return;
  var k = key(e.request.url);
  e.respondWith(fetch(e.request).then(function (r) { if (r.ok && r.type === 'basic') { var c = r.clone(); caches.open(C).then(function (x) { x.put(k, c); }); } return r; }, function () {
    return caches.open(C).then(function (x) { return x.match(k); }).then(function (r) { return r || new Response('<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>No internet</title><p style="font:17px system-ui;margin:15vh 20px">There is no internet, and this page has not been opened on this device before.</p>', { headers: { 'Content-Type': 'text/html; charset=utf-8' } }); });
  }));
});
