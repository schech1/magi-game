const version = "funkenreise-v38";
self.addEventListener("install", (ev) =>
  ev.waitUntil(
    caches
      .open(version)
      .then((c) =>
        c.addAll([
          "/",
          "/app.js",
          "/scene.js",
          "/race.js",
          "/duel.js",
          "/desk.js",
          "/title.webp",
          "/world.webp",
          "/guff.webp",
          "/ali.webp",
          "/mangara.webp",
          "/tocasia.webp",
          "/teferi.webp",
          "/pentagram.webp",
          "/runes.webp",
          "/agatha.webp",
          "/torsten.webp",
          "/range.webp",
          "/herald.webp",
          "/grenzo.webp",
          "/champion.webp",
          "/altar.webp",
          "/keepers.webp",
          "/lamp.webp",
          "/lamp-empty.webp",
          "/track.webp",
          "/chariots.webp",
          "/drums.webp",
          "/jersey-10.woff2",
          "/grenze-gotisch.woff2",
          "/style.css",
          "/modern.css",
          "/atmosphere.css",
          "/life.js",
          "/cast.js",
          "/atmosphere.js",
          "/art.js",
          "/qr.js",
          "/manifest.webmanifest",
          "/icon.svg",
        ]),
      )
      .then(() => self.skipWaiting()),
  ),
);
self.addEventListener("activate", (ev) => ev.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (ev) => {
  if (
    ev.request.method === "GET" &&
    new URL(ev.request.url).origin === location.origin
  )
    ev.respondWith(
      fetch(ev.request).catch(() =>
        caches.match(ev.request, { ignoreSearch: true }),
      ),
    );
});
