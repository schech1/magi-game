// Light of the day, mist, places as panoramas, rifts, the campfire, the camera of the
// Observer Mode and the award ceremony. Everything here is decoration; the rules live on the server.
const lerp = (a, b, f) => a + (b - a) * f;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

/* ── Time of day ─────────────────────────────────────────────────── */
// hour: shade multiplies the map, sun lies over it as soft light.
const hours = [
  [0, [255, 214, 196, 1], [255, 170, 110, 0.6]],
  [0.18, [255, 246, 232, 1], [255, 240, 205, 0.5]],
  [0.42, [255, 255, 255, 1], [255, 255, 255, 0.22]],
  [0.64, [255, 212, 176, 1], [255, 138, 66, 0.42]],
  [0.8, [164, 140, 206, 1], [150, 70, 170, 0.25]],
  [1, [92, 108, 184, 1], [60, 80, 200, 0.1]],
];
// Spent sparks carry the day to the evening, the final minutes bring the night.
function hour() {
  if (!g || g.stage !== "Reise") return 0.42;
  let h = (g.day || 0) * 0.7;
  if (g.deadline) {
    const now = g.paused || (Date.now() + clockDiff) / 1000;
    h = Math.max(h, 0.7 + 0.3 * clamp(1 - (g.deadline - now) / (60 * g.minutes)));
  }
  return h;
}
const nightfall = () => clamp((hour() - 0.68) / 0.22);
function daylight() {
  const h = hour();
  const i = Math.max(1, hours.findIndex(([at]) => at >= h));
  const [a, b] = [hours[i - 1], hours[i]];
  const f = clamp((h - a[0]) / (b[0] - a[0]));
  const mix = (n) => `rgba(${a[n].map((x, j) => (j < 3 ? Math.round(lerp(x, b[n][j], f)) : lerp(x, b[n][j], f).toFixed(3))).join(",")})`;
  document.body.style.setProperty("--shade", mix(1));
  document.body.style.setProperty("--sun", mix(2));
}
setInterval(() => g && daylight(), 2000);

/* ── Drawn on the map's own canvas (see life.js) ─────────────────── */
let world = null,
  windows = [],
  veils = {};
const homes = [[172, 20, 250, 76], [150, 120, 256, 214], [50, 132, 116, 190], [56, 60, 84, 88], [350, 160, 400, 192], [340, 296, 392, 346], [298, 212, 352, 256], [308, 60, 352, 90], [4, 354, 110, 415]];
function lampAt(r, gr, b) {
  return r > 222 && gr > 120 && b < 140 && r - b > 95;
}
function nightLights(c, t) {
  const n = nightfall();
  if (!n) return;
  // Lava and fires keep glowing when the land turns dark.
  c.fillStyle = `rgba(255,120,40,${(0.6 * n).toFixed(2)})`;
  for (const l of lava) c.fillRect(l.x, l.y, 1, 1);
  glow(c, 66, 290, 46, "255,96,32", 0.34 * n);
  windows.forEach((w, i) => {
    const a = n * (0.75 + 0.25 * Math.sin(t * 1.3 + i));
    c.fillStyle = `rgba(255,222,130,${a.toFixed(2)})`;
    c.fillRect(w.x, w.y, 1, 1);
    if (i % 9 === 0) glow(c, w.x, w.y, 12, "255,176,80", 0.42 * n);
  });
}
// Places you have never been to lie in mist; it lifts when you arrive.
function mist(c, t) {
  if (!g || g.stage !== "Reise" || !g.known) return;
  const xy = coords(),
    dark = nightfall();
  for (const k in g.places) {
    const clear = g.known.includes(k) && !(g.p?.loc === k && road(g.me));
    veils[k] ??= clear ? 0 : 1;
    veils[k] = motion() ? clamp(veils[k] + (clear ? -0.045 : 0.05)) : clear ? 0 : 1;
    const v = veils[k];
    if (!v || !xy[k]) continue;
    const x = (xy[k][0] / 100) * LIFE,
      y = (xy[k][1] / 100) * LIFE - 14,
      open = (1 - v) * 34;
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * Math.PI * 2 + t * 0.05,
        r = 10 + (i % 3) * 13 + open;
      const rgb = (i % 2 ? [176, 190, 214] : [148, 164, 196]).map((x, j) => Math.round(lerp(x, [58, 70, 122][j], dark)));
      c.fillStyle = `rgba(${rgb.join()},${(0.27 * v).toFixed(3)})`;
      blob(c, x + Math.cos(a) * r * 1.25 + Math.sin(t * 0.3 + i) * 4, y + Math.sin(a) * r * 0.8, 25 - (i % 3) * 3, 13);
    }
  }
}

