// Moving light on the world map: water, smoke, the lighthouse, clouds and mist.
// Everything is drawn on one small canvas, so it shares the map's pixel grid.
// The canvas survives redraws of the page and only runs while it is visible.
const LIFE = 418; // the map is 1254 px wide, one drawn pixel is 3 px
let lifeCanvas = null,
  water = [],
  lava = [],
  lifeLast = 0;
function enliven() {
  const slot = document.querySelector(".atlas > .life");
  if (!slot) return;
  if (!lifeCanvas) {
    lifeCanvas = document.createElement("canvas");
    lifeCanvas.width = lifeCanvas.height = LIFE;
    lifeCanvas.className = "life";
    lifeCanvas.setAttribute("aria-hidden", "true");
    survey();
    requestAnimationFrame(breathe);
  }
  slot.replaceWith(lifeCanvas);
}
// Find water and lava by colour, only where the map has some.
function survey() {
  const img = new Image();
  img.onload = () => {
    const c = document.createElement("canvas");
    c.width = c.height = LIFE;
    world = img;
    const x = c.getContext("2d", { willReadFrequently: true });
    x.drawImage(img, 0, 0, LIFE, LIFE);
    const d = x.getImageData(0, 0, LIFE, LIFE).data;
    const scan = (x0, y0, x1, y1, test, out, extra) => {
      for (let py = y0; py < y1; py++)
        for (let px = x0; px < x1; px++) {
          const i = (py * LIFE + px) * 4;
          if (test(d[i], d[i + 1], d[i + 2])) out.push({ x: px, y: py, ...extra });
        }
    };
    const blue = (r, g, b) => b > 105 && b - r > 48 && g > r;
    scan(105, 58, 208, 318, blue, water, { flow: true });
    scan(105, 362, 172, 418, blue, water, { flow: true });
    scan(312, 100, 418, 240, (r, g, b) => b > 78 && b - r > 40 && g > r * 1.5, water, { flow: false });
    scan(335, 330, 375, 418, (r, g, b) => b > 165 && r > 105, water, { flow: false });
    scan(0, 262, 130, 350, (r, g, b) => r > 215 && g > 70 && b < 110, lava);
    for (const [x0, y0, x1, y1] of homes) scan(x0, y0, x1, y1, lampAt, windows);
  };
  img.src = "/world.webp";
}
const hash = (x, y) => {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
};
function blob(c, x, y, rx, ry) {
  c.beginPath();
  c.ellipse(Math.round(x), Math.round(y), rx, ry, 0, 0, 7);
  c.fill();
}
function glow(c, x, y, r, rgb, a) {
  const f = c.createRadialGradient(x, y, 0, x, y, r);
  f.addColorStop(0, `rgba(${rgb},${a})`);
  f.addColorStop(1, `rgba(${rgb},0)`);
  c.fillStyle = f;
  c.fillRect(x - r, y - r, 2 * r, 2 * r);
}
function breathe(ms) {
  requestAnimationFrame(breathe);
  // Ten frames per second suit the pixel look and spare the battery.
  if (ms - lifeLast < 100 || document.hidden || !lifeCanvas.isConnected) return;
  lifeLast = ms;
  const c = lifeCanvas.getContext("2d");
  c.clearRect(0, 0, LIFE, LIFE);
  // Without motion the same picture simply stands still.
  const t = motion() ? ms / 1000 : 20;
  // Clouds throw slow shadows over the land.
  c.fillStyle = "rgba(4,8,24,.17)";
  for (let i = 0; i < 3; i++) {
    const x = ((t * (3 + i) + i * 190) % 620) - 100,
      y = 70 + i * 125;
    blob(c, x, y, 46, 15);
    blob(c, x + 34, y + 7, 38, 13);
    blob(c, x - 32, y + 8, 28, 10);
  }
  // Rivers run downhill, the sea and the moor only glitter.
  for (const w of water) {
    const h = hash(w.x, w.y);
    const s = w.flow
      ? Math.sin(w.y * 0.55 - t * 5 + hash(w.x, 1) * 6)
      : Math.sin(t * (0.8 + h) + h * 40);
    const limit = w.flow ? 0.72 : 0.93;
    if (s < limit || (w.flow && h < 0.45)) continue;
    c.fillStyle = `rgba(214,246,255,${(0.25 + ((s - limit) / (1 - limit)) * 0.45).toFixed(2)})`;
    c.fillRect(w.x, w.y, w.flow ? 1 : 2, 1);
  }
  for (const l of lava) {
    const s = Math.sin(t * 1.7 + l.y * 0.35 + hash(l.x, l.y) * 2);
    if (s < 0.3) continue;
    c.fillStyle = `rgba(255,232,140,${(s * 0.42).toFixed(2)})`;
    c.fillRect(l.x, l.y, 1, 1);
  }
  // Smoke and sparks above the volcano.
  for (let i = 0; i < 9; i++) {
    const a = (t * 0.09 + i / 9) % 1,
      x = 68 - a * 26 + Math.sin(a * 9 + i) * 4;
    c.fillStyle = `rgba(128,116,134,${(0.34 * Math.sin(a * Math.PI)).toFixed(2)})`;
    blob(c, x, 268 - a * 52, 4 + a * 12, 3 + a * 8);
  }
  for (let i = 0; i < 7; i++) {
    const a = (t * (0.28 + i * 0.03) + hash(i, 3)) % 1;
    c.fillStyle = `rgba(255,186,84,${(1 - a).toFixed(2)})`;
    c.fillRect(Math.round(69 + (hash(i, 7) - 0.5) * 44 * a), Math.round(272 - a * 46), 1, 1);
  }
  // The lighthouse sweeps the sea.
  c.save();
  c.beginPath();
  c.rect(306, 84, 112, 156);
  c.clip();
  c.translate(373, 125);
  c.scale(1, 0.42);
  c.rotate(t * 0.55);
  for (const side of [0, Math.PI]) {
    c.rotate(side);
    const f = c.createLinearGradient(0, 0, 105, 0);
    f.addColorStop(0, "rgba(150,255,240,.34)");
    f.addColorStop(1, "rgba(110,240,230,0)");
    c.fillStyle = f;
    c.beginPath();
    c.moveTo(4, 0);
    c.lineTo(105, -20);
    c.lineTo(105, 20);
    c.fill();
  }
  c.restore();
  glow(c, 373, 124, 16, "150,255,240", 0.3 + 0.12 * Math.sin(t * 2.2));
  // Fires breathe: gate of Koilos, castle, hollow tree, arena, sphinx.
  const fires = [[182, 361, 30, 0.3], [211, 65, 10, 0.3], [69, 76, 11, 0.3], [308, 230, 8, 0.35], [326, 230, 8, 0.35], [316, 78, 8, 0.35], [343, 78, 8, 0.35]];
  fires.forEach(([x, y, r, a], i) =>
    glow(c, x, y, r, "255,164,72", a * (0.65 + 0.35 * Math.sin(t * (2 + i * 0.37) + i * 2))),
  );
  // Mist creeps over the moor.
  c.fillStyle = "rgba(214,190,255,.075)";
  c.save();
  c.beginPath();
  c.rect(276, 285, 142, 133);
  c.clip();
  for (let i = 0; i < 6; i++)
    blob(c, 262 + ((t * (2.2 + i * 0.5) + i * 57) % 190), 306 + i * 19 + Math.sin(t * 0.4 + i) * 3, 34, 6);
  c.restore();
  nightLights(c, t);
  mist(c, t);
  // Now and then a few birds cross the sky.
  const fly = (t % 34) / 20;
  if (fly < 1)
    for (let i = 0; i < 4; i++) {
      const x = Math.round(fly * 460 - 20 - i * 8),
        y = Math.round(212 - fly * 92 + (i % 2) * 6 + Math.sin(t * 2 + i) * 2),
        wing = Math.sin(t * 9 + i) > 0 ? -1 : 0;
      c.fillStyle = "#0c1020";
      c.fillRect(x, y, 1, 1);
      c.fillRect(x - 1, y + wing, 1, 1);
      c.fillRect(x + 1, y + wing, 1, 1);
    }
  drawVista(t);
}
