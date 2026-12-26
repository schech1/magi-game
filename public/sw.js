const version = "funkenreise-v57";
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
          "/sound.js",
          "/music.js",
          "/title.webp",
          "/world.webp",
          "/hero.webp",
          "/knight.webp",
          "/mage.webp",
          "/elf.webp",
          "/goblin.webp",
          "/necro.webp",
          "/dwarf.webp",
          "/leonin.webp",
          "/haendler.webp",
          "/wetterlicht.webp",
          "/norin.webp",
          "/sphinx.webp",
          "/koilos.webp",
          "/road-0.webp",
          "/road-1.webp",
          "/road-2.webp",
          "/road-3.webp",
          "/road-4.webp",
          "/road-5.webp",
          "/road-6.webp",
          "/road-7.webp",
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
          "/range-fire.webp",
          "/herald.webp",
          "/grenzo.webp",
          "/champion.webp",
          "/altar.webp",
          "/keepers.webp",
          "/lamp.webp",
          "/lamp-empty.webp",
          "/arena.webp",
          "/shrine.webp",
          "/timegate.webp",
          "/excavation.webp",
          "/racer0.webp",
          "/racer1.webp",
          "/racer2.webp",
          "/racer3.webp",
          "/track.webp",
          "/chariots.webp",
          "/wisp.webp",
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