/* ── Panorama of a place ─────────────────────────────────────────── */
let vistaCanvas = null,
  vistaPlace = "";
const vista = (k) => (coords()[k] ? `<div class="vista" aria-hidden="true"><i data-vista="${e(k)}"></i></div>` : "");
function openVista() {
  const slot = document.querySelector("[data-vista]");
  if (!slot) return;
  vistaPlace = slot.dataset.vista;
  vistaCanvas ??= document.createElement("canvas");
  slot.replaceWith(vistaCanvas);
  drawVista(motion() ? performance.now() / 1000 : 20);
}
function drawVista(t) {
  if (!world?.complete || !vistaCanvas?.isConnected || !g) return;
  const w = vistaCanvas.clientWidth,
    h = vistaCanvas.clientHeight;
  if (!w || h < 30) return;
  const W = 480,
    H = Math.round((W * h) / w);
  if (vistaCanvas.width !== W || vistaCanvas.height !== H) Object.assign(vistaCanvas, { width: W, height: H });
  const [px, py] = coords()[vistaPlace] || [50, 50];
  // A slow pan over the neighbourhood of the place.
  const x = clamp((px / 100) * 1254 - W / 2 + Math.sin(t * 0.12) * 46, 0, 1254 - W),
    y = clamp((py / 100) * 1254 - 75 - H / 2 + Math.sin(t * 0.09 + 1) * 10, 0, 1254 - H);
  const c = vistaCanvas.getContext("2d");
  c.imageSmoothingEnabled = false;
  c.drawImage(world, x, y, W, H, 0, 0, W, H);
  if (lifeCanvas) c.drawImage(lifeCanvas, x / 3, y / 3, W / 3, H / 3, 0, 0, W, H);
}

/* ── A rift between the worlds ───────────────────────────────────── */
function rift(box, k, big = false) {
  if (!motion() || !box) return;
  const color = tone(k),
    [px, py] = coords()[k] || [50, 50];
  const el = document.createElement("div");
  el.className = "rift" + (big ? " big" : "");
  const side = (dir) =>
    Array.from({ length: 11 }, (_, i) => {
      const y = i * 10,
        w = Math.sin((i / 10) * Math.PI) * 17;
      return [50 + dir * w * (0.45 + Math.random() * 0.75), y];
    });
  const edge = [...side(-1), ...side(1).reverse()];
  const shape = edge.map((p) => p.map((n) => n.toFixed(1)).join()).join(" ");
  // The place on the other side shows through the crack.
  const hole = edge.map(([x, y]) => `${x.toFixed(1)}% ${y}%`).join(",");
  el.style.cssText = `left:${box.left}px;top:${box.top}px;width:${box.width}px;height:${box.height}px;--tone:${color}`;
  el.innerHTML = `<i></i><svg viewBox="0 0 100 100" preserveAspectRatio="none"><polygon points="${shape}"/></svg><b style="clip-path:polygon(${hole});background-position:${px}% ${py}%"></b>`;
  document.body.appendChild(el);
  const time = big ? 1300 : 900;
  const open = [el.children[1], el.lastChild];
  const frames = [
      { transform: "scale(.02,.1)", opacity: 1 },
      { transform: "scale(.1,1)", opacity: 1, offset: 0.22 },
      { transform: "scale(1,1)", opacity: 1, offset: 0.48 },
      { transform: "scale(.85,1)", opacity: 1, offset: 0.66 },
      { transform: "scale(0,1)", opacity: 1 },
    ];
  for (const part of open) part.animate(frames, { duration: time, easing: "ease-in-out", fill: "both" });
  el.firstChild
    .animate([{ opacity: 0 }, { opacity: 1, offset: 0.45 }, { opacity: 0 }], { duration: time, fill: "both" })
    .finished.then(() => el.remove());
  if (big)
    $("app").animate(
      [{ translate: "0" }, { translate: "-5px 2px" }, { translate: "4px -3px" }, { translate: "-3px 1px" }, { translate: "0" }],
      { duration: 380, delay: 260 },
    );
}
function spot(k, share = 0.17) {
  const r = document.querySelector(".atlas")?.getBoundingClientRect(),
    at = coords()[k];
  if (!r?.width || !at) return null;
  const s = r.width * share;
  return { left: r.left + (at[0] / 100) * r.width - s / 2, top: r.top + (at[1] / 100) * r.height - s, width: s, height: s * 1.2 };
}
// Called after every update: whoever planeswalked tears the world open.
function rifts(old, v) {
  if (!old || old.stage !== "Reise" || v.stage !== "Reise") return;
  for (const [id, t] of entries(v.players)) {
    const was = old.players[id];
    if (!was || was.loc === t.loc || !t.warp) continue;
    if (id === v.me && document.querySelector(".atlas"))
      rift({ left: 0, top: 0, width: innerWidth, height: innerHeight }, t.loc, true);
    else {
      rift(spot(was.loc), t.loc);
      setTimeout(() => g?.stage === "Reise" && rift(spot(t.loc), t.loc), 1300);
    }
  }
}

