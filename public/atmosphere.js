// Light of the day, mist, places as panoramas, portals, the campfire, the camera of the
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
  if (!g || g.stage !== "Reise") return roams(g) ? 0.6 : 0.42;     // decks are built in the evening sun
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
  windows = [];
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
// Whatever you have not visited lies under a thick, drifting bank of fog.
const FOG = 192;
let fogTiles = null,
  fogBank = null;
function weave() {
  // Two tileable sheets of fog, by day and by night, in five dithered shades.
  const wave = [];
  let seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (const [cells, weight] of [[3, 0.62], [7, 0.28], [13, 0.1]])
    wave.push([cells, weight, Array.from({ length: cells * cells }, rnd)]);
  const at = (x, y) =>
    wave.reduce((sum, [n, weight, grid]) => {
      const u = (x / FOG) * n,
        v = (y / FOG) * n,
        i = Math.floor(u),
        j = Math.floor(v),
        s = (k) => k * k * (3 - 2 * k),
        p = (a, b) => grid[(b % n) * n + (a % n)];
      return sum + weight * lerp(lerp(p(i, j), p(i + 1, j), s(u - i)), lerp(p(i, j + 1), p(i + 1, j + 1), s(u - i)), s(v - j));
    }, 0);
  const grid = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  return [
    [[74, 86, 116], [96, 109, 140], [122, 136, 166], [152, 165, 192], [184, 195, 216]],
    [[22, 26, 54], [31, 37, 70], [42, 50, 88], [56, 66, 108], [74, 86, 132]],
  ].map((shades) => {
    const c = document.createElement("canvas");
    c.width = FOG;
    c.height = FOG;
    const x = c.getContext("2d"),
      img = x.createImageData(FOG, FOG);
    for (let j = 0; j < FOG; j++)
      for (let i = 0; i < FOG; i++) {
        // Folding the noise makes round billows with dark seams instead of smears.
        const billow = 1 - Math.abs(2 * at(i, j) - 1) * 2.1;
        const n = clamp(billow) * 4.4 - 0.3 + (grid[(j % 4) * 4 + (i % 4)] / 16 - 0.47) * 0.8;
        img.data.set([...shades[Math.round(clamp(n, 0, 4))], 255], (j * FOG + i) * 4);
      }
    x.putImageData(img, 0, 0);
    return c;
  });
}
// Three things lift the fog: places you know, the land between them, and roads you have walked.
// A road you never walked stays under a bank of its own, even where the land around it is clear.
// Ways just discovered stay hidden until their picture has been looked at.
const clear = () => entries(g.places).map(([k]) => k).filter((k) => named(k) && (g.known.includes(k) || !(g.p && spotted().some((s) => s.loc === k))));
const FINE = 4,
  FN = Math.ceil(LIFE / FINE);
const ease = (a, b, x) => ((x = clamp((x - a) / (b - a))), x * x * (3 - 2 * x));
let fogPlan = null,
  fogNow = null,
  fogGoal = null,
  fogMask = null,
  fogGaps = null,
  fogKey = "",
  fogFree = []; // places that were clear before the current walk began
