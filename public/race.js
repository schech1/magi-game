// Grenzo's goblin race: bets, a drum to tap and four chariots on one small canvas.
// The canvas survives redraws of the page. Its clock is taken from the server once per race, so the beat never jumps.
const runners = ["Rote Mütze", "Hörnerhelm", "Augenklappe", "Federbusch"];
const teamColors = ["#fc6756", "#6db9ff", "#83dc81", "#ffcb5c"];
const runnerLong = ["mit der roten Mütze", "mit dem Hörnerhelm", "mit der Augenklappe", "mit dem Federbusch"];
const TW = 192,
  TH = 128,
  BANG = 19.5; // seconds after the start when the last race goes wrong
let race = { go: 0, start: 0, taps: {}, beat: -1, sent: 0, at: [], hop: [], bang: false },
  track = null,
  raceState = "";
const raceArt = {};
const artOf = (name) => {
  if (!raceArt[name]) {
    raceArt[name] = new Image();
    raceArt[name].src = "/" + name + ".webp";
  }
  return raceArt[name].complete && raceArt[name].naturalWidth ? raceArt[name] : null;
};
// Seconds since the start, negative during the countdown.
function raceTime() {
  const r = g.race;
  if (!r?.go) return -99;
  if (race.go !== r.go) race = { go: r.go, start: performance.now() - (serverNow() - r.go) * 1000, taps: {}, beat: -1, sent: 0, at: [], hop: [], bang: false };
  return (performance.now() - race.start) / 1000;
}
function racePhase() {
  const r = g.race,
    t = raceTime();
  return r.settled ? "result" : !r.go ? "bet" : t < 0 ? "ready" : t < r.cheer ? "run" : "home";
}
const runnerFace = (n) => `<img class="runner" src="/racer${n}.webp" width="112" height="112" alt="">`;
const prizeName = (i) => e(g.cards[i]?.name_de || g.cards[i]?.name || "");
function racePage() {
  const r = g.race,
    phase = racePhase(),
    playing = g.p && !g.p.out,
    mine = playing ? r.bets[g.me] : undefined,
    fan = mine >= 0,
    won = r.won.includes(g.me);
  const lines = {
    bet: r.mystery
      ? "Das letzte Rennen. Ich habe die Strecke persönlich präpariert. Zu eurer Sicherheit, versteht sich."
      : "Vier Wagen, vier Wildschweine, ein Ziel. Setzt, bevor die Fahrer begreifen, worauf sie sich eingelassen haben.",
    ready: "Die Wetten sind geschlossen. Bitte nicht füttern.",
    run: "Und los! Wer stürzt, wird von mir persönlich wieder aufgestellt. Lebendig oder nicht.",
    home: "Das Ziel! Bremsen haben wir leider keine.",
  };
  let line = lines[phase],
    title = "Grenzos Goblinrennen",
    body = "";
  if (phase === "bet") {
    const prize = r.prize.map(prizeName).join(" und ");
    if (playing && mine === undefined)
      body = `<div class="runners">${runners.map((name, n) => `<button type="button" style="--team:${teamColors[n]}" data-action="bet" data-body='{"runner":${n}}'>${runnerFace(n)}<b>${name}</b></button>`).join("")}</div>
 <p class="deal">${g.p.coins ? `Setze 1 Treasure. Gewinnt dein Goblin, bekommst du <b>3 Treasure</b>.` : "Ohne Treasure feuerst du nur für die Ehre an."}${prize && g.p.coins ? `<br>Wer von den Gewinnern am besten trommelt, bekommt dazu <b>${prize}</b>.` : ""}</p>
 <div class="commands centered">${btn("Nur zuschauen", "bet", { runner: -1 })}</div>`;
    else body = `${fan ? `<p class="call">Dein Goblin: <b>${runners[mine]}</b></p>` : ""}<p class="deal">${r.placed.length} von ${Object.values(g.players).filter((x) => !x.out).length} haben gewählt.${prize && !playing ? `<br>Hauptpreis: <b>${prize}</b>` : ""}</p>`;
  } else if (phase === "result") {
    if (r.blast) {
      title = "Ein bedauerlicher Unfall";
      line = "Vier frische Seelen, und keine davon verlangt Lohn. Wie furchtbar. Ich hatte es wochenlang geplant.";
      body = `<p class="deal">Niemand gewinnt, am wenigsten die Fahrer.</p>`;
    } else {
      const first = r.order[0];
      title = runners[first] + " gewinnt!";
      line = first === r.fav ? "Genau wie ich es gesagt habe. Mir hört nur nie jemand zu." : "Das war nicht vorgesehen. Ich werde mit dem Wildschwein sprechen müssen.";
      const names = r.won.map((i) => who(i)).join(", ");
      body = `<div class="podium">${runnerFace(first)}</div>
 ${playing && r.paid.includes(g.me) ? `<p class="call ${won ? "now" : ""}">${won ? `Du gewinnst 3 ${sprite("gold")}` : "Dein Treasure gehört jetzt Grenzo."}</p>` : ""}
 <p class="deal">${names ? `Richtig getippt: ${names}` : "Niemand hat auf ihn gesetzt."}</p>
 ${r.champion ? `<div class="trophy">${r.prize.map((i) => mini(i, "", true)).join("")}<p>Am besten getrommelt: <b>${who(r.champion)}</b></p></div>` : ""}`;
    }
  } else if (fan && phase !== "home")
    body = `<button type="button" class="wardrum" data-drum aria-label="Trommeln"><i class="ring"></i><i class="rim"></i><b id="drumword"></b></button>
 <p class="deal">Tippe auf die Trommel, wenn sich der Ring schließt.</p>`;
  else if (fan) body = `<p class="call">Dein Goblin: <b>${runners[mine]}</b></p>`;
  return `<main class="racing"><section class="frame"><small class="kicker">Shiv · Grenzos Rennbahn</small><h2>${title}</h2>
 <div class="racetrack"><i class="racecanvas"></i><b class="starter" data-count></b></div>
 <p class="flavor">„${line}“</p>${body}</section>${g.admin ? `<div class="commands centered">${phaseButton()}</div>` : ""}</main>`;
}
// Grenzo between two races, in Shiv.
function grenzoPage() {
  const q = g.quests.find((x) => x.key === "grenzo");
  return `<img class="guff" src="/grenzo.webp" width="288" height="192" alt="Grenzo, ein alter Goblin mit Schlüsselbund und grüner Seelenflamme, grinst vor seinen Kerkerzellen">
 <h3>Grenzo</h3><small>Nach der Reise lässt er vier Goblins um die Wette fahren</small>
 ${g.grenzo.map((t) => `<p class="flavor">„${e(t)}“</p>`).join("")}
 ${q ? `<p class="deal">Unten im <b>Verlies</b> sitzen seine Rennfahrer bis zum nächsten Start. Was er ihnen abgenommen hat, verletzt oder zerstört. Du siehst zwei Zauber und behältst einen.</p><div class="commands">${rich("Ins Verlies steigen " + orbs(q.cost), "take", { key: "grenzo" }, "primary", g.p.ap < q.cost)}</div>` : ""}`;
}
// Where a chariot should be. While nobody knows the winner it only sways, then it runs for its rank.
function place(n, t) {
  const r = g.race,
    w = r.wobble[n],
    own = 62 + 62 * ((w[0] - 0.5) * Math.sin(t * (0.5 + w[1] * 0.5) + w[2] * 6) * 1.6 + (w[3] - 0.5) * Math.sin(t * (1 + w[4]) + w[5] * 6));
  let x = t < 0 ? 4 : t < 2 ? 4 + (own - 4) * (t / 2) : own;
  for (const [who, at] of r.falls) if (who === n && t > at && t < at + 1.8) x -= 34 * Math.sin(((t - at) / 1.8) * Math.PI);
  if (r.order) {
    const rank = r.order.indexOf(n);
    x = 92 - rank * 21 + (t > r.run ? (t - r.run) * 30 : 0);
  }
  return x;
}
// Alternate normal and mirrored tiles so the painted edges meet seamlessly.
function scrollTrack(c, ground, y, h, offset) {
  const tile = Math.floor(offset / TW);
  for (let i = 0; i < 2; i++) {
    const flipped = (tile + i) % 2;
    c.save();
    c.translate(TW * (i + flipped) - (offset % TW), y);
    if (flipped) c.scale(-1, 1);
    c.drawImage(ground, 0, y * 2, TW * 2, h * 2, 0, 0, TW, h);
    c.restore();
  }
}
function paintRace() {
  const slot = document.querySelector(".racetrack > .racecanvas");
  if (slot) {
    if (!track) {
      track = document.createElement("canvas");
      // Draw in the original course coordinates with two art pixels per unit.
      track.width = TW * 2;
      track.height = TH * 2;
      track.getContext("2d").scale(2, 2);
      track.className = "racecanvas";
      track.setAttribute("role", "img");
      track.setAttribute("aria-label", "Vier Goblins in Streitwagen auf der Rennbahn von Shiv");
    }
    slot.replaceWith(track);
  }
  requestAnimationFrame(paintRace);
  if (g?.stage !== "Rennen" || !g.race || !track?.isConnected) return;
  const c = track.getContext("2d"),
    ground = artOf("track"),
    cars = artOf("chariots"),
    ghost = artOf("wisp"),
    r = g.race,
    t = Math.max(-9, raceTime()),
    now = performance.now();
  if (!ground || !cars) return;
  c.imageSmoothingEnabled = false;
  const blown = r.blast && t > BANG,
    run = Math.max(0, blown ? BANG : Math.min(t, r.run + 3)),
    way = run < 2 ? 40 * run * run * 0.5 : 80 * (run - 1);
  // Keep the skyline and the spectators together, scroll the sand below the fence.
  const distance = Math.round(way * 1.3);
  scrollTrack(c, ground, 0, 54, Math.round(way * 0.045));
  scrollTrack(c, ground, 54, TH - 54, distance);
  for (let n = 0; n < 4; n++) {
    const y = 54 + n * 19;
    c.fillStyle = n === r.bets[g.me] ? "#ffed8e40" : "#290d2826";
    c.fillRect(0, y, TW, 19);
    c.fillStyle = "#ffeba688";
    if (n) for (let x = -(distance % 12); x < TW; x += 12) c.fillRect(x, y, 7, 0.5);
    c.fillStyle = teamColors[n];
    c.fillRect(0, y + 1, 2, 16);
  }
  // the finish crosses the noses exactly when the race ends
  const line = Math.round(138 + (r.run - t) * 104);
  if (r.order && !r.blast && t > r.cheer && line > -10 && line < TW)
    for (let y = 54; y < TH; y += 4) for (let k = 0; k < 2; k++) {
      c.fillStyle = (Math.floor(y / 4) + k) % 2 ? "#fffbe4" : "#1a1424";
      c.fillRect(line + k * 4, y, 4, 4);
    }
  const mine = r.bets[g.me];
  for (let n = 0; n < 4; n++) {
    const goal = !r.go ? 4 + n * 42 : place(n, blown ? BANG : t);
    race.at[n] = race.at[n] === undefined ? goal : race.at[n] + (goal - race.at[n]) * 0.06;
    let x = Math.round(race.at[n]),
      y = 39 + 19 * n;
    const fall = r.falls.find(([who, at]) => who === n && !r.order && t > at && t < at + 1.8),
      hop = now - (race.hop[n] || -999);
    if (hop < 220) y -= Math.round(4 * Math.sin((hop / 220) * Math.PI));
    if (blown) {
      const up = (t - BANG) * 14;
      c.globalAlpha = Math.max(0, Math.min(1, (t - BANG - 0.5) * 2));
      if (ghost) c.drawImage(ghost, x + 12 + Math.round(4 * Math.sin(t * 3 + n)), Math.round(y - Math.min(up, 26)), 26, 26);
      c.globalAlpha = 1;
      continue;
    }
    c.fillStyle = "#27112588";
    c.fillRect(x + 10, 39 + 19 * n + 30, 34, 2);
    // Two gallop frames per driver. Anchor the boar's nose at x + 46.
    const frame = t > 0 ? Math.floor(now / 110 + n) % 2 : 0;
    if (fall) {
      const s = (t - fall[1]) / 1.8;
      c.save();
      c.translate(x + 24, y + 22);
      c.rotate(s < 0.6 ? -0.9 * Math.sin((s / 0.6) * Math.PI) : 0);
      c.drawImage(cars, 0, 64 * n, 96, 64, -17, -16, 39, 26);
      c.restore();
      for (let k = 0; k < 7; k++) {
        c.fillStyle = s > 0.55 ? ["#50c490", "#a8f8bc"][k % 2] : ["#dca454", "#f0c878"][k % 2];
        c.fillRect(Math.round(x + 24 + Math.cos(k * 2.4 + s * 9) * 22), Math.round(y + 18 + Math.sin(k * 1.7 + s * 7) * 12), 2, 2);
      }
    } else c.drawImage(cars, 96 * frame, 64 * n, 96, 64, x + 7, y + 6, 39, 26);
    if (t > 0.3 && !fall && frame) {
      c.fillStyle = "#f0c878aa";
      c.fillRect(x + 2 - (now % 5 | 0), y + 27, 3, 2);
      c.fillRect(x + 6, y + 29, 2, 1);
    }
    if (n === mine) {
      const top = y + 1 + Math.round(Math.sin(now / 180));
      c.fillStyle = "#28132c";
      c.fillRect(x + 12, top - 1, 11, 1);
      for (let k = 0; k < 5; k++) {
        c.fillStyle = "#28132c";
        c.fillRect(x + 12 + k, top + k, 11 - 2 * k, 1);
        c.fillStyle = k ? "#ffcf42" : "#fffbd7";
        c.fillRect(x + 13 + k, top + k, 9 - 2 * k, 1);
      }
    }
  }
  if (blown) {
    const s = t - BANG;
    if (!race.bang) {
      race.bang = true;
      chime("boom");
      navigator.vibrate?.([80, 40, 160]);
    }
    if (s < 0.12) {
      c.fillStyle = "#fff8dc";
      c.fillRect(0, 0, TW, TH);
    }
    if (s < 1.6)
      for (let k = 0; k < 60; k++) {
        const a = k * 2.4,
          d = (4 + (k % 9) * 8) * Math.min(1, s * 2.2),
          size = Math.max(0, Math.round((30 - (k % 6) * 3) * (1 - s / 1.6)));
        c.fillStyle = ["#fff0b0", "#fcb040", "#e4683c", "#7c2434"][Math.min(3, Math.floor(s * 2 + (k % 3) * 0.6))];
        c.fillRect(Math.round(86 + Math.cos(a) * d * 1.3 - size / 2), Math.round(88 + Math.sin(a) * d * 0.6 - size / 2), size, size);
      }
  }
}
// ── The drum. Only the first tap near a beat counts, so hammering does not help.
document.addEventListener("pointerdown", (ev) => {
  const drum = ev.target.closest?.("[data-drum]");
  if (!drum || g?.stage !== "Rennen") return;
  ev.preventDefault();
  const r = g.race,
    t = raceTime(),
    n = Math.round(t / r.beat),
    off = Math.abs(t - n * r.beat);
  chime("drum");
  if (motion()) drum.animate([{ scale: 1 }, { scale: 0.97 }, { scale: 1 }], { duration: 120 });
  if (t < 0 || n < 1 || n * r.beat >= r.cheer || race.taps[n] !== undefined) return;
  const good = (race.taps[n] = Math.max(0, Math.min(1, 1 - (off - 0.08) / 0.17)));
  const word = document.getElementById("drumword");
  if (word) {
    word.textContent = good > 0.95 ? "Im Takt!" : good > 0.3 ? "Fast!" : "Daneben";
    if (motion()) word.animate([{ opacity: 1, translate: "0 0" }, { opacity: 0, translate: "0 -18px" }], { duration: 520, fill: "forwards" });
  }
  if (good > 0.3) {
    race.hop[r.bets[g.me]] = performance.now();
    navigator.vibrate?.(15);
  }
});
const drumScore = () => {
  const beats = Math.ceil(g.race.cheer / g.race.beat) - 1;
  return Math.min(1, Object.values(race.taps).reduce((a, b) => a + b, 0) / beats);
};
function pulse() {
  requestAnimationFrame(pulse);
  if (g?.stage !== "Rennen" || !g.race?.go) return;
  const t = raceTime(),
    r = g.race,
    ring = document.querySelector(".wardrum .ring");
  if (ring) {
    const s = t / r.beat - Math.floor(t / r.beat);
    ring.style.scale = 2.1 - 1.1 * s;
    ring.style.opacity = t < 0 ? 0.35 : 0.25 + 0.75 * s;
  }
  const n = Math.floor(t / r.beat);
  if (n !== race.beat) {
    race.beat = n;
    if (t > 0 && t < r.cheer) chime("beat");
  }
}
// app.js defines g, so the loops wait until every script has run.
document.addEventListener("DOMContentLoaded", () => {
  paintRace();
  pulse();
});
// Phases change between two answers of the server, and the result of the drumming is sent at the end.
setInterval(() => {
  if (g?.stage !== "Rennen" || !g.race) return;
  const r = g.race,
    t = raceTime(),
    phase = racePhase() + r.go;
  if (phase !== raceState) {
    raceState = phase;
    render();
  }
  const count = document.querySelector(".racetrack [data-count]");
  if (count) {
    const text = !r.go ? Math.max(0, Math.ceil(r.until - serverNow())) + " s" : t < 0 ? Math.min(4, Math.ceil(-t)) : t < 0.8 ? "Los!" : "";
    if (count.textContent !== String(text)) count.textContent = text;
    count.classList.toggle("small", !r.go);
  }
  if (r.bets[g.me] >= 0 && !r.drummed && !working && t >= r.cheer && t < r.cheer + 1.8 && Object.keys(race.taps).length && performance.now() - race.sent > 700) {
    race.sent = performance.now();
    rpc("cheer", { score: drumScore() });
  }
}, 200);
// Called with every answer of the server.
function raceNews(old, v) {
  if (v.stage !== "Rennen" || !v.race?.settled || old?.race?.settled) return;
  if (v.race.won.includes(v.me)) chime("coin");
  if (v.race.champion === v.me) arrive(v.race.prize, "Der beste Trommler von Shiv");
}