/* ── Campfire in the lobby ───────────────────────────────────────── */
const seats = [[39, 82], [61, 82], [28, 86], [72, 86], [17, 91], [83, 91], [6.5, 97], [93.5, 97]];
let fireCanvas = null,
  fireLast = 0,
  camped = null,
  walkIns = {};
function fireside() {
  const people = entries(g.players);
  const now = performance.now();
  if (camped)
    for (const [id] of people)
      if (!camped.has(id)) {
        walkIns[id] = now;
        chime("join");
      }
  camped = new Set(people.map(([id]) => id));
  return `<div class="fireside"><i data-fire></i>${people
    .map(([id], i) => {
      const [x, y] = seats[i % 8];
      return `<div class="sitter ${x > 50 ? "right" : ""} ${id === g.me ? "me" : ""}" data-id="${e(id)}" style="left:${x}%;top:${y}%"><span class="body">${figure(id)}</span><span class="name">${who(id)}</span></div>`;
    })
    .join("")}${people.length ? "" : `<p class="lonely">Das Feuer brennt. Wer kommt zuerst?</p>`}</div>`;
}
function lightFire() {
  const slot = document.querySelector("[data-fire]");
  if (!slot) return;
  if (!fireCanvas) {
    fireCanvas = document.createElement("canvas");
    Object.assign(fireCanvas, { width: 240, height: 120 });
    fireCanvas.setAttribute("aria-hidden", "true");
    requestAnimationFrame(burn);
  }
  slot.replaceWith(fireCanvas);
  drawFire(performance.now() / 1000);
  for (const el of document.querySelectorAll(".sitter")) {
    const since = performance.now() - (walkIns[el.dataset.id] ?? -9999);
    if (since > 1800 || !motion()) continue;
    const from = el.classList.contains("right") ? 1 : -1;
    const walk = el.animate(
      [{ translate: `${from * 380}% 0` }, { translate: "0 0" }],
      { duration: 1800, easing: "linear" },
    );
    walk.currentTime = since;
    const step = el.querySelector(".body").animate([{ translate: "0 0" }, { translate: "0 -6%" }, { translate: "0 0" }], { duration: 300, iterations: 6 });
    step.currentTime = since;
  }
}
function burn(ms) {
  requestAnimationFrame(burn);
  if (ms - fireLast < 90 || document.hidden || !fireCanvas.isConnected || !motion()) return;
  fireLast = ms;
  drawFire(ms / 1000);
}
function drawFire(t) {
  const c = fireCanvas.getContext("2d"),
    W = 240,
    H = 120;
  ["#0b1230", "#111b3f", "#1a2850", "#26375c"].forEach((s, i) => {
    c.fillStyle = s;
    c.fillRect(0, i * 18, W, H);
  });
  for (let i = 0; i < 46; i++) {
    c.fillStyle = `rgba(255,246,214,${(0.35 + 0.5 * Math.abs(Math.sin(t * 0.7 + i * 2.1))).toFixed(2)})`;
    c.fillRect(Math.floor(hash(i, 1) * W), Math.floor(hash(i, 2) * 52), 1, 1);
  }
  // Two rows of firs, the nearer one darker.
  for (const [row, base, colour, step, tall] of [[1, 74, "#15264a", 11, 30], [2, 82, "#0c1730", 15, 44]]) {
    c.fillStyle = colour;
    c.fillRect(0, base - 6, W, H);
    for (let i = -1; i < W / step + 1; i++) {
      const x = Math.floor(i * step + hash(i, row * 9) * 7),
        h = tall * (0.65 + hash(i, row * 5) * 0.55);
      for (let y = 0; y < h; y += 2) {
        const w = 1 + Math.floor((y / h) * 7) - (y % 6 === 4 ? 2 : 0);
        c.fillRect(x - w, Math.floor(base - h + y), w * 2 + 1, 2);
      }
    }
  }
  c.fillStyle = "#1b2a2c";
  c.fillRect(0, 80, W, H);
  c.fillStyle = "#223530";
  for (let i = 0; i < 90; i++) c.fillRect(Math.floor(hash(i, 21) * W), 82 + Math.floor(hash(i, 22) * 36), 2, 1);
  const flick = 0.85 + 0.15 * Math.sin(t * 7) * Math.sin(t * 3.1);
  c.save();
  c.translate(0, 58);
  c.scale(1, 0.42);
  glow(c, 120, 88, 118, "255,150,60", 0.55 * flick);
  c.restore();
  glow(c, 120, 82, 58, "255,170,80", 0.5 * flick);
  // Logs and flames, column by column.
  c.fillStyle = "#3d2013";
  c.fillRect(107, 100, 26, 4);
  c.fillStyle = "#6b3a1d";
  c.fillRect(105, 98, 13, 3);
  c.fillRect(122, 98, 13, 3);
  for (let i = -8; i <= 8; i++) {
    const reach = (1 - (i / 9) ** 2) * (24 + 9 * Math.sin(t * 9 + i * 1.7) + 6 * Math.sin(t * 5.3 - i));
    [["#d8481f", 1], ["#ff8a2b", 0.72], ["#ffd25a", 0.44], ["#fff4c0", 0.2]].forEach(([s, f], j) => {
      if (Math.abs(i) > 8 - j * 2) return;
      const h = Math.max(1, Math.round(reach * f));
      c.fillStyle = s;
      c.fillRect(120 + i, 99 - h, 1, h);
    });
  }
  for (let i = 0; i < 12; i++) {
    const a = (t * (0.22 + hash(i, 4) * 0.2) + hash(i, 5)) % 1;
    c.fillStyle = `rgba(255,190,90,${(1 - a).toFixed(2)})`;
    c.fillRect(Math.round(120 + (hash(i, 6) - 0.5) * 16 + Math.sin(a * 9 + i) * 6), Math.round(80 - a * 62), 1, 1);
  }
}