// Distances from every cell to every place and road, measured once per map.
function chart() {
  const xy = coords(),
    at = {},
    far = {},
    ways = {};
  for (const k in g.places) {
    at[k] = [(xy[k][0] / 100) * LIFE, (xy[k][1] / 100) * LIFE - 10];
    far[k] = new Float32Array(FN * FN);
  }
  const near = [];
  for (const w of g.ways || []) ways[w] = { d: new Float32Array(FN * FN), s: new Float32Array(FN * FN) };
  for (let j = 0, n = 0; j < FN; j++)
    for (let i = 0; i < FN; i++, n++) {
      const x = i * FINE + 2,
        y = j * FINE + 2;
      for (const k in at) far[k][n] = Math.hypot(x - at[k][0], y - at[k][1]);
      near[n] = Object.keys(at)
        .sort((a, b) => far[a][n] - far[b][n])
        .slice(0, 2);
      for (const w in ways) {
        const [[ax, ay], [bx, by]] = [at[w[0]], at[w[1]]],
          s = clamp(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2 || 1));
        ways[w].s[n] = s;
        ways[w].d[n] = Math.hypot(x - ax - s * (bx - ax), y - ay - s * (by - ay));
      }
    }
  return { key: Object.keys(g.places).join(), far, near, ways };
}
function aimFog(plan, step, way, from) {
  const goal = new Float32Array(FN * FN),
    known = new Set(clear().filter((k) => plan.far[k] && !(step < 1 && k === g.p.loc && !fogFree.includes(k)))),
    walked = new Set(g.trails || []);
  for (let n = 0; n < goal.length; n++) {
    let a = plan.near[n].every((k) => known.has(k)) ? 0 : 1;
    for (const k of known) a = Math.min(a, ease(38, 60, plan.far[k][n]));
    for (const w in plan.ways)
      if (!walked.has(w) && plan.ways[w].d[n] < 17) {
        const ends = Math.min(...[w[0], w[1]].map((k) => (known.has(k) ? ease(24, 40, plan.far[k][n]) : 1)));
        a = Math.max(a, (1 - ease(8, 17, plan.ways[w].d[n])) * ends);
      }
    for (const w of walked) {
      const road = plan.ways[w];
      if (!road || road.d[n] > 20) continue;
      if (w === way && step < 1 && (w[0] === from ? road.s[n] : 1 - road.s[n]) > step) continue;
      a = Math.min(a, ease(9, 20, road.d[n]));
    }
    goal[n] = a;
  }
  return goal;
}
function weaveGaps() {
  // Where this sheet is thick, the fog above it wears thin and the land shines through.
  const c = document.createElement("canvas");
  c.width = c.height = FOG;
  const x = c.getContext("2d"),
    img = x.createImageData(FOG, FOG),
    turn = (Math.PI * 2) / FOG;
  for (let j = 0; j < FOG; j++)
    for (let i = 0; i < FOG; i++) {
      const u = i * turn,
        v = j * turn,
        n = Math.sin(u * 2 + 1.3 * Math.sin(v)) + Math.sin(v * 2 + 1.7 * Math.sin(u * 2)) + 0.6 * Math.sin(u * 3 - v * 2 + 2);
      img.data[(j * FOG + i) * 4 + 3] = 255 * ease(0.5, 2, n);
    }
  x.putImageData(img, 0, 0);
  return c;
}
function mist(c, t) {
  if (!roams(g) || !g.known) return;
  if (fogPlan?.key !== Object.keys(g.places).join()) {
    fogPlan = chart();
    fogNow = null;
    fogKey = "";
  }
  // While you walk, the fog gives way step by step in front of you.
  const rest = g.p ? road(g.me) : 0;
  if (!rest) fogFree = clear();
  const me = g.players[g.me],
    step = rest ? clamp(1 - rest / trip(g.me)) : 1,
    way = rest && !me.warp ? [me.src, g.p.loc].sort().join("") : "";
  const key = [room, clear(), g.trails, rest ? Math.round(step * 60) : ""].join("|");
  if (key !== fogKey) {
    fogKey = key;
    fogGoal = aimFog(fogPlan, step, way, me?.src);
  }
  fogNow ??= fogGoal.slice();
  let hidden = false;
  const speed = motion() ? 0.09 : 1;
  for (let n = 0; n < fogNow.length; n++) {
    fogNow[n] += clamp(fogGoal[n] - fogNow[n], -speed, speed);
    if (fogNow[n] > 0.02) hidden = true;
  }
  if (!hidden) return;
  fogTiles ??= weave();
  fogGaps ??= weaveGaps();
  if (!fogBank) {
    fogBank = document.createElement("canvas");
    fogBank.width = fogBank.height = LIFE;
    fogMask = document.createElement("canvas");
    fogMask.width = fogMask.height = FN;
  }
  const f = fogBank.getContext("2d"),
    dark = nightfall();
  const spread = (tile, dx, dy, alpha) => {
    f.globalAlpha = alpha;
    for (let y = -(((dy % FOG) + FOG) % FOG); y < LIFE; y += FOG)
      for (let x = -(((dx % FOG) + FOG) % FOG); x < LIFE; x += FOG) f.drawImage(tile, Math.round(x), Math.round(y));
  };
  f.globalCompositeOperation = "source-over";
  f.clearRect(0, 0, LIFE, LIFE);
  spread(fogTiles[0], t * 5, t * 1.1, 1);
  spread(fogTiles[0], -t * 3 + 70, 40 - t * 0.8, 0.42);
  if (dark) {
    spread(fogTiles[1], t * 5, t * 1.1, dark);
    spread(fogTiles[1], -t * 3 + 70, 40 - t * 0.8, 0.42 * dark);
  }
  f.globalCompositeOperation = "destination-out";
  spread(fogGaps, t * 7, t * 2, 0.55);
  spread(fogGaps, -t * 4 + 90, t * 3 + 50, 0.42);
  // The rim of the fog is ragged and never stands still.
  const m = fogMask.getContext("2d"),
    img = m.createImageData(FN, FN);
  for (let j = 0, n = 0; j < FN; j++)
    for (let i = 0; i < FN; i++, n++) {
      const a = fogNow[n],
        wisp = Math.sin(i * 0.55 + t * 0.5) + Math.sin(j * 0.62 - t * 0.4) + Math.sin((i + j) * 0.31 + t * 0.3);
      img.data[n * 4 + 3] = 255 * (1 - ease(0.2, 0.8, a + wisp * 0.42 * a * (1 - a)));
    }
  m.putImageData(img, 0, 0);
  f.globalAlpha = 1;
  f.drawImage(fogMask, 0, 0, LIFE, LIFE);
  c.globalAlpha = 0.96;
  c.drawImage(fogBank, 0, 0);
  c.globalAlpha = 1;
}

