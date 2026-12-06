// Service worker: makes the map work as an installed app and offline.
// - App shell + the zoomed-out tiles (levels 0-2) are precached on install.
// - data/*.json: network first, so logged quest progress shows up as soon as it is pushed; cache when offline.
//   GitHub Pages sends max-age=600, so every network fetch here revalidates (ETag) instead of trusting the HTTP cache.
// - Other tiles and fonts: cache first, filled as you browse; the tile cache is capped at TILE_MAX entries.
// VERSION is stamped with the commit ID on every deploy (.github/workflows/pages.yml); 'dev' = local copy.
var VERSION = 'dev';
var SHELL = 'shell-' + VERSION, TILES = 'tiles-v1', FONTS = 'fonts-v1', TILE_MAX = 700;
var PRECACHE = ["./", "index.html", "css/app.css", "js/app.js", "vendor/leaflet/leaflet.js", "manifest.webmanifest", "data/places.json", "data/points.json", "data/quests.json", "icons/icon-192.png", "icons/icon-512.png", "icons/favicon-32.png", "icons/apple-touch-icon.png"];
var TILE_PRECACHE = ["tiles/0/0_0.jpg", "tiles/1/0_0.jpg", "tiles/1/0_1.jpg", "tiles/1/1_0.jpg", "tiles/1/1_1.jpg", "tiles/2/0_0.jpg", "tiles/2/0_1.jpg", "tiles/2/0_2.jpg", "tiles/2/0_3.jpg", "tiles/2/1_0.jpg", "tiles/2/1_1.jpg", "tiles/2/1_2.jpg", "tiles/2/1_3.jpg", "tiles/2/2_0.jpg", "tiles/2/2_1.jpg", "tiles/2/2_2.jpg", "tiles/2/2_3.jpg", "tiles/surround/bottom.png", "tiles/surround/left.png", "tiles/surround/right.png", "tiles/surround/top.png"];

self.addEventListener('install', function (e) {
  e.waitUntil(Promise.all([
    caches.open(SHELL).then(function (c) { return c.addAll(PRECACHE.map(fresh)); }),
    caches.open(TILES).then(function (c) { return c.addAll(TILE_PRECACHE.map(function (t) { return t + '?v=1'; }).filter(function (t) { return t.indexOf('surround') !== -1; }).concat(TILE_PRECACHE.filter(function (t) { return t.indexOf('surround') === -1; }))); })
  ]).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  var keep = [SHELL, TILES, FONTS];
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return keep.indexOf(k) === -1; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function fresh(url) { return new Request(url, { cache: 'no-cache' }); }
function trim(cache) {
  cache.keys().then(function (keys) { if (keys.length > TILE_MAX) return Promise.all(keys.slice(0, keys.length - TILE_MAX).map(function (k) { return cache.delete(k); })); });
}
function cacheFirst(req, name, cap) {
  return caches.open(name).then(function (c) {
    return c.match(req).then(function (hit) {
      return hit || fetch(req).then(function (res) {
        if (res.ok || res.type === 'opaque') { c.put(req, res.clone()); if (cap) trim(c); }
        return res;
      });
    });
  });
}
function networkFirst(req) {
  return fetch(req, { cache: 'no-cache' }).then(function (res) {
    if (res.ok) { var copy = res.clone(); caches.open(SHELL).then(function (c) { c.put(req, copy); }); }
    return res;
  }).catch(function () { return caches.match(req, { ignoreSearch: true }); });
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') { e.respondWith(cacheFirst(req, FONTS)); return; }
  if (url.origin !== location.origin) return;                 // PeerJS signalling etc. go straight to the network
  if (url.pathname.indexOf('/tiles/') !== -1) { e.respondWith(cacheFirst(req, TILES, true)); return; }
  if (url.pathname.indexOf('/data/') !== -1 || req.mode === 'navigate') { e.respondWith(networkFirst(req)); return; }
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) { return hit || fetch(req); }));
});