/* ── Observer Mode: the camera goes where something happens ──────── */
let shots = [];
const SHOT = 6000;
function cue(k, text) {
  if (tv) shots.push({ k, text, start: 0 });
  shots = shots.slice(0, 3);
}
function film() {
  if (!tv) return;
  const now = performance.now(),
    atlas = document.querySelector(".stagebox .atlas");
  if (shots[0]?.start && now - shots[0].start >= SHOT) shots.shift();
  const shot = shots[0];
  if (!shot || !atlas || !coords()[shot.k]) {
    if (shot && atlas) shots.shift();
    $("caption")?.remove();
    return;
  }
  if (!shot.start) {
    shot.start = now;
    $("caption")?.remove();
    const cap = document.createElement("div"),
      r = atlas.parentNode.getBoundingClientRect();
    cap.id = "caption";
    cap.textContent = shot.text;
    cap.style.cssText = `left:${r.left + r.width / 2}px;top:${r.bottom - r.height * 0.06}px;max-width:${r.width * 0.86}px;--tone:${tone(shot.k)}`;
    document.body.appendChild(cap);
    chime("reveal");
    setTimeout(film, SHOT + 50);
  }
  const [x, y] = coords()[shot.k];
  atlas.style.transformOrigin = `${x}% ${y - 4}%`;
  if (!motion()) return;
  const move = atlas.animate(
    [
      { transform: "scale(1)", easing: "ease-in-out" },
      { transform: "scale(2.1)", offset: 0.2 },
      { transform: "scale(2.2)", offset: 0.8, easing: "ease-in-out" },
      { transform: "scale(1)" },
    ],
    { duration: SHOT },
  );
  move.currentTime = now - shot.start;
}

/* ── Tournament ──────────────────────────────────────────────────── */
const crown = () => sprite("crown");
const byRank = () =>
  entries(g.stats).sort(([i, a], [j, b]) => (j === g.winner) - (i === g.winner) || b.points - a.points || b.buchholz - a.buchholz);