/* ── Panorama of a place ─────────────────────────────────────────── */
let vistaCanvas = null,
  vistaPlace = "";
const vista = (k, cls = "") => (coords()[k] ? `<div class="vista ${cls}" aria-hidden="true"><i data-vista="${e(k)}"></i></div>` : "");
function openVista() {
  const slot = document.querySelector("[data-vista]");
  if (!slot) return;
  vistaPlace = slot.dataset.vista;
  vistaCanvas ??= document.createElement("canvas");
  slot.replaceWith(vistaCanvas);
  drawVista(motion() ? performance.now() / 1000 : 20);
}
function drawVista(t) {
  drawScene();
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

/* ── Arrival: the place fills the screen once ────────────────────── */
// Remembered per room, so a reload does not repeat it.
const greeted = () => localStorage.getItem("greeted" + room) || "";
let scene = null;
function drawScene() {
  if (!world?.complete || !scene?.canvas.isConnected) return;
  const { canvas, k, hero } = scene,
    w = canvas.clientWidth,
    h = canvas.clientHeight;
  if (!w || !h) return;
  const W = Math.round(300 * Math.max(1, w / 520)),
    H = Math.round((W * h) / w);
  if (canvas.width !== W || canvas.height !== H) Object.assign(canvas, { width: W, height: H });
  const [px, py] = coords()[k].map((n) => (n / 100) * 1254),
    x = clamp(px - W / 2, 0, 1254 - W),
    y = clamp(py - H * 0.66, 0, 1254 - H);
  const c = canvas.getContext("2d");
  c.imageSmoothingEnabled = false;
  c.drawImage(world, x, y, W, H, 0, 0, W, H);
  if (lifeCanvas) c.drawImage(lifeCanvas, x / 3, y / 3, W / 3, H / 3, 0, 0, W, H);
  hero.style.left = ((px - x) / W) * 100 + "%";
  hero.style.top = ((py - y) / H) * 100 + "%";
}
function landfall(k) {
  const start = greeted().split(":")[0] !== String(g.round);
  localStorage.setItem("greeted" + room, `${g.round}:${k}`);
  $("landfall")?.remove();
  if (!sheeted.matches || g.p.offer || !coords()[k]) return;
  const el = document.createElement("button");
  el.id = "landfall";
  el.type = "button";
  el.style.setProperty("--tone", tone(k));
  const motes = Array.from({ length: 18 }, (_, i) => `<i style="left:${Math.round(hash(i, 21) * 100)}%;top:${Math.round(38 + hash(i, 22) * 60)}%;animation-delay:${(-hash(i, 23) * 5).toFixed(2)}s;scale:${(0.6 + hash(i, 24)).toFixed(2)}"></i>`).join("");
  el.innerHTML = `<span class="view"><canvas></canvas><span class="hero">${walker(g.me)}</span></span><span class="motes">${motes}</span>
 <span class="words"><small>${start ? (g.round > 1 ? `Etappe ${g.round} beginnt` : "Deine Reise beginnt") : "Du erreichst"}</small><b>${loc(k)}</b><span class="rule">${sprite("gem", tone(k))}</span><em>${e(lore[k]?.[0] || "Ein unbekannter Ort.")}</em></span>`;
  document.body.appendChild(el);
  scene = { canvas: el.querySelector("canvas"), hero: el.querySelector(".hero"), k };
  drawScene();
  chime("reveal");
  const leave = () => {
    if (el.classList.contains("gone")) return;
    el.classList.add("gone");
    if (motion()) $("location")?.animate([{ translate: "0 75%" }, { translate: "0 0" }], { duration: 620, easing: "cubic-bezier(.2,.9,.3,1)" });
    setTimeout(() => el.remove(), motion() ? 520 : 0);
  };
  el.addEventListener("click", leave);
  setTimeout(leave, 4200);
}

/* ── A portal between the worlds ─────────────────────────────────── */
// Drawn pixel by pixel: a spinning spiral in the colour of the goal. The big one swallows the
// traveller and then the whole screen, until the new place shows in its middle.
const bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
function portal(box, k, big = false) {
  if (!motion() || !box?.width) return;
  const px = big ? Math.max(4, Math.round(Math.max(box.width, box.height) / 190)) : 3,
    W = Math.max(8, Math.round(box.width / px)),
    H = Math.max(8, Math.round(box.height / px));
  const el = document.createElement("canvas");
  el.className = "portal";
  el.width = W;
  el.height = H;
  el.style.cssText = `left:${box.left}px;top:${box.top}px;width:${box.width}px;height:${box.height}px`;
  document.body.appendChild(el);
  const ctx = el.getContext("2d"),
    img = ctx.createImageData(W, H),
    hex = tone(k),
    tint = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)),
    mix = (to, f) => tint.map((x) => Math.round(lerp(x, to, f)));
  const shades = [[8, 5, 20], mix(8, 0.72), mix(8, 0.4), tint, mix(255, 0.5), [255, 255, 250]];
  const time = big ? 2000 : 1100,
    start = performance.now(),
    cx = W / 2,
    cy = H * (big ? 0.46 : 0.5),
    base = Math.min(W, H) * (big ? 0.38 : 0.44),
    reach = (Math.hypot(W, H) / base) * 1.1;
  if (big) {
    const hero = document.createElement("div");
    hero.className = "portalhero";
    hero.innerHTML = walker(g.me);
    document.body.appendChild(hero);
    hero
      .animate(
        [
          { translate: "-50% 60%", scale: 1, rotate: "0deg", opacity: 0 },
          { translate: "-50% 20%", scale: 1, rotate: "0deg", opacity: 1, offset: 0.16 },
          { translate: "-50% 0%", scale: 1, rotate: "0deg", opacity: 1, offset: 0.32 },
          { translate: "-50% -50%", scale: 0, rotate: "680deg", opacity: 1, offset: 0.6 },
          { translate: "-50% -50%", scale: 0, rotate: "680deg", opacity: 0 },
        ],
        { duration: time, easing: "ease-in", fill: "both" },
      )
      .finished.then(() => hero.remove());
    $("app").animate([{ translate: "0" }, { translate: "-5px 2px" }, { translate: "4px -3px" }, { translate: "-3px 1px" }, { translate: "0" }], { duration: 380, delay: 1100 });
  }
  const frame = () => {
    const f = (performance.now() - start) / time;
    if (f >= 1 || !el.isConnected) return el.remove();
    const grow = clamp(f / 0.24),
      open = big
        ? f < 0.58
          ? grow * (1 + 0.18 * Math.sin(grow * Math.PI))
          : 1 + ((f - 0.58) / 0.2) ** 2 * reach
        : f < 0.68
          ? grow * (1 + 0.18 * Math.sin(grow * Math.PI))
          : (1 - f) / 0.32;
    const hole = big && f > 0.76 ? ((f - 0.76) / 0.24) ** 1.6 * reach : 0,
      dusk = big ? Math.round(170 * clamp(f * 6)) : 0,
      spin = f * (big ? 22 : 15);
    for (let y = 0, o = 0; y < H; y++)
      for (let x = 0; x < W; x++, o += 4) {
        const dx = (x - cx) / (base * 0.76),
          dy = (y - cy) / base,
          r = Math.hypot(dx, dy),
          R = r / Math.max(open, 0.001),
          dot = bayer[(y % 4) * 4 + (x % 4)] / 16;
        let shade = -1,
          alpha = 255;
        if (hole && r < hole) alpha = 0;
        else if (R <= 1) {
          const arm = 0.5 + 0.5 * Math.sin(3 * Math.atan2(dy, dx) - 6.5 * Math.log(r + 0.08) - spin);
          let light = arm * 0.62 + (R > 0.86 ? 0.55 : 0) + Math.max(0, 1 - r / 0.3) * 0.5;
          if (hole && r < hole + 0.14) light = 1;
          shade = clamp(Math.floor(light * 5 + dot * 0.9), 0, 5);
        } else if (R < 1.3 && dot < (1.3 - R) / 0.42) shade = 3;
        else alpha = dusk;
        img.data.set(shade < 0 ? [5, 6, 18, alpha] : [...shades[shade], alpha], o);
      }
    ctx.putImageData(img, 0, 0);
    requestAnimationFrame(frame);
  };
  frame();
}
function spot(k, share = 0.17) {
  const r = document.querySelector(".atlas")?.getBoundingClientRect(),
    at = coords()[k];
  if (!r?.width || !at) return null;
  const s = r.width * share;
  return { left: r.left + (at[0] / 100) * r.width - s / 2, top: r.top + (at[1] / 100) * r.height - s, width: s, height: s * 1.2 };
}
// Called after every update: whoever planeswalked steps through a portal.
function rifts(old, v) {
  if (!roams(old) || !roams(v)) return;
  for (const [id, t] of entries(v.players)) {
    const was = old.players[id];
    if (!was || was.loc === t.loc || !t.warp) continue;
    if (id === v.me && document.querySelector(".atlas"))
      portal({ left: 0, top: 0, width: innerWidth, height: innerHeight }, t.loc, true);
    else {
      portal(spot(was.loc), t.loc);
      setTimeout(() => roams(g) && portal(spot(t.loc), t.loc), 1300);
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
      r = atlas.closest(".stagebox").getBoundingClientRect();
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
 <p>Die Etappe ist zu Ende. Gebt die Karten an die Spielleitung zurück.</p></section>`;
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
