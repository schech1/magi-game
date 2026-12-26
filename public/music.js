// The score of Funkenreise. Runs as a worker: it gets the name of a piece, plays it on instruments made of plain
// arithmetic and sends the finished sound back. No recordings, so there is nothing to download.
// A note is [start in beats, length in beats, pitch, loudness].
const RATE = 32000; // what a Super Nintendo used
const STEPS = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function hz(name) {
  const n = STEPS[name[0]] + (name[1] === "#") - (name[1] === "b") + 12 * (+name.at(-1) + 1);
  return 440 * 2 ** ((n - 69) / 12);
}
function dice(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// Struck or plucked: every overtone [multiple, loudness, seconds to fade] dies away on its own.
function struck(f, secs, parts, attack) {
  const n = Math.floor(secs * RATE),
    out = new Float32Array(n);
  for (const [mult, amp, fade] of parts) {
    const w = (2 * Math.PI * f * mult) / RATE;
    if (w > 2.6) continue;
    for (let i = 0; i < n; i++) out[i] += amp * Math.exp(-i / (fade * RATE)) * Math.sin(w * i);
  }
  const k = Math.max(1, Math.floor(attack * RATE)),
    end = Math.min(n, Math.floor(0.05 * RATE));
  for (let i = 0; i < k; i++) out[i] *= i / k;
  for (let i = 0; i < end; i++) out[n - 1 - i] *= i / end;
  return out;
}
const SIZE = 2048;
const wave = (parts) => Float32Array.from({ length: SIZE }, (_, i) => parts.reduce((sum, [m, a]) => sum + a * Math.sin((2 * Math.PI * m * i) / SIZE), 0));
const waves = {
  flute: wave([[1, 1], [2, 0.28], [3, 0.09], [4, 0.03]]),
  strings: wave([1, 2, 3, 4, 5, 6, 7].map((m) => [m, m ** -1.7])),
  bass: wave([[1, 1], [2, 0.35], [3, 0.12]]),
  reed: wave([[1, 0.6], [2, 0.5], [3, 0.55], [4, 0.2], [5, 0.3], [6, 0.08], [7, 0.12]]),
  choir: wave([[1, 1], [2, 0.3], [3, 0.12]]),
};
// Blown or bowed: swells, stays and fades.
function held(f, secs, table, { attack, release, vibrato = 0, breath = 0, detune = 0 }) {
  const n = Math.floor((secs + release) * RATE),
    body = Math.floor(secs * RATE),
    step = (f * SIZE) / RATE,
    rng = dice(Math.floor(f * 10)),
    out = new Float32Array(n);
  let p = 0, q = 700, soft = 0;
  for (let i = 0; i < n; i++) {
    const t = i / RATE;
    let env = Math.min(1, t / attack) * (i < body ? 1 : Math.max(0, 1 - (i - body) / (release * RATE)));
    env = env * env * (3 - 2 * env);
    const s = step * (1 + vibrato * Math.min(1, Math.max(0, t - 0.25) / 0.5) * Math.sin(33 * t));
    p = (p + s) % SIZE;
    let x = table[p | 0];
    if (detune) {
      q = (q + s * (1 + detune)) % SIZE;
      x = (x + table[q | 0]) / 2;
    }
    if (breath) x += breath * (soft += 0.25 * (rng() * 2 - 1 - soft));
    out[i] = x * env;
  }
  return out;
}
function drum(secs, high, low, click) {
  const rng = dice(5);
  let phase = 0;
  return Float32Array.from({ length: Math.floor(secs * RATE) }, (_, i) => {
    const t = i / RATE;
    phase += (2 * Math.PI * (low + (high - low) * Math.exp(-t / 0.03))) / RATE;
    return Math.sin(phase) * Math.exp(-t / (secs / 5)) + click * (rng() * 2 - 1) * Math.exp(-t / 0.012);
  });
}
// A nylon string: a burst of noise runs in a loop as long as the tone and loses its edge.
function string(f, secs, edge) {
  const n = Math.floor(secs * RATE),
    span = RATE / f - 0.5, // averaging two neighbours costs half a step
    whole = Math.floor(span),
    part = span - whole,
    rng = dice(Math.floor(f * 7)),
    out = new Float32Array(n),
    pick = Math.max(1, Math.floor(whole * 0.17)); // near the bridge, that makes it bite
  let soft = 0;
  const burst = Float32Array.from({ length: whole + 2 }, () => (soft += edge * (rng() * 2 - 1 - soft)));
  const at = (i) => (i < 0 ? 0 : out[i]);
  for (let i = 0; i < n; i++) {
    const a = at(i - whole) * (1 - part) + at(i - whole - 1) * part,
      b = at(i - whole - 1) * (1 - part) + at(i - whole - 2) * part;
    out[i] = 0.497 * (a + b) + (i < burst.length ? burst[i] - (i >= pick ? burst[i - pick] : 0) : 0);
  }
  for (let i = 0; i < 1200; i++) out[n - 1 - i] *= i / 1200;
  return out;
}
// Lets only what lies around a frequency pass. The frequency may move while it sounds.
function narrow(x, freq, width, gain, out) {
  let y1 = 0, y2 = 0, x1 = 0, x2 = 0;
  for (let i = 0; i < x.length; i++) {
    const w = (2 * Math.PI * freq(i / x.length)) / RATE,
      alpha = (Math.sin(w) * width) / freq(i / x.length) / 2,
      y = (alpha * (x[i] - x2) + 2 * Math.cos(w) * y1 - (1 - alpha) * y2) / (1 + alpha);
    x2 = x1; x1 = x[i];
    y2 = y1; y1 = y;
    out[i] += gain * y;
  }
}
// Three pairs of hands, never quite together.
function clap() {
  const n = Math.floor(0.16 * RATE),
    rng = dice(3),
    raw = new Float32Array(n),
    out = new Float32Array(n);
  for (const start of [0, 0.009, 0.021]) for (let i = Math.floor(start * RATE); i < n; i++) raw[i] += (rng() * 2 - 1) * Math.exp(-(i / RATE - start) / (start > 0.02 ? 0.028 : 0.005));
  narrow(raw, () => 1350, 900, 1, out);
  narrow(raw, () => 2600, 1500, 0.6, out);
  return out;
}
// Small throats: a rough buzz through two or three moving formants. from and to are the vowels.
const vowels = { e: [700, 2350, 3200], i: [400, 2900, 3700], a: [980, 1750, 3300], u: [430, 1100, 2900] };
function shout(f, secs, from, to, bend, voices) {
  const n = Math.floor(secs * RATE),
    out = new Float32Array(n),
    rng = dice(Math.floor(f));
  for (let v = 0; v < voices; v++) {
    const own = f * (1 + (v - (voices - 1) / 2) * 0.13),
      late = v * 0.014,
      raw = new Float32Array(n);
    let phase = 0, rough = 0;
    for (let i = 0; i < n; i++) {
      const t = i / RATE - late,
        x = t / (secs - late);
      if (t < 0) continue;
      rough += 0.02 * (rng() * 2 - 1 - rough);
      phase += (own * bend(x) * (1 + rough * 0.9)) / RATE;
      const buzz = 1 - 2 * (phase % 1),
        crack = 0.75 + 0.25 * Math.sign(Math.sin(Math.PI * phase)), // every other pulse weaker, that is the rasp
        voice = Math.min(1, Math.max(0, (t - 0.03) / 0.025)) * Math.min(1, (1 - x) / 0.35),
        air = Math.exp(-(((t - 0.025) / 0.025) ** 2)) * 0.9 + 0.12 * voice;
      raw[i] = buzz * crack * voice + (rng() * 2 - 1) * air;
    }
    vowels[from].forEach((start, k) => narrow(raw, (x) => start + (vowels[to][k] - start) * Math.min(1, x * 1.4), [170, 260, 380][k], [1, 0.8, 0.45][k], out));
  }
  return out.map((x) => x / Math.sqrt(voices));
}
const instruments = {
  guitar: (f) => string(f, 1.1, 0.75),
  strum: (f) => string(f, 0.75, 0.5),
  boom: () => drum(0.75, 150, 46, 0.25),
  clap,
  hey: (f) => shout(f, 0.34, "e", "i", (x) => 1.12 - 0.3 * x, 4), // the whole gang
  ha: (f) => shout(f, 0.24, "a", "a", (x) => 1.1 - 0.35 * x, 3),
  yip: (f) => shout(f, 0.62, "i", "a", (x) => (x < 0.55 ? 0.8 + 1.1 * x : 1.4 - 1.3 * (x - 0.55)) * (1 + 0.05 * Math.sin(60 * x)), 1), // one of them cannot hold back
  harp(f) {
    const low = Math.min(1.6, Math.max(0.5, Math.sqrt(330 / f)));
    return struck(f, 2.6, [[1, 1, 0.75 * low], [2, 0.42, 0.45 * low], [3, 0.22, 0.28 * low], [4, 0.1, 0.18], [5, 0.06, 0.12]], 0.004);
  },
  bell: (f) => struck(f, 2.4, [[1, 1, 0.7], [2, 0.12, 0.5], [4, 0.3, 0.22], [6.7, 0.07, 0.07]], 0.002),
  glass: (f) => struck(f, 3.4, [[1, 1, 1.1], [1.003, 0.6, 1.1], [2.32, 0.35, 0.6], [4.25, 0.22, 0.25], [6.63, 0.1, 0.08]], 0.002),
  tick: (f) => struck(f, 0.12, [[1, 1, 0.012], [1.52, 0.7, 0.008], [2.7, 0.4, 0.004]], 0.0005),
  flute: (f, s) => held(f, s, waves.flute, { attack: 0.07, release: 0.16, vibrato: 0.0045, breath: 0.05 }),
  reed: (f, s) => held(f, s, waves.reed, { attack: 0.014, release: 0.045 }),
  strings: (f, s) => held(f, s, waves.strings, { attack: 0.55, release: 0.8, vibrato: 0.0015, detune: 0.0035 }),
  choir: (f, s) => held(f, s, waves.choir, { attack: 0.5, release: 1.3, vibrato: 0.005, detune: 0.004 }),
  bass: (f, s) => held(f, s, waves.bass, { attack: 0.03, release: 0.35 }),
};
const lasting = ["flute", "reed", "strings", "choir", "bass"]; // the others ring as long as they like
// Loudness, place between left and right, share sent to the hall.
const mix = {
  harp: [0.26, -0.25, 0.35], bell: [0.18, 0.3, 0.5], glass: [0.2, 0.1, 0.6], tick: [0.2, 0.35, 0.4],
  flute: [0.28, 0.12, 0.45], reed: [0.17, -0.1, 0.2], strings: [0.085, 0, 0.5], choir: [0.09, 0, 0.7],
  guitar: [0.5, 0.15, 0.22], strum: [0.17, -0.3, 0.18], boom: [0.52, 0, 0.14], clap: [0.85, 0.35, 0.3], hey: [0.95, -0.1, 0.3], ha: [1.3, 0.4, 0.3], yip: [0.65, -0.5, 0.45],
  bass: [0.2, 0, 0.1],
};
function reverb(x, turns, combs) {
  const n = x.length,
    out = new Float32Array(n);
  let sum = new Float32Array(n * turns);
  for (const d of combs) {
    const buf = new Float32Array(d);
    let k = 0, low = 0;
    for (let i = 0; i < sum.length; i++) {
      const y = buf[k];
      low += 0.65 * (y - low);
      buf[k] = x[i % n] + low * 0.8;
      sum[i] += y;
      if (++k === d) k = 0;
    }
  }
  for (const d of [163, 557]) {
    const buf = new Float32Array(d);
    let k = 0;
    for (let i = 0; i < sum.length; i++) {
      const y = buf[k];
      buf[k] = sum[i] + y * 0.5;
      sum[i] = y - 0.5 * buf[k];
      if (++k === d) k = 0;
    }
  }
  out.set(sum.subarray(n * (turns - 1)));
  return out;
}
function perform({ parts, bpm, beats, loop, tail = 0, drive = 0 }) {
  const beat = 60 / bpm,
    n = Math.round((beats * beat + tail) * RATE),
    sides = [new Float32Array(n), new Float32Array(n)],
    hall = new Float32Array(n),
    rng = dice(7),
    tones = new Map();
  for (const [kind, notes] of Object.entries(parts)) {
    const [vol, pan, wet] = mix[kind],
      l = Math.cos(((pan + 1) * Math.PI) / 4),
      r = Math.sin(((pan + 1) * Math.PI) / 4),
      loose = kind === "harp"; // a harpist is no machine
    for (const [start, length, name, loud] of notes) {
      const key = kind + name + (lasting.includes(kind) ? length : "");
      if (!tones.has(key)) tones.set(key, instruments[kind](hz(name), length * beat));
      const tone = tones.get(key),
        at = Math.floor((start * beat + (loose ? rng() * 0.012 : 0)) * RATE),
        gain = vol * loud * (loose ? 0.9 + rng() * 0.15 : 1);
      for (let i = 0; i < tone.length; i++) {
        let k = at + i;
        if (k >= n) {
          if (!loop) break;
          k %= n; // what rings past the end sounds at the beginning
        }
        const v = tone[i] * gain;
        sides[0][k] += v * l;
        sides[1][k] += v * r;
        hall[k] += v * wet;
      }
    }
  }
  let top = 0;
  [[1187, 1319, 1427, 1559], [1201, 1291, 1453, 1543]].forEach((combs, j) => {
    const wet = reverb(hall, loop ? 2 : 1, combs),
      side = sides[j],
      fade = loop ? 0 : Math.floor(0.6 * RATE);
    for (let i = 0; i < n; i++) side[i] += 0.16 * wet[i];
    for (let i = 0; i < fade; i++) side[n - 1 - i] *= i / fade;
    for (const v of side) top = Math.max(top, Math.abs(v));
  });
  // drive presses the peaks down, so the whole piece gets louder and rougher
  for (const side of sides) for (let i = 0; i < n; i++) side[i] = drive ? (0.7 * Math.tanh((drive * side[i]) / top)) / Math.tanh(drive) : (side[i] * 0.7) / top;
  return sides;
}
// A melody as "A4:2 D5:1", "-" is a rest.
function line(text, start = 0, loud = 1) {
  let t = start;
  return text.trim().split(/\s+/).flatMap((word) => {
    const [name, length] = word.split(":"),
      at = t;
    t += +length;
    return name === "-" ? [] : [[at, +length * 0.97, name, loud]];
  });
}
const lift = (name, n) => name.slice(0, -1) + (+name.at(-1) + n);
const chords = {
  Dm: "D2 D3 A3 D4 F4", Bb: "Bb1 Bb2 F3 Bb3 D4", F: "F2 F3 A3 C4 F4", C: "C2 C3 G3 C4 E4", CE: "E2 E3 G3 C4 E4", Gm: "G2 G2 D3 Bb3 D4",
  A: "A1 A2 E3 A3 C#4", Asus: "A1 A2 E3 A3 D4", FA: "A2 A2 F3 A3 C4", D: "D2 D3 A3 D4 F#4", BbM: "Bb1 Bb2 F3 A3 D4",
};
const chord = (name) => chords[name].split(" ");
// The theme of the journey in D minor, and its hopeful middle in F major.
const THEME = "A4:2 D5:1  F5:1.5 E5:.5 D5:1  C5:2 A4:1  G4:2 A4:.5 C5:.5";
const FIRST = THEME + " D5:2 F5:1  A5:1.5 G5:.5 F5:1  G5:1 F5:1 D5:1  E5:2 C#5:1";
const HOPE = "C5:1 F5:1 A5:1  G5:2 E5:1  F5:1.5 E5:.5 D5:1  D5:2 C5:.5 D5:.5  C5:1 F5:1 A5:1  C6:1.5 Bb5:.5 G5:1  Bb5:1 A5:.5 G5:.5 D5:1  E5:2 A4:1";
const LAST = THEME + " Bb4:1 D5:1 G5:1  E5:2 C#5:1  D5:3  F#5:2.5 -:.5";
const WAY = ["Dm Bb F C Dm Bb Gm A", "F CE Dm Bb FA C Gm A"].map((x) => x.split(" ")); // chords of FIRST and HOPE
const pieces = {
  // Title: a slow waltz.
  title() {
    const order = ["Dm", "BbM", "Gm", "Asus", ...WAY[0], ...WAY[1], ..."Dm Bb F C Gm A Dm D BbM C Dm A".split(" ")];
    const harp = [], strings = [], bass = [], bell = [];
    order.forEach((name, bar) => {
      const [low, a, b, c, d] = chord(name),
        t = bar * 3,
        bright = bar >= 12 && bar < 20;
      [a, b, c, d, c, b].forEach((x, j) => harp.push([t + j * 0.5, 1, x, (j ? 0.7 : 0.95) * (bar < 4 ? 0.85 : 1)]));
      if (bar >= 4) {
        bass.push([t, 2.6, low, bar < 28 ? 0.8 : 0.6]);
        for (const x of [b, c, d]) strings.push([t, 3, x, bright ? 1.15 : 0.7]);
      }
      if (bright && bar % 2 === 0) bell.push([t, 1, lift(d, 2), 0.7], [t + 1.5, 1, lift(c, c.at(-1) === "3" ? 3 : 2), 0.5]);
      if (bar < 4 || bar >= 28) bell.push([t + 1, 1, lift(d, 1), 0.55]);
    });
    return { bpm: 90, beats: 96, loop: true, parts: { harp, strings, bass, bell, flute: [...line(FIRST, 12, 0.85), ...line(HOPE, 36), ...line(LAST, 60, 0.8)] } };
  },
  // Teferi's whirl: the theme of the title runs backwards while a clock ticks once a second.
  whirl() {
    const harp = [], choir = [], bass = [], tick = [], bell = [];
    [...[...WAY[0]].reverse(), ...[...WAY[1]].reverse()].forEach((name, bar) => {
      const [low, a, b, c, d] = chord(name),
        t = bar * 3,
        run = [b, c, d, lift(b, 1), lift(c, 1)]; // five notes against the beat of four, so the whirl never settles
      for (let j = 0; j < 12; j++) harp.push([t + j / 4, 1, run[(bar * 12 + j) % 5], j % 4 ? 0.42 : 0.6]);
      bass.push([t, 2.7, low, 0.6]);
      for (const x of [a, b, c, d]) choir.push([t, 2.8, x, 0.8]);
    });
    for (let t = 0; t < 48; t++) tick.push([t, 0.1, t % 2 ? "A6" : "D7", 0.8]);
    const back = (text, start) => {
      const notes = line(text);
      return notes.map(([t, n, name]) => [start + 24 - t - n / 0.97, n, name, 0.8]).reverse();
    };
    const melody = [...back(FIRST, 0), ...back(HOPE, 24)];
    for (const [t, n, name, loud] of melody) bell.push([t, n, lift(name, 1), loud], [t + 0.75, n, lift(name, 1), loud * 0.3]); // with an echo
    return { bpm: 60, beats: 48, loop: true, parts: { harp, choir, bass, tick, bell } };
  },
  // Goblin race: a Spanish guitar in goblin hands. One quick beat is half a beat of the war drum (race.BEAT), the loop is as long as the race.
  race() {
    const shapes = { A: "A2 E3 A3 C#4 E4", Bb: "Bb2 F3 Bb3 D4 F4", Dm: "A2 D3 A3 D4 F4", C: "C3 E3 G3 C4 E4" },
      roots = { A: "A1 E2", Bb: "Bb1 F2", Dm: "D2 A1", C: "C2 G1" },
      order = "A Bb A A Dm C Bb A Dm C Bb A Bb A Bb A".split(" ");
    const strum = [], bass = [], boom = [], claps = [];
    // Down the strings the low one sounds first, up the high one.
    const hit = (t, name, loud, up) => {
      const strings = shapes[name].split(" ");
      (up ? strings.reverse().slice(0, 4) : strings).forEach((x, j) => strum.push([t + j * 0.022, 1, x, loud]));
    };
    order.forEach((name, bar) => {
      const t = bar * 4,
        [root, fifth] = roots[name].split(" "),
        stop = bar === 3 || bar === 15, // everybody falls silent but the drum and the goblins
        wild = bar >= 8;
      const at = (beat) => (bar === 14 && beat >= 2 ? "C" : name);
      if (stop) for (const beat of [0, 1, 2]) hit(t + beat, name, beat ? 0.9 : 1.1);
      else {
        [[0, 1.1], [0.5, 0.5, 1], [1, 0.4], [1.5, 1.05], [2, 0.45, 1], [2.5, 0.5], [3, 1], [3.5, 0.6, 1]].forEach(([b, loud, up]) => hit(t + b, at(b), loud, up)); // three, three, two
        if (bar % 2 || wild) for (const b of [3.25, 3.75]) hit(t + b, at(b), 0.75, b === 3.75); // fingers rolling over the strings
      }
      bass.push([t, 0.9, root, 1.1], ...(stop ? [] : [[t + 1.5, 0.9, root, 0.9], [t + 3, 0.7, bar === 14 ? roots.C.split(" ")[0] : fifth, 0.9]]));
      boom.push([t, 1, "C2", 1.1], [t + 2, 1, "C2", 0.9], ...(wild ? [[t + 1.5, 1, "C2", 0.6], [t + 3.5, 1, "C2", 0.6]] : [[t + 3.5, 1, "C2", 0.45]]));
      if (stop) boom.push(...[3, 3.25, 3.5, 3.75].map((b, j) => [t + b, 1, "C2", 0.55 + j * 0.13]));
      for (const [b, loud] of [[1, 1], [3, 1], ...(bar >= 4 && !stop ? [[0.5, 0.5], [2.5, 0.55]] : []), ...(wild && !stop ? [[1.5, 0.45], [2, 0.5], [3.5, 0.6]] : [])]) claps.push([t + b, 1, "C5", loud]);
    });
    const run = (chain) => chain.split(" ").map((x) => x + ":.25").join(" ");
    const guitar = line(`A3:.5 Bb3:.5 C#4:.5 D4:.5 ${run("E4 F4 E4 D4")} C#4:.5 Bb3:.5  D4:.5 F4:.5 Bb4:.5 A4:.5 ${run("G4 A4 G4 F4")} E4:.5 D4:.5
      C#4:.5 E4:.5 G4:.5 E4:.5 ${run("F4 G4 F4 E4 D4 C#4 Bb3 C#4")}  A3:1 A4:1 A3:1 -:1
      A4:.5 D5:.5 F5:.5 ${run("E5 D5")} A4:.5 D5:.5 F5:1  G4:.5 C5:.5 E5:.5 ${run("D5 C5")} G4:.5 C5:.5 E5:1
      F4:.5 Bb4:.5 D5:.5 ${run("C5 Bb4")} F4:.5 Bb4:.5 D5:.5 E5:.5  C#5:.5 ${run("D5 C#5")} Bb4:.5 A4:.5 ${run("E4 F4 G4 A4 Bb4 C#5 D5 E5")}
      ${run("D5 E5 F5 G5")} A5:.5 F5:.5 ${run("D5 E5 F5 G5")} A5:1  ${run("C5 D5 E5 F5")} G5:.5 E5:.5 ${run("C5 D5 E5 F5")} G5:1
      ${run("Bb4 C5 D5 E5")} F5:.5 D5:.5 ${run("F5 E5 D5 C5")} Bb4:1  ${run("A4 Bb4 C#5 D5")} E5:.5 C#5:.5 ${run("E5 D5 C#5 Bb4")} A4:1
      ${run("F5 E5 F5 E5 D5 E5 D5 C5 Bb4 C5 Bb4 A4 G4 A4 Bb4 D5")}  ${run("C#5 D5 C#5 Bb4 A4 Bb4 A4 G4 E4 F4 G4 A4 Bb4 C#5 D5 E5")}
      ${run("F5 F5 F5 F5")} D5:.5 F5:.5 ${run("G5 G5 G5 G5")} E5:.5 G5:.5  A5:1 A4:1 A3:1 -:1`);
    const reed = guitar.filter(([t]) => t >= 32 && t < 48).map(([t, n, name]) => [t, n, lift(name, -1), 0.5]); // a shawm joins in
    const hey = [[7, 1, "D4", 0.9], [13, 1, "D4", 1], [15, 1, "E4", 1.1], [31, 1, "D4", 1], [39, 1, "D4", 0.9], [47, 1, "E4", 1], [55, 1, "D4", 0.9], [61, 1, "D4", 1], [63, 1, "F4", 1.2]];
    const ha = [[21, 1, "A3", 0.8], [23, 1, "A3", 0.8], [35, 1, "A3", 0.8], [43, 1, "Bb3", 0.8], [51, 1, "A3", 0.8], [57, 1, "A3", 0.9], [59, 1, "C4", 1]];
    const yip = [[17.5, 1, "A4", 0.9], [33, 1, "C5", 1], [48.5, 1, "B4", 1], [53, 1, "G4", 0.8]];
    return { bpm: 60 / 0.35, beats: 64, loop: true, drive: 1.6, parts: { guitar, strum, bass, boom, clap: claps, reed, hey, ha, yip } };
  },
  // A glittering card: two dark chords, then a light comes on in D major.
  reward: () => ({
    bpm: 96, beats: 5, tail: 1.4,
    parts: {
      harp: [..."Bb2 F3 Bb3 D4 C3 G3 C4 E4".split(" ").map((x, j) => [j / 4, 1, x, 0.8 + 0.04 * j]), ..."D3 A3 D4 F#4 A4 D5".split(" ").map((x, j) => [2 + j / 8, 2, x, 0.95])],
      flute: line("D5:.5 F5:.5 E5:.5 G5:.5 F#5:.75 A5:2.25", 0, 0.8),
      strings: [...["F3", "Bb3", "D4"].map((x) => [0, 1, x, 0.8]), ...["G3", "C4", "E4"].map((x) => [1, 1, x, 0.9]), ...["A3", "D4", "F#4"].map((x) => [2, 2.6, x, 1])],
      bass: [[0, 0.9, "Bb1", 0.7], [1, 0.9, "C2", 0.7], [2, 2.6, "D2", 0.8]],
      bell: [[2.75, 1, "D6", 0.8], [3, 1, "F#6", 0.6], [3.25, 1, "A6", 0.5]],
    },
  }),
  // A foil: star dust, high and quickly gone.
  foil: () => ({
    bpm: 60, beats: 0.6, tail: 1.3,
    parts: { bell: "A6 D7 F#6 E7 B6 A7 D7 F#7".split(" ").map((x, j) => [j * 0.065 + (j % 3) * 0.012, 1, x, 0.95 - j * 0.09]) },
  }),
  // The Sol Grail: a finger strikes the rim twice, then the cup begins to sing.
  grail: () => ({
    bpm: 60, beats: 3.4, tail: 1.5,
    parts: {
      glass: [[0, 1, "A5", 0.9], [0.45, 1, "E6", 1], [2.3, 1, "C#7", 0.35]],
      choir: ["A3", "E4", "A4", "C#5", "B5"].map((x, j) => [0.8 + j * 0.13, 2.2 - j * 0.13, x, 1.2]),
      bass: [[0.8, 2.2, "A2", 0.4]],
      harp: "A4 C#5 E5 A5 B5 C#6 E6".split(" ").map((x, j) => [1.1 + j * 0.11, 1, x, 0.42]),
    },
  }),
};
if (typeof WorkerGlobalScope !== "undefined")
  onmessage = ({ data: name }) => {
    const [left, right] = perform(pieces[name]());
    postMessage({ name, rate: RATE, left, right }, [left.buffer, right.buffer]);
  };