let rankView = null;
// Rows of the table glide to their new rank instead of jumping.
function climb() {
  const rows = [...document.querySelectorAll(".ladder [data-id]")];
  if (!rows.length) return (rankView = null);
  const next = Object.fromEntries(rows.map((r) => [r.dataset.id, r.offsetTop]));
  if (rankView && motion())
    for (const r of rows) {
      const dy = (rankView[r.dataset.id] ?? next[r.dataset.id]) - next[r.dataset.id];
      if (dy) r.animate([{ transform: `translateY(${dy}px)` }, { transform: "none" }], { duration: 900, easing: "cubic-bezier(.3,.9,.3,1)" });
    }
  rankView = next;
}
function ceremony() {
  const order = byRank().map(([id]) => id);
  const step = (id, n) =>
    id
      ? `<div class="step s${n}" style="--tone:${tone(g.players[id].home)}">${n === 1 ? crown() : ""}${figure(id)}<b>${who(id)}</b><div class="block">${n}</div></div>`
      : "";
  const cards = (g.trophies || []).filter((i) => g.cards[i]);
  return `<section class="frame ceremony"><small class="kicker">${e(g.title)}</small><h2>${who(g.winner)} gewinnt!</h2>
 <div class="podium">${step(order[1], 2)}${step(order[0], 1)}${step(order[2], 3)}</div>
 ${cards.length ? `<small class="kicker">Die Schätze des Siegers</small><div class="fan">${cards.map((i, j) => `<button class="sleeve" style="--turn:${j - (cards.length - 1) / 2}" data-action="zoom" data-body="${e(JSON.stringify({ card: i }))}" aria-label="${e(g.cards[i].name)} vergrößern">${mini(i, "", true)}</button>`).join("")}</div>` : ""}
 <p>Die Reise ist zu Ende. Gebt die Karten an die Spielleitung zurück.</p></section>`;
}
let partied = 0;
function party() {
  if (!g?.winner || !motion() || document.hidden) return;
  // Once for every player; the big screen keeps celebrating.
  if (partied && (!tv || performance.now() - partied < 16000)) return;
  partied = performance.now();
  chime("pick");
  const rain = document.createElement("div");
  rain.className = "confetti";
  const shades = [...Object.values(hue), "#ffda8b"];
  rain.innerHTML = Array.from(
    { length: 90 },
    () => `<i style="left:${(Math.random() * 100).toFixed(1)}%;background:${shades[Math.floor(Math.random() * shades.length)]};--drift:${Math.round(Math.random() * 160 - 80)}px;--spin:${Math.round(Math.random() * 900 - 450)}deg;animation-delay:${(Math.random() * 2.4).toFixed(2)}s;animation-duration:${(3 + Math.random() * 2.6).toFixed(2)}s"></i>`,
  ).join("");
  document.body.appendChild(rain);
  setTimeout(() => rain.remove(), 8500);
}
setInterval(() => tv && g?.winner && party(), 4000);

/* ── Cards in three dimensions ───────────────────────────────────── */
let tilting = null;
function tilt(ev) {
  const card = document.querySelector(".tilt");
  if (!card || !motion()) return;
  const r = card.parentNode.getBoundingClientRect(),
    w = card.offsetWidth,
    x = clamp((ev.clientX - (r.left + r.width / 2)) / w + 0.5),
    y = clamp((ev.clientY - (r.top + r.height / 2)) / card.offsetHeight + 0.5);
  card.style.setProperty("--rx", ((0.5 - y) * 26).toFixed(1) + "deg");
  card.style.setProperty("--ry", ((x - 0.5) * 32).toFixed(1) + "deg");
  card.style.setProperty("--gx", (x * 100).toFixed(0) + "%");
  card.style.setProperty("--gy", (y * 100).toFixed(0) + "%");
}
document.addEventListener("pointerdown", (ev) => {
  tilting = ev.target.closest(".zoomview") ? [ev.clientX, ev.clientY, false] : null;
});
document.addEventListener("pointermove", (ev) => {
  if (!ev.target.closest?.(".zoomview")) return;
  if (tilting && Math.hypot(ev.clientX - tilting[0], ev.clientY - tilting[1]) > 10) tilting[2] = true;
  tilt(ev);
});
// Letting go after tilting must not close the card.
document.addEventListener(
  "click",
  (ev) => {
    if (tilting?.[2] && ev.target.closest(".zoomview")) ev.stopPropagation();
    tilting = null;
  },
  true,
);
