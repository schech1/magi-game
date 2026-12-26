// Scene state is local. Items, AP and quest outcomes come from the server.
let encounter = 0,
  menuOpen = false,
  lastStep = null,
  beforeMove = null,
  joinCode = false,
  creating = false,
  chosen = { offer: "", ids: new Set() },
  revealed = "",
  zoomed = "",
  dealWith = "",
  sealsOpen = false,
  scrapFor = "",
  scrapIds = new Set(),
  marketRole = "",
  seen = {},
  tall = true, // phones: inside the place (large sheet) or out on the map
  lookPick = Object.keys(looks)[Math.floor(Math.random() * 8)],
  homePick = "G",
  sheetView = "",
  blows = {},
  memory = "",
  whirlState = "",
  tribute = {},
  wish = { key: "", lands: {} },
  ingredients = [],
  training = { pack: "", card: "" },
  rite = { tribe: "", victims: [], hollow: false },
  cart = { want: "", give: "" },
  retort = "",
  rune = { guess: "", busy: false, shown: 0 },
  aim = { since: 0, at: null, busy: false },
  asking = null,
  paying = false,
  ticker = [];
// Light and mood of every place; the five colours come from hue.
const tones = { H: "#ffcf7a", S: "#7fdcae", V: "#f0c56a", A: "#f0907a", X: "#ff9f55", D: "#e8c884", P: "#8ad8e8" };
const tone = (k) => hue[k] || tones[k] || "#ffda8b";
const phone = matchMedia("(hover: none) and (pointer: coarse)").matches;
const lore = {
  W: [
    "Banner wehen über den Zinnen. Die Ritter von Benalia suchen tapfere Hände.",
    "Weiße Karten · Ebenen · Schießübung",
  ],
  U: [
    "Im Turm der Akademie brennt noch Licht. Die Bibliothek schläft nie.",
    "Blaue Karten · Inseln · Petschaft",
  ],
  B: [
    "Nebel kriecht über das Moor. Irgendwo flüstert die Kabale.",
    "Schwarze Karten · Sümpfe",
  ],
  R: [
    "Die Erde bebt. Über dem Krater kreist ein Drache.",
    "Rote Karten · Gebirge · Grenzos Tipps",
  ],
  G: ["Zwischen den Stämmen glimmen Elfenaugen.", "Grüne Karten · Wälder"],
  H: [
    "Unter bunten Zeltdächern feilschen Händler aus allen Ebenen. Wer hier steht, kann mit jedem tauschen.",
    "Alis Stand · Quests · Abenteurergilde · Tauschen ohne Petschaft",
  ],
  S: [
    "Der lebende Wald atmet. Ruf hinein, und irgendetwas ruft zurück.",
    "Ruf der Sippe · Steinkreis",
  ],
  V: [
    "Im Visitarium wacht die Enigmasphinx. Sie hat gesehen, was du getan hast. Und was du noch tun wirst.",
    "Drei Rätsel pro Etappe · Meisterfrage",
  ],
  A: ["Die Menge tobt. Wer wagt ein Duell?", "Kämpfer für dein Heer · Duelle · Cycling-Karten"],
  X: [
    "In diesen Höhlen fanden Urza und Mishra den Kraftstein der Thran. Noch immer schimmern Artefakte im Dunkel.",
    "Artefakte · Joven und Chandler",
  ],
  D: [
    "Hier lehrte Tocasia die Brüder Urza und Mishra, die Vergangenheit auszugraben. Unter dem Sand liegt noch mehr.",
    "Artefakte der Thran · Graben ohne Funken",
  ],
  P: [
    "Fünf Steine stehen um ein stilles Becken. Wer hineinsieht, erblickt nicht sich selbst, sondern jedes Land, das er je betreten hat.",
    "Schrein · Standardländer tauschen, kostenlos",
  ],
};
const npcInfo = {
  haendler: {
    name: "Fahrender Händler",
    sprite: "merchant",
    line: "Er zieht von Ort zu Ort und führt nur gute Ware.",
  },
  norin: {
    name: "Norin der Vorsichtige",
    sprite: "norin",
    line: "Er flieht vor jedem Planeswalker.",
  },
  wetterlicht: {
    name: "Die Wetterlicht",
    sprite: "ship",
    line: "Das Luftschiff nimmt dich einmal pro Etappe überallhin mit.",
  },
};
const labels = {
  W: "Ebenen",
  U: "Inseln",
  G: "Wälder",
  B: "Sümpfe",
  R: "Gebirge",
};
// Upright screens show either the map or the place, wide ones both side by side.
const sheeted = matchMedia("(max-aspect-ratio: 11/10)");
// The screen may turn before app.js has loaded.
sheeted.addEventListener("change", () => typeof g !== "undefined" && roams(g) && render());
const motion = () => !matchMedia("(prefers-reduced-motion: reduce)").matches;
function iconButton(icon, label, action, data = {}, extra = "") {
  return `<button type="button" class="icon ${extra}" aria-label="${e(label)}" title="${e(label)}" data-action="${action}" data-body="${e(JSON.stringify(data))}">${sprite(icon)}</button>`;
}
const playerLook = (id) => Object.hasOwn(looks, g.players[id]?.look) ? g.players[id].look : "hero";
const walker = (id) => sprite(playerLook(id), hue[g.players[id]?.home || g.players[id]?.loc]);
function figure(id, small = false) {
  return `<span class="figure ${small ? "small" : ""}" title="${e(g.players[id]?.name)}">${walker(id)}</span>`;
}
// Choose a figure; it already wears the colour of the chosen home.
function wardrobe() {
  return `<small class="kicker">Deine Figur</small><div class="looks" id="looks">${entries(looks)
    .map(([k, label]) => `<button type="button" class="look ${k === lookPick ? "on" : ""}" aria-pressed="${k === lookPick}" data-action="look" data-body='${JSON.stringify({ look: k })}'><span class="look-art">${bust(k)}${sprite(k, hue[homePick])}</span><small>${label}</small></button>`)
    .join("")}</div>`;
}
function redress() {
  if ($("looks")) $("looks").outerHTML = wardrobe().replace(/^<small.*?<\/small>/, "");
}
document.addEventListener("change", (ev) => {
  if (ev.target.id === "loc") {
    homePick = ev.target.value;
    redress();
  }
});
function startMenu() {
  document.body.className = "title";
  const recent = localStorage.getItem("recent");
  let choices;
  if (joinCode)
    choices = `<input id="code" aria-label="Raumcode" maxlength="5" autocomplete="off" placeholder="Raumcode">${primary("Beitreten", "enter")}${btn("Observer Mode · nur zuschauen", "watch")}${btn("Zurück", "joinCode")}`;
  else if (creating)
    choices = `<small class="kicker">Name der Reise</small><input id="advname" class="wide" aria-label="Name der Reise" maxlength="48" autocomplete="off" value="Schatten über Dominaria">${primary("Reise erschaffen", "create")}${btn("Zurück", "creating")}`;
  else
    choices = `${recent ? primary("Weiterspielen", "resume") : ""}${phone ? "" : btn("Neue Reise", "creating")}${btn("Beitreten", "joinCode")}${phone ? `<small class="note">Neue Reisen startet die Spielleitung am Laptop.</small>` : ""}`;
  $("app").innerHTML = `<main class="start">
 <div class="wordmark"><h1>Funkenreise</h1><div class="crest"></div><p class="tagline">Ein Planeswalker-Abenteuer</p></div>
 <div class="choices">${choices}</div>
 </main><div class="sound">${soundSwitch()}</div>`;
  if (joinCode) $("code").focus();
  if (creating) $("advname").select();
}
function lobby() {
  const qr = qrcode(0, "M");
  qr.addData(link());
  qr.make();
  const people = entries(g.players);
  const party = `<div class="party">${fireside()}<small>${people.length} / 8 Planeswalker am Feuer</small></div>`;
  if (tv)
    return `<div class="tvlobby"><div class="wordmark"><h1>Funkenreise</h1><div class="crest"></div><p class="tagline">${e(g.title)}</p></div>
 <section class="frame tvinvite"><div class="qr">${qr.createSvgTag()}</div><div><small class="kicker">Mitspielen</small><p>Code mit dem Handy scannen oder auf <b>${e(location.host)}</b> diesen Raumcode eingeben:</p><div class="code">${room}</div></div></section>
 <section class="frame tvparty">${fireside()}<small class="kicker">Am Lagerfeuer · ${people.length} / 8</small></section>
 <p class="hint">Observer Mode · Hier erscheint gleich die Weltkarte. Klicken für Vollbild.</p></div>`;
  if (g.admin)
    return `<div class="camp host frame">
 <small class="kicker">Reise</small><h2>${e(g.title)}</h2>
 <div class="invitation"><div class="qr">${qr.createSvgTag()}</div><div><small>Raumcode</small><div class="code">${room}</div><small>${g.total} ${g.total === 1 ? "Runde" : "Runden"} · Endspurt ${g.minutes} min</small></div></div>
 <p class="hint">Mitspielen, auch als Spielleitung: Code mit dem Handy scannen.</p>
 ${party}
 ${g.admin ? `${people.length ? primary("Aufbruch!", "next", { stage: "Lobby" }) : ""}<div class="subchoices">${btn("Regeln", "tab", { tab: "Regeln" })}${btn("Quests & Orte", "tab", { tab: "Quests" })}${btn("Kartenpool", "tab", { tab: "Kartenpool" })}</div>${tvButton()}` : ""}
 </div>`;
  const waiting = g.me;
  return `<div class="camp frame">
 <small class="kicker">Am Lagerfeuer</small><h2>${e(g.title)}</h2>
 ${party}
 ${
   !waiting && people.length < 8
     ? `<div class="entry">${field("Dein Name", "name")}${select("Deine Heimat", "loc", Object.fromEntries(entries(colors).map(([k, v]) => [k, g.places[k] + " · " + v])), homePick)}${wardrobe()}
 ${primary("Ans Feuer setzen", "join")}</div>`
     : waiting
       ? "<p>Die Spielleitung gibt gleich das Zeichen zum Aufbruch …</p>"
       : "<p>Am Feuer ist kein Platz mehr.</p>"
 }
 </div>`;
}
// The Observer Mode (&tv) only shows the game to everyone; nothing can be operated there.
function tvButton() {
  return `<a class="tvbutton" href="${link()}&tv" target="_blank"><b>Observer Mode öffnen</b><small>Ein Fenster nur zum Zuschauen: Weltkarte, Fortschritt und Neuigkeiten für alle, ideal für den Fernseher. Dieses Fenster hier bleibt deine Steuerung.</small></a>`;
}
document.addEventListener("click", () => {
  if (tv && !document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(() => {});
});
function coords() {
  const xy = { ...pos };
  let j = 0;
  for (let k in g.places)
    if (!xy[k])
      xy[k] = [
        [34, 33],
        [61, 30],
        [34, 63],
        [68, 90],
        [10, 56],
      ][j++];
  return xy;
}
// Walking to a neighbour takes 10 s, a planeswalk 2 s; the server says which.
const TRAVEL = 10000;
const trip = (id) => (g.players?.[id]?.trip || TRAVEL / 1000) * 1000;
let arrival = 0;
function road(id) {
  const t = g.players?.[id];
  if (!t?.eta) return 0;
  return Math.max(0, t.eta * 1000 - (performance.now() - (g.at || 0)));
}
function residents() {
  // Every figure on the map gets a slot next to its place.
  const at = {};
  for (const [id, p] of entries(g.players))
    if (!p.out && id !== g.me) (at[p.loc] ||= []).push({ key: "p" + id, id });
  for (const [key, k] of entries(g.npcs || {}))
    if (roams(g)) (at[k] ||= []).push({ key, npc: key });
  return at;
}
// The ring of stones in Yavimaya lights up once, when its missing stone has been found.
const STONES = 6000;
let stonesAt = -STONES;
function stones() {
  const since = performance.now() - stonesAt,
    [x, y] = coords().S || [];
  return x && since < STONES ? `<i class="stones" style="left:${x}%;top:${y}%;animation-delay:-${Math.round(since)}ms"></i>` : "";
}
function awaken() {
  stonesAt = performance.now();
  if (tall) pull(false);
  document.querySelector(".atlas")?.insertAdjacentHTML("beforeend", stones());
  chime("shrine");
  toast(`In ${g.places.S} leuchtet ein Steinkreis auf.`);
}
// The map leans a little against the direction you travel in, so the edge you stand at gets more room.
const LEAN = 3;
function lean(k) {
  const [x, y] = coords()[k] || [50, 50];
  return [clamp((50 - x) / 36, -1, 1) * LEAN, clamp((50 - y) / 40, -1, 0.66) * LEAN];
}
function map(here) {
  const xy = coords(),
    target = dest || here;
  // Every road from here is drawn with its price, the chosen one bright.
  let route = "";
  if (here && g.routes?.length && g.p) {
    const lines = g.routes
      .filter((k) => xy[k])
      .map(
        (k) =>
          `<line class="${k === dest ? "chosen" : ""}" x1="${xy[here][0]}" y1="${xy[here][1]}" x2="${xy[k][0]}" y2="${xy[k][1]}"/>`,
      )
      .join("");
    // Roads to the neighbours are free; everything else is a planeswalk.
    route = `<svg class="roads" viewBox="0 0 100 100">${lines}</svg>`;
  }
  // Without sparks, places that have nothing left to offer lose their colour.
  const spent = (k) => here && named(k) && g.p && !g.p.ap && g.alive && !g.alive.includes(k);
  const ash = entries(g.places)
    .filter(([k]) => spent(k) && xy[k])
    .map(([k]) => `<i class="ash" style="left:${xy[k][0]}%;top:${xy[k][1]}%"></i>`)
    .join("");
  const places = entries(g.places)
    .map(([k]) => {
      const title = placeName(k);
      const current = k === here,
        focus = target === k,
        reachable = !here || current || g.routes.includes(k);
      const [x, y] = xy[k];
      const side = (x > 70 ? "east" : x < 26 ? "west" : "") + (y > 85 ? " south" : "");
      const body = `${!current ? sprite("gem", hue[k] || "#b88742") : ""}<span class="placename ${side}">${e(title)}</span>`;
      return `<button class="node ${y > 85 ? "low" : ""} ${current ? "current" : ""} ${focus ? "focus" : ""} ${reachable ? "" : "far"} ${spent(k) ? "spent" : ""} ${!named(k) ? "unseen" : here && reachable && g.known && !g.known.includes(k) ? "veiled" : ""} ${g.ley[k] < 3 ? "weak" : ""}" style="left:${x}%;top:${y}%" data-action="dest" data-body="${e(JSON.stringify({ k }))}" aria-label="${named(k) ? e(title) : "Unbekannter Ort"}" ${!here || g.p?.offer || road(g.me) ? "disabled" : ""}>${body}</button>`;
    })
    .join("");
  let folk = "";
  for (const [k, list] of entries(residents())) {
    const [x, y] = xy[k] || [50, 50];
    // Planeswalkers stand right of the place, NPCs left, the airship above.
    let right = 0,
      left = 0;
    list.forEach((f, i) => {
      const dx =
          f.npc === "wetterlicht"
            ? 0
            : f.npc
              ? -6 - 5.5 * left++
              : 6 + 4.6 * right++,
        dy = f.npc === "wetterlicht" ? -13 : -1;
      const art = f.npc
        ? sprite(npcInfo[f.npc].sprite, f.npc === "norin" ? "#5d7a4a" : "")
        : walker(f.id);
      const label = f.npc ? npcInfo[f.npc].name : g.players[f.id].name;
      const glow = f.id && hue[g.players[f.id].tint] ? `--glow:${hue[g.players[f.id].tint]};` : "";
      folk += `<div class="folk ${f.npc || "walker-other"} ${glow ? "tinted" : ""} ${k === here ? "near" : ""} ${f.id && road(f.id) ? "moving" : ""}" data-key="${f.key}" data-loc="${k}" style="${glow}left:${x + dx}%;top:${y + dy}%;animation-delay:-${(i * 0.37).toFixed(2)}s" title="${e(label)}">${art}${f.npc ? "" : `<span class="tag">${e(label)}</span>`}</div>`;
    });
  }
  let token = "";
  if (here) {
    const [x, y] = xy[here];
    token = `<div class="walker ${road(g.me) ? "moving" : ""}" style="left:${x}%;top:${y}%"><i class="ring"></i>${g.me ? walker(g.me) : sprite("hero")}<span class="you">Du</span></div>`;
  }
  const [px, py] = here ? lean(here) : [0, 0];
  return `<div class="${here ? "lookout" : "overview"}"><div class="atlas"${here ? ` style="translate:${px}% ${py}%"` : ""}><i class="daylight"></i><i class="daylight sun"></i><i class="life"></i>${ash}${route}${places}${folk}${token}${stones()}${g.calls?.length && xy.P ? `<i class="stones calling" style="left:${xy.P[0]}%;top:${xy.P[1]}%"></i>` : ""}</div></div>`;
}
function stock(p) {
  return p.cards.length + Object.values(p.lands).reduce((a, b) => a + b, 0);
}
// A quiet hint, not an alarm: it only shows once half of the sparks are gone.
function landless() {
  return g.landstock?.low && (g.stage !== "Reise" || g.p.ap <= (g.p.dawn || 0) / 2) && !["Swiss", "Finale", "Ende"].includes(g.stage);
}
function hud() {
  const p = g.p;
  if (tv && roams(g)) return "";
  return `<header class="hud">
 ${p && g.stage === "Rennen" ? `<span id="stat-coins" title="Treasure" aria-label="${p.coins} Treasure">${sprite("gold")} ${p.coins}</span>` : p && roams(g) ? `${g.stage === "Reise" ? `<span id="stat-ap" title="Funken" aria-label="${p.ap} Funken"><i class="orb big"></i> ${p.ap}</span>` : p.saved ? `<span class="saved" title="Aufgespart für die nächste Etappe" aria-label="${p.saved} Funken aufgespart"><i class="orb big"></i> +${p.saved}</span>` : ""}<span id="stat-coins" title="Treasure" aria-label="${p.coins} Treasure">${sprite("gold")} ${p.coins}</span><span id="stat-hints" title="Hinweise · höchstens ${g.cap || 6}" aria-label="${p.hints} Hinweise" class="${p.hints >= (g.cap || 6) ? "full" : ""}">${sprite("clue")} ${p.hints}</span>` : `<span>${g.stage === "Karussell" ? "" : e(g.title) + " · "}Runde ${g.round}/${g.total}</span>`}
 <span class="fill"></span><span id="timer"></span>
 ${p && g.sealed ? `<button id="seal" data-action="seals" data-body="{}" aria-label="Petschaft: Tauschpartner" title="Petschaft">${sprite("seal")}</button>` : ""}${p ? `<button id="bag" data-action="tab" data-body='{"tab":"Inventar"}' aria-label="Inventar" title="${landless() ? "Inventar · wenig Länder" : "Inventar"}" class="${landless() ? "landless" : ""}">${sprite("cards")} ${stock(p)}</button>` : ""}
 ${tv ? "" : iconButton("menu", "Menü", "menu", {}, g.trades?.length ? "marked" : "")}
 </header>`;
}
// A speaker with waves means sound is on, a crossed one means it is off. No "Ton aus", that reads like an order.
function soundSwitch() {
  const mark = sound ? "M10.5 5.5q2 2.5 0 5M12.7 3.5q3.6 4.5 0 9" : "M10.8 5.8l4.4 4.4M15.2 5.8l-4.4 4.4";
  return `<button type="button" class="speaker ${sound ? "" : "mute"}" role="switch" aria-checked="${sound}" aria-label="Ton" data-action="sound" data-body="{}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 6h2.6L8 2.4v11.2L3.6 10H1Z" fill="currentColor"/><path d="${mark}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button>`;
}
function gameMenu() {
  const status = Object.values(g.players).filter(
    (p) => p.ready && !p.out,
  ).length;
  return `<div class="curtain"><section class="frame gamemenu"><small class="kicker">${e(g.title)}</small><h2>Runde ${g.round} / ${g.total}</h2><small>Raum ${room} · ${g.demo ? "Demo-Binder" : "Eigener Binder"} · ${stageName()}</small>
 <div class="choices">
 ${btn("Weiterspielen", "menu")}
 ${g.p && roams(g) ? btn("Handel" + (g.trades.length ? " (" + g.trades.length + ")" : ""), "tab", { tab: "Handel" }) + btn(g.stage === "Deckbau" ? (g.p.ready ? "Doch noch am Deck bauen" : "Mein Deck ist fertig") : g.p.ready ? "Weiterziehen" : g.p.ap ? "Lager früh aufschlagen · +1 Karte" : "Lager aufschlagen", "ready", {}, "", !!g.p.offer) : ""}
 ${g.admin ? btn("Spielleitung", "tab", { tab: "Leitung" }) : ""}
 ${g.admin && !g.winner ? phaseButton() : ""}
 ${soundSwitch()}
 ${g.admin ? `<a href="${link()}&tv" target="_blank">Observer Mode</a>` : ""}
 <a href="/">Zum Titelbild</a></div>
 ${roams(g) ? `<small>${status} von ${Object.values(g.players).filter((p) => !p.out).length} haben ${g.stage === "Reise" ? "ihr Lager aufgeschlagen" : "ihr Deck fertig"}</small>` : ""}
 </section></div>`;
}
// The world is open during a journey and while decks are built; a pool kept for offline use has no world.
const roams = (v) => !!v && ["Reise", "Deckbau"].includes(v.stage) && !v.stored;
function stageName() {
  return (
    {
      Lobby: "Lagerfeuer",
      Reise: "Reise",
      Rennen: "Goblinrennen",
      Karussell: "Zeitstrudel",
      Deckbau: "Deckbau",
      Swiss: "Turnier",
      Finale: "Finale",
      Ende: "Ende",
    }[g.stage] || g.stage
  );
}
function phaseButton() {
  const text = {
    Reise: "Etappe beenden · Goblinrennen",
    Rennen: g.race?.settled ? "Weiter zum Zeitstrudel" : "Rennen überspringen",
    Karussell: "Zeitstrudel überspringen",
    Deckbau: "Turnier auslosen",
    Swiss: g.round === g.total ? "Sieger ermitteln" : "Nächste Etappe",
    Finale: "Sieger ermitteln",
  }[g.stage];
  return text ? primary(text, "next", { stage: g.stage }, !!g.paused) : "";
}
function landName(i) {
  return lands[i[5]] || "Land";
}
// On phones the place is a sheet that can be pulled up over the map.
const grip = `<button type="button" class="grip" data-action="sheet" data-body="{}" aria-label="Zwischen Karte und Ort wechseln"></button>`;
// Rare cards shimmer.
const foil = (c) => (c && (c.kind === "legend" || ["rare", "mythic", "special"].includes(c.rarity)) ? "foil" : "");
// A small card face with frame colour, cost, name and type line.
function lens(i) {
  return `<span class="zoom" role="button" aria-label="Karte vergrößern" title="Vergrößern" data-action="zoom" data-body="${e(JSON.stringify({ card: i }))}"><svg viewBox="0 0 16 10" aria-hidden="true"><path d="M1 5C3 1.6 5.4.6 8 .6s5 1 7 4.4C13 8.4 10.6 9.4 8 9.4S3 8.4 1 5Z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="8" cy="5" r="2.3" fill="currentColor"/></svg></span>`;
}
function picture(i) {
  if (i.startsWith("land-")) return g.basics?.[i[5]] || "";
  return g.cards[i]?.img || "";
}
// Special cards (quest cards) twinkle softly, so everyone sees that they matter.
const isSpecial = (c) => !!c && (c.special || c.kind === "legend" || c.kind === "quest");
const twinkle = `<span class="twinkle" aria-hidden="true">${[[14, 12, 0], [82, 24, 1.3], [30, 46, 2.4], [70, 62, 0.7], [16, 82, 1.9], [88, 88, 3]].map(([x, y, d]) => `<i style="left:${x}%;top:${y}%;--w:${d}s"></i>`).join("")}</span>`;
function mini(i, extra = "", bare = false) {
  const src = picture(i);
  if (src) {
    const c = g.cards[i];
    const title = c ? c.name : landName(i);
    return `<div class="mtg img ${isSpecial(c) ? "special" : ""} ${foil(c)}" data-card="${e(i)}" ${extra}><img src="${e(src)}" alt="${e(title)}${isSpecial(c) ? ", besondere Karte" : ""}" draggable="false" decoding="sync">${isSpecial(c) ? twinkle : ""}${bare ? "" : lens(i)}</div>`;
  }
  if (i.startsWith("land-")) {
    const k = i[5];
    return `<div class="mtg land c-${k}" data-card="${e(i)}" ${extra}><span class="nm">${landName(i)}</span><span class="art">${manaSymbol(k)}</span><span class="type">Standardland</span></div>`;
  }
  const c = g.cards[i];
  if (!c)
    return `<div class="mtg back" data-card="${e(i)}" ${extra}><span class="art">✦</span></div>`;
  const frame =
    c.color.length > 1 ? "gold" : c.color ? "c-" + c.color : "colorless";
  const art =
    c.kind === "sign"
      ? sprite("seal")
      : c.tags.includes("Kreatur")
        ? sprite(givers[c.color[0]] || "hero", hue[c.color[0]])
        : c.tags.includes("Land")
          ? sprite("gem", "#c9b48a")
          : sprite("sword");
  return `<div class="mtg ${frame} ${isSpecial(c) ? "special" : ""} ${foil(c)}" data-card="${e(i)}" ${extra}>${isSpecial(c) ? twinkle : ""}<span class="nm">${e(c.name)}</span><b class="cost">${c.mana}</b><span class="art">${art}</span><span class="type">${e(c.tags.slice(0, 2).join(" · "))}</span></div>`;
}
// Several basic lands of one kind lie fanned on top of each other with a count.
function stack(id, n, extra = "") {
  return `<div class="stack" ${extra}>${Array.from({ length: Math.min(n, 3) }, (_, j) => `<div class="layer" style="--j:${j}">${mini(id + j)}</div>`).join("")}<b class="count">${n}</b></div>`;
}
// Signs instead of explanations: small card backs, a lit one is a card you keep.
const back = (cls = "", tint = "") => `<i class="cb ${cls}"${tint ? ` style="--c:${tint}"` : ""}></i>`;
const backs = (n, lit, fine = false) => Array.from({ length: n }, (_, j) => back(j < lit ? (fine ? "on fine" : "on") : "")).join("");
const flow = (give, get) => `<div class="gain swap">${give && `${give}<b>→</b>`}${get}</div>`;
// Every quest has a type and a sign for how often it can be done, always right below its name.
const howOften = {
  repeat: ["often", "Beliebig oft"],
  phase: ["daily", "Einmal pro Etappe"],
  player: ["once", "Einmal für dich"],
  global: ["crown", "Legendär: nur einmal am ganzen Tisch"],
};
const questTypes = {
  Handel: ["feilschen", "grenzo"],
  Kampf: ["kampf", "jagd"],
  Ritual: ["licht", "spiegelland", "steinkreis", "brunnen", "kookus", "lampe"],
  Suche: ["schein", "archiv", "sonnenkelch", "kompassW", "kompassU", "kompassX", "kompassG"],
};
function questType(q) {
  const known = entries(questTypes).find(([, keys]) => keys.includes(q.key));
  if (known) return known[0];
  return q.key.startsWith("erkunde") ? "Erkundung" : q.cost > 1 ? "Expedition" : "Streifzug";
}
// What people and places offer besides ordinary quests.
const errands = {
  dig: ["Prüfung", "phase"],
  runes: ["Prüfung", "phase"],
  range: ["Prüfung", "player"],
  cauldron: ["Ritual", "phase"],
  altar: ["Ritual", "repeat"],
  kin: ["Ritual", "phase"],
  polish: ["Ritual", "player"],
  keepers: ["Ritual", "global"],
  cliffs: ["Kampf", "global"],
  champion: ["Handel", "phase"],
  mangara: ["Handel", "global"],
  stall: ["Handel", "repeat"],
  market: ["Handel", "repeat"],
  exchange: ["Handel", "repeat"],
  herald: ["Suche", "global"],
  thief: ["Suche", "global"],
};
const localErrands = { V: ["Prüfung", "phase"], X: ["Handel", "repeat"], A: ["Kampf", "phase"], P: ["Ritual", "repeat"] };
function typeline(q, c) {
  const [type, often] =
    q.key === "quest" || q.key === "rumor"
      ? [questType(q.q || q.r), (q.q || q.r).limit || "repeat"]
      : q.key === "grenzo"
        ? ["Handel", g.quests.some((x) => x.key === "grenzo") ? "player" : "phase"]
        : q.key === "npc"
          ? q.n === "haendler" ? ["Handel", "repeat"] : []
          : q.key === "local"
            ? localErrands[c] || []
            : errands[q.key] || [];
  if (!type) return "";
  const [sign, text] = howOften[often];
  return `<button type="button" class="typeline" data-action="often" data-body="${e(JSON.stringify({ text }))}" aria-label="${type}. ${text}">${sprite(sign)}<span>${type}</span></button>`;
}
const plainQuests = ["cards", "rich", "artifacts", "any", "fighters"];
const gainRow = (t) => `<div class="gain" role="img" aria-label="${t.show} Karten sehen, ${t.take} behalten">${backs(t.show, t.take, t.cost > 1)}</div>`;
// Quests around a certain card: what is said before, and what is worth knowing afterwards.
const compassTale = "Er zeigt nicht nach Norden, er zeigt nach Hause. Dorthin wandelst du nun immer ohne Funken. Wer alle vier Kompasse vereint, ist überall daheim.";
const tales = {
  schein: ["Zwei Reisende mit demselben Siegel finden sich überall. Die Entfernung ist dann nur noch eine Meinung."],
  archiv: ["Vieles gerät hier in Vergessenheit. Zum Glück in alphabetischer Reihenfolge."],
  licht: ["Fällt das Licht durch dieses Prisma, weiß kein Land mehr, welche Farbe es einmal hatte."],
  brunnen: ["Nur wer Leben zu schenken weiß, hört den Brunnen flüstern."],
  lampe: ["", "Der Staub fliegt, der Rauch steigt, ein Dschinn verschränkt die Arme. Drei Wünsche? Nein. Aber er kommt mit."],
  kookus: ["", "Der Dschinn fährt aus der Lampe, und die Hüter werfen sich zu Boden. Vor dir, nicht vor ihm. Ab heute ziehen alle fünf mit dir."],
  sippe: ["", "Yavimaya trägt deinen Ruf durch jede Wurzel. Einige kommen angerannt."],
  altar: ["", "Der Altar nimmt und der Altar gibt. Nur nie dasselbe."],
  jagd: ["Zwei Bestien, eine Klippe und kein Fluchtweg. Für dich allerdings auch nicht."],
  sonnenkelch: ["Ein Kelch, der niemals leer wird, und trotzdem hat ihn jemand stehen lassen."],
  spiegelland: ["Du greifst nach deinem Spiegelbild und hältst plötzlich Erde in der Hand. Behalten oder fallen lassen, beides hilft."],
  steinkreis: ["Dein Stein summt, sobald du näher kommst. Ramos’ Relikte antworten ihm. Eines darfst du behalten."],
  kompassW: ["Im hohen Norden friert selbst die Nadel ein.", compassTale],
  kompassU: ["Im fernen Osten geht die Sonne auf, und mit ihr manches Licht.", compassTale],
  kompassX: ["Im tiefen Süden zeigt jede Karte nur noch nach unten.", compassTale],
  kompassG: ["Im wilden Westen fragt niemand nach dem Weg. Man nimmt ihn sich.", compassTale],
};
// The supply of basic lands is limited. The Reflecting Pool remembers who went away empty-handed.
const aLand = { W: "eine Ebene", U: "eine Insel", B: "einen Sumpf", R: "ein Gebirge", G: "einen Wald" };
const landCount = (k, n) => (n === 1 ? aLand[k] : `${n} ${labels[k]}`);
function scarce(o) {
  if (!o.scarce) return "";
  const { loc: k, n = 1 } = o.scarce;
  return `<p class="flavor scarce">${o.lands[k] ? "Mehr" : "Alle"} ${labels[k]} ${o.lands[k] ? "gibt es gerade nicht" : "sind vergeben"}. Der Reflecting Pool schuldet dir ${landCount(k, n)}.</p>`;
}
const debt = () => {
  const list = entries(g.owed).map(([k, n]) => landCount(k, n));
  return list.length ? `<p class="deal">Der Pool schuldet dir ${list.join(" und ")}. Sobald etwas frei wird, gehört es dir.</p>` : "";
};
// Somebody waits for lands: whoever gives one back is thanked.
function callings(p) {
  return (g.calls || [])
    .map((k) => `<div class="callin" style="--tone:${hue[k]}">${manaSymbol(k)}<span>Der Pool ruft nach <b>${called4[k]}</b>.</span>${p.lands[k] ? rich(`Zurückgeben · +1 ${sprite(p.hints < (g.cap || 6) ? "clue" : "gold")}`, "release", { color: k }) : ""}</div>`)
    .join("");
}
const called4 = { W: "Ebenen", U: "Inseln", B: "Sümpfen", R: "Gebirgen", G: "Wäldern" };
function reward(o) {
  if (chosen.offer !== o.id)
    chosen = {
      offer: o.id,
      ids: new Set(o.take >= o.ids.length ? o.ids : []),
    };
  const fresh = revealed !== o.id;
  revealed = o.id;
  const all = o.take >= o.ids.length;
  const n = chosen.ids.size;
  // Basic lands come with a quest, sometimes in several colours. Some places add a card everybody finds once.
  const extras = entries(o.lands || (o.bonus && colors[g.p.loc] ? { [g.p.loc]: o.bonus } : {}))
    .map(([k, count], j) => stack("land-" + k + "-b", count, `style="--i:${o.ids.length + j}" data-chosen`))
    .concat(o.gift ? [mini(o.gift, `style="--i:${o.ids.length}" data-chosen`)] : []);
  const landsOnly = o.ids.every((i) => i.startsWith("land-"));
  return `<div class="curtain glory ${fresh && motion() ? "fresh" : ""}"><section class="reward">
 <div class="rays" aria-hidden="true"></div>
 <small class="kicker">${e(o.q.title)}</small><h2>Belohnung!</h2>${o.q.line || tales[o.q.key]?.[1] ? `<p class="flavor">${o.q.line ? `„${e(o.q.line)}“` : tales[o.q.key][1]}</p>` : ""}
 <p class="pickline">${all ? "" : `<span class="gain slots" role="img" aria-label="Bis zu ${o.take} Karten wählen">${backs(o.take, n)}</span>`}</p>
 <div class="commands centered top">${primary(claimLabel(n), "pick", { id: o.id })}</div>
 <div class="hand">${landsOnly ? stack(o.ids[0].slice(0, 7), o.ids.length, 'style="--i:0" data-chosen') : o.ids
   .map((i, j) =>
     all
       ? mini(i, `style="--i:${j}" data-chosen`)
       : `<button class="choose ${chosen.ids.has(i) ? "on" : ""}" style="--i:${j}" data-action="choose" data-body="${e(JSON.stringify({ card: i }))}" aria-pressed="${chosen.ids.has(i)}">${mini(i, chosen.ids.has(i) ? "data-chosen" : "")}</button>`,
   )
   .join("")}</div>
 ${scarce(o)}${extras.length ? `<div class="bonus"><small>Dazu</small>${extras.join("")}</div>` : ""}
 </section></div>`;
}
const claimLabel = (n) => (n || ["relic", "choice"].includes(g.p.offer?.q?.kind) ? "Belohnung annehmen" : "Nichts nehmen");
// What the black market dealer understands when you ask for a role.
const wishes = {
  "Günstige Kreatur": "Ein flinker Mitstreiter, der kaum etwas kostet",
  Spotremoval: "Etwas, das einen einzelnen Feind verschwinden lässt",
  "Card Draw": "Wissen aus verbotenen Büchern",
  Massremoval: "Ein Ende für alle auf dem Schlachtfeld",
  Ramp: "Mehr Mana, schneller als die anderen",
  Counterspell: "Ein Wort, das fremde Zauber erstickt",
  "Große Kreatur": "Ein Koloss, der das Feld beherrscht",
  Elf: "Verbündete aus den tiefen Wäldern",
  Farbfixing: "Ein Weg zu fremden Farben",
  "Artefakt/Verzauberung entfernen": "Ein Mittel gegen Gerät und Bann",
  Bounce: "Etwas, das Feinde dorthin zurückschickt, woher sie kamen",
  Discard: "Ein Flüstern, das dem Gegner Gedanken raubt",
  "Friedhof zurückholen": "Ein Ruf an die Gefallenen",
  Lebensgewinn: "Heiltränke und Segen",
};
const manaSymbol = (c) => sprite("mana" + c, hue[c]);
function blackMarket() {
  const m = g.market || {};
  const price = `1 ${sprite("gold")} 1 ${sprite("clue")}`;
  const head = `<div class="talk market"><div class="portrait">${bust("necro")}</div><div><h3>Der Schwarzmarkt</h3><small>Was suchst du? · ${price}</small></div></div>`;
  if (!marketRole || !m[marketRole])
    return `${head}<div class="wishes">${Object.keys(wishes)
      .map((r) => btn(wishes[r], "mrole", { role: r }, "wish", !m[r]))
      .join("")}</div>`;
  // Socket centres in pentagram.webp, in percent.
  const sockets = { W: [50, 17.4], U: [80.4, 39.4], B: [70.9, 74.3], R: [29.1, 74.3], G: [19.6, 39.4] };
  return `${head}<p class="flavor">„${e(wishes[marketRole])}“ – wähle deine Manafarbe.</p>
 <div class="pentagram">${Object.entries(sockets)
   .map(([c, [x, y]]) => {
     return `<button class="mana" style="left:${x}%;top:${y}%;--tone:${hue[c]}" data-action="market" data-body="${e(JSON.stringify({ role: marketRole, color: c }))}" ${m[marketRole].includes(c) ? "" : "disabled"} aria-label="${colors[c]}" title="${colors[c]}">${manaSymbol(c)}</button>`;
   })
   .join("")}</div>
 <div class="commands">${btn("Zurück", "mrole", { role: "" })}</div>`;
}
// Three free riddles per journey, then one master question for a spark.
function sphinxPage(p) {
  const s = p.sphinx || { asked: 0, right: 0 };
  const r = g.riddle;
  const lamps = `<span class="trial" aria-label="${s.right} von ${s.asked} Fragen richtig">${[0, 1, 2].map((i) => `<i class="${i < s.right ? "won" : i < s.asked ? "lost" : ""}"></i>`).join("")}</span>`;
  const head = `${encounterArt("sphinx", "Die geflügelte Sphinx unter den Sternbildern des Visitariums", !!r)}<h3>Die Enigmasphinx</h3><small>${r?.master ? "Die Meisterfrage" : r ? `Frage ${s.asked + 1} von 3` : ""}</small>${lamps}`;
  if (r)
    return `${head}<p class="flavor riddle">„${e(r.q)}“</p><div class="answers">${r.options.map(([answer, title]) => btn(title, "answer", { answer })).join("")}</div>`;
  if (s.asked < 3)
    return `${head}<p class="flavor">${s.asked ? "„Eine Tür fällt zu. Eine andere war nie geschlossen.“" : "„Drei Türen, kein Schloss. Der Schlüssel ist, was du gesehen hast.“"}</p>
 <div class="commands">${primary(s.asked ? "Nächste Frage" : "Rätsel hören", "riddle")}</div>`;
  if (g.master && g.stage === "Reise")
    return `${head}<p class="flavor">„Drei Türen stehen offen. Die vierte war immer hinter dir.“</p>
 <div class="commands">${rich("Meisterfrage " + orbs(1), "riddle", {}, "primary", !p.ap)}</div>`;
  return `${head}<p class="flavor">${s.right === 3 ? "„Du bist hindurch. Frag nicht, wohin.“" : s.right ? "„Halb gesehen ist doppelt geträumt. Komm wieder, wenn die Sterne anders stehen.“" : "„Auch Schweigen ist eine Antwort. Es wäre deine beste gewesen.“"}</p>`;
}
// Commodore Guff leads the adventurers' guild. He is helpful, but never without comment.
const guffLines = {
  donation: "Deine Bibliothek ist noch nicht groß genug! Eine Schande. Gegen eine kleine Spende, sagen wir alles, was du hast, könnte die Gilde aushelfen.",
  artifact: "Keine Münzen, keine Hinweise? Nun, da steckt doch ein Artefakt in deiner Tasche. Rein wissenschaftliches Interesse, versteht sich.",
  free: "Keine Münzen, keine Hinweise, nicht einmal ein rostiges Artefakt? Bemerkenswert. Nimm die Karten, bevor ich anfange, Mitleid zu empfinden.",
  sparks: "Du glühst ja noch vor Funken und bittest mich um Hilfe? Hinaus mit dir! Abenteuer erleben sich nicht von allein.",
  full: "Deine Bibliothek ist beachtlich. Für einen Anfänger. Komm wieder, wenn du etwas verloren hast.",
  done: "Schon wieder du? Ich leite eine Gilde, kein Waisenhaus. Auf der nächsten Etappe vielleicht.",
};
const guffAdvice = "Aber so ahnungslos kann ich dich nicht gehen lassen. Lies wenigstens diese Seite.";
function advice(key, line = "") {
  if (!g.advisers?.includes(key)) return "";
  return `${line ? `<p class="flavor">„${e(line)}“</p>` : ""}<div class="commands">${rich(`Um Rat fragen · +1 ${sprite("clue")}`, "counsel", { npc: key }, "primary")}</div>`;
}
function guffPage() {
  const d = g.guild;
  const help = d.state === "help";
  const cost = {
    donation: [g.p.coins ? `<b>${g.p.coins}</b>${sprite("gold")}` : "", g.p.hints ? `<b>${g.p.hints}</b>${sprite("clue")}` : ""].join(""),
    artifact: back("on"),
    free: "",
  }[d.price];
  return `<img class="guff" src="/guff.webp" width="288" height="192" alt="Commodore Guff mit Monokel und rotem Bart liest in seiner Bibliothek">
 <h3>Commodore Guff</h3><small>Abenteurergilde</small>
 <p class="flavor">„${e(guffLines[help ? d.price : d.state])}“</p>
 ${
   help
     ? `${flow(cost, `<b>${d.need}</b>${back("on")}`)}<div class="commands">${primary({ donation: "Spenden", artifact: "Artefakt hergeben", free: "Karten annehmen" }[d.price], "guild")}</div>`
     : advice("guff", guffAdvice)
 }`;
}
// Ali from Cairo runs the stall in the bazaar. Eight better cards per journey, sold means gone.
const aliLines = {
  rich: "Willkommen, willkommen! Anfassen kostet nichts. Atmen auch nicht. Alles andere schon.",
  some: "Ein einzelner Treasure? Nun gut. Schau dich ruhig bei den kleinen Preisen um.",
  broke: "Kein Treasure? Dann bewundere die Auslage. Aber mit den Händen auf dem Rücken.",
  empty: "Ausverkauft! Wer gestern gezögert hat, weint heute. Neue Ware kommt mit der nächsten Etappe.",
};
// Suleiman's bottle: Ali only hints at who lives in it.
function flask(p) {
  const i = g.bottle?.[0];
  return i
    ? `<p class="flavor">„Suleimans Flasche. Nicht schütteln, da wohnt jemand. Er treibt gern davon, wenn man ihn vernachlässigt. Der Stoische Champion wäre ganz vernarrt in ihn, falls er so etwas je zugeben würde.“</p>
 <div class="stall velvet"><div class="counter"><div class="ware">${mini(i)}<button type="button" class="tag" data-action="bottle" data-body="{}" aria-label="Suleimans Flasche für 3 Treasure kaufen" ${p.coins < 3 ? "disabled" : ""}>${sprite("gold").repeat(3)}</button></div></div></div>`
    : "";
}
// Brooches, a talisman and Aladdin's ring lie in velvet next to it, each piece once per customer or once at all.
function jewels(p) {
  const left = g.cameos || [];
  return left.length
    ? `<p class="flavor">„Und hier der Schmuck. Jedes Stück ein Unikat, jede Herkunft eine Geschichte, keine davon wahr.“</p>
 <div class="stall velvet"><div class="counter">${left
   .map((i) => `<div class="ware">${mini(i)}<button type="button" class="tag" data-action="cameo" data-body="${e(JSON.stringify({ card: i }))}" aria-label="${e(g.cards[i].name_de || g.cards[i].name)} für 2 Treasure kaufen" ${p.coins < 2 ? "disabled" : ""}>${sprite("gold").repeat(2)}</button></div>`)
   .join("")}</div></div>`
    : "";
}
function stall() {
  const p = g.p,
    ware = g.bazaar || [];
  const mood = !ware.length ? "empty" : !p.coins ? "broke" : p.coins < 2 ? "some" : "rich";
  return `<img class="guff" src="/ali.webp" width="288" height="192" alt="Ali aus Kairo steht mit Turban und Lächeln hinter seinem Stand im Basar">
 <h3>Ali aus Kairo</h3><small>Der Stand im Basar</small>
 <p class="flavor">„${e(aliLines[mood])}“</p>
 ${
   ware.length
     ? `<div class="stall"><div class="awning" aria-hidden="true"></div><div class="counter">${ware
         .map((i) => {
           const cost = g.prices?.[i] || 1;
           return `<div class="ware">${mini(i)}<button type="button" class="tag" data-action="bazaar" data-body="${e(JSON.stringify({ card: i }))}" aria-label="${e(g.cards[i].name)} für ${cost} Treasure kaufen" ${p.coins < cost ? "disabled" : ""}>${sprite("gold").repeat(cost)}</button></div>`;
         })
         .join("")}</div></div>`
     : ""
 }${jewels(p)}${flask(p)}`;
}
// Mangara of Corondor, the diplomat, rewards those who served a region in every way.
function mangaraPage() {
  const c = g.p.loc,
    { wants, cards } = g.mangara;
  for (const k in tribute) if (!cards[k]?.includes(tribute[k])) delete tribute[k];
  const missing = [...wants].filter((k) => !cards[k].length);
  return `<img class="guff" src="/mangara.webp" width="288" height="192" alt="Mangara von Corondor mit weißem Bart und Bernsteinstab, fünf Diamanten schweben über der Hand">
 <h3>Mangara von Corondor</h3><small>Der Diplomat</small>
 <p class="flavor">„Du hast dieser Region auf jede Weise gedient. Doch Frieden braucht alle Seiten. Bring mir ein Zeichen von beiden Nachbarn, und ich gebe dir, was ich hüte.“</p>
 ${flow([...wants].map((k) => back("on tint", hue[k])).join(""), sprite("gem", hue[c]))}
 ${[...wants]
   .map((k) =>
     cards[k].length
       ? `<p class="pickline">Zeichen aus <b style="color:${hue[k]}">${loc(k)}</b></p><div class="hand small sacrifices">${cards[k].map((i) => `<button class="choose tribute ${i === tribute[k] ? "on" : ""}" data-action="tribute" data-body="${e(JSON.stringify({ card: i, side: k }))}" aria-pressed="${i === tribute[k]}">${mini(i)}</button>`).join("")}</div>`
       : `<p class="pickline">Dir fehlt noch eine Karte aus <b style="color:${hue[k]}">${loc(k)}</b>.</p>`,
   )
   .join("")}
 ${missing.length ? "<p>Mangara wartet, aber vielleicht kommt dir jemand zuvor.</p>" : `<div class="commands">${primary("Frieden schließen", "peace", {}, Object.keys(tribute).length !== 2)}</div>`}`;
}
// The shrine at the Reflecting Pool turns basic lands into others, as many as you like.
const most = (k) => g.p.lands[k] + g.landstock.free[k];
function shrine(p) {
  const key = JSON.stringify(p.lands),
    total = Object.values(p.lands).reduce((a, b) => a + b, 0);
  if (wish.key !== key) wish = { key, lands: { ...p.lands } };
  const head = `${encounterArt("shrine", "Fünf Farben spiegeln sich im Wasser des Schreins", total > 0)}<h3>Der Schrein am Reflecting Pool</h3><p class="flavor">Was ins Wasser blickt, kommt in einer anderen Farbe wieder heraus. So oft du willst.</p>${callings(p)}${debt()}`;
  if (!total) return `${head}<p>Du hast noch keine Standardländer.</p>`;
  return `${head}<div class="basins">${entries(lands)
    .map(
      ([k, name]) =>
        `<div class="basin" style="--tone:${hue[k]}">${manaSymbol(k)}<label for="wish${k}">${name}<small>du hast ${p.lands[k]} · ${g.landstock.free[k]} frei</small></label>${btn("−", "pour", { k, n: -1 }, "step")}<input id="wish${k}" data-wish="${k}" type="number" inputmode="numeric" min="0" max="${Math.min(total, most(k))}" value="${wish.lands[k]}" aria-label="${name}">${btn("+", "pour", { k, n: 1 }, "step")}</div>`,
    )
    .join("")}</div><p class="pickline" id="wishleft"></p><div class="commands">${primary("Länder verwandeln", "shrine")}${btn("Zurücksetzen", "pour", {})}</div>`;
}
// Keep the sum right without redrawing the page, so typing is not interrupted.
function balance() {
  const left = $("wishleft");
  if (!left || !g.p) return;
  const sum = (x) => Object.values(x).reduce((a, b) => a + b, 0);
  const free = sum(g.p.lands) - sum(wish.lands);
  // A colour that has run dry is worth a word, but only once somebody reaches for it.
  const dry = entries(wish.lands).find(([k, n]) => n > g.p.lands[k] && n >= most(k))?.[0];
  left.innerHTML = (dry ? `Mehr ${labels[dry]} spiegeln sich nicht im Becken.<br>` : "") + (free ? `Noch <b>${free}</b> ${free === 1 ? "Land" : "Länder"} zu verteilen` : "Alle Länder sind verteilt.");
  for (const el of document.querySelectorAll("[data-wish]")) {
    const n = wish.lands[el.dataset.wish];
    if (document.activeElement !== el || +el.value !== n) el.value = n;
  }
  for (const b of document.querySelectorAll('[data-action="pour"].step')) {
    const { k, n } = JSON.parse(b.dataset.body);
    b.disabled = n > 0 ? free < 1 || wish.lands[k] >= most(k) : wish.lands[k] < 1;
  }
  const go = document.querySelector('[data-action="shrine"]');
  if (go) go.disabled = free !== 0 || JSON.stringify(wish.lands) === JSON.stringify(g.p.lands);
}
function pour(k, n) {
  const sum = (x) => Object.values(x).reduce((a, b) => a + b, 0);
  const free = sum(g.p.lands) - sum(wish.lands);
  wish.lands[k] = Math.max(0, Math.min(wish.lands[k] + free, most(k), Math.round(n) || 0));
  balance();
}
document.addEventListener("input", (ev) => {
  const k = ev.target.dataset?.wish;
  if (k && ev.target.value !== "") pour(k, +ev.target.value);
});
document.addEventListener("focusout", (ev) => ev.target.dataset?.wish && balance());

// ── Agatha's cauldron ───────────────────────────────────────────
const mixed = (a, b) => ["W", "U", "B", "R", "G"].filter((c) => (a + b).includes(c)).join("");
function cauldronPage() {
  const { used, cards } = g.cauldron;
  ingredients = ingredients.filter((i) => cards.includes(i));
  const tint = ingredients.map((i) => hue[g.cards[i].color[0]] || "#8a93a8"),
    able = cards.length > 1;
  const line = used
    ? "Geduld. Ein guter Sud will ruhen. Komm auf der nächsten Etappe wieder zu mir."
    : retort
      ? retort
      : able
      ? "Komm ruhig näher. Zwei Farben gibst du mir, und eine Seele mit beiden steigt heraus."
      : "Mit leeren Händen? Bring mir zwei Karten verschiedener Farben, dann zeige ich dir etwas.";
  const row = (i) => {
    const on = ingredients.includes(i),
      off = !on && ingredients.length > 1;
    return `<button class="choose ingredient ${on ? "on" : ""}" data-action="ingredient" data-body="${e(JSON.stringify({ card: i }))}" aria-pressed="${on}" ${off ? "disabled" : ""}>${mini(i)}</button>`;
  };
  return `<div class="kettle ${tint.length ? "tinted" : ""}" style="--a:${tint[0] || "transparent"};--b:${tint[1] || tint[0] || "transparent"}"><img class="guff" src="/agatha.webp" width="288" height="192" alt="Agatha mit Hexenhut, langem rotem Haar und schulterfreiem Abendkleid rührt in ihrem eisernen Seelenkessel"><i class="brew"></i>${[0, 1, 2, 3].map((n) => `<i class="bubble" style="--n:${n}"></i>`).join("")}</div>
 <h3>Agatha</h3><small>Der Seelenkessel</small>
 <p class="flavor">„${line}“</p>
 ${
   used || !able
     ? ""
     : `${flow([0, 1].map((n) => (tint[n] ? back("on tint", tint[n]) : back())).join(""), `<i class="cb ${tint.length > 1 ? "on" : ""} both" style="--c:${tint[0] || "#4a5168"};--d:${tint[1] || "#4a5168"}"></i>`)}<div class="hand small sacrifices">${cards.map(row).join("")}</div>
 <div class="commands">${primary("In den Kessel werfen", "brew", {}, ingredients.length !== 2)}</div>`
 }`;
}
// Agatha has standards: what she will not brew, she hands back with a remark.
const retorts = {
  artifact: [
    "Blech und Zahnräder? Ich braue Seelen, ich betreibe keine Schmiede.",
    "Ein Artefakt. Wie rührend. Mein Kessel ist aus Eisen, er muss nicht auch noch welches essen.",
  ],
  empty: ["Diese Karte hat keine Farbe, und ohne Farbe hat sie mir auch nichts zu erzählen."],
  gold: ["Diese Karte trägt bereits mehr als eine Seele. Ich vollende Werke, ich wiederhole sie nicht."],
  same: [
    "Welch langweiliges Rezept. Das ist unter meiner Würde.",
    "Zweimal dieselbe Farbe? Das ist kein Zaubertrank, das ist eine Suppe.",
  ],
  used: ["Diesen Zaubertrank habe ich schon zu oft gebraut. Überrasche mich mit anderen Zutaten."],
};
function refusal([a, b]) {
  const cards = [g.cards[a], g.cards[b]];
  if (cards.some((c) => c.tags.includes("Artefakt"))) return "artifact";
  if (cards.some((c) => !c.color)) return "empty";
  if (cards.some((c) => c.color.length > 1)) return "gold";
  if (cards[0].color === cards[1].color) return "same";
  return g.cauldron.recipes.includes(mixed(cards[0].color, cards[1].color)) ? "" : "used";
}
function decline(why) {
  retort = retorts[why][Math.floor(Math.random() * retorts[why].length)];
  ingredients = [];
  chime("fail");
  render();
  const sheet = $("location");
  if (sheet) sheet.scrollTop = 0;
  if (motion()) document.querySelector(".kettle")?.animate([{ translate: "0" }, { translate: "-6px" }, { translate: "5px" }, { translate: "-3px" }, { translate: "0" }], { duration: 320 });
}
// Both cards tumble into the brew, it takes their colours and boils over.
async function stew() {
  const pot = document.querySelector(".kettle .brew");
  if (!pot || !motion()) return;
  const sheet = $("location");
  if (sheet) sheet.scrollTop = 0;
  pot.scrollIntoView({ block: "center" });
  const to = pot.getBoundingClientRect(),
    x = to.left + to.width / 2,
    y = to.top + to.height / 2;
  const colours = ingredients.map((i) => hue[g.cards[i].color]);
  const splash = (tint, n) => {
    for (let j = 0; j < n; j++) {
      const s = document.createElement("i");
      s.className = "grit";
      s.style.cssText = `left:${x}px;top:${y}px;background:${tint}`;
      document.body.appendChild(s);
      const dx = (Math.random() - 0.5) * to.width * 1.1,
        dy = -40 - Math.random() * 80;
      s.animate([{ translate: "0 0" }, { translate: `${dx * 0.6}px ${dy}px`, offset: 0.45 }, { translate: `${dx}px 20px`, opacity: 0 }], { duration: 620, easing: "ease-out" }).finished.then(() => s.remove());
    }
  };
  await Promise.all(
    ingredients.map((i, n) => {
      const ghost = document.createElement("div");
      ghost.className = "ghost";
      ghost.innerHTML = mini(i);
      const w = 92,
        h = 128,
        side = n ? 1 : -1;
      ghost.style.cssText = `left:${x - w / 2}px;top:${y - h / 2}px;width:${w}px;height:${h}px`;
      document.body.appendChild(ghost);
      return ghost
        .animate(
          [
            { translate: `${side * 150}px 90px`, rotate: "0deg", scale: 0.7, opacity: 0 },
            { translate: `${side * 82}px -110px`, rotate: `${side * 30}deg`, scale: 1, opacity: 1, offset: 0.45 },
            { translate: "0 0", rotate: `${side * 300}deg`, scale: 0.12, opacity: 1 },
          ],
          { duration: 900, delay: n * 380, easing: "ease-in", fill: "both" },
        )
        .finished.then(() => {
          ghost.remove();
          chime("plop");
          splash(colours[n], 14);
        });
    }),
  );
  chime("brew");
  document.querySelector(".kettle")?.animate([{ filter: "brightness(1)" }, { filter: "brightness(2.2) saturate(1.4)", offset: 0.6 }, { filter: "brightness(1.2)" }], { duration: 620 });
  colours.forEach((c) => splash(c, 18));
  await new Promise((done) => setTimeout(done, 560));
}

// ── The runes of the academy ────────────────────────────────────
const pause = (ms) => new Promise((done) => setTimeout(done, ms));
// ── The shooting range of Benalia ───────────────────────────────
const SWEEP = 1700; // milliseconds the sight needs from one end of the wall to the other
const sightAt = () => {
  const t = ((performance.now() - aim.since) / SWEEP) % 2;
  return (t < 1 ? t : 2 - t) * 100;
};
function rangePage() {
  const { hits, over, goal, size, grand, fire } = g.range;
  const good = hits.filter(Boolean).length,
    spell = e(g.cards[fire]?.name_de || g.cards[fire]?.name || "Feuer");
  const line = fire
    ? over
      ? [
          "Kein Treffer, aber der Gemüsegarten brennt. Ich lasse das als Meinung gelten.",
          "Einer saß. Das Ziel raucht jetzt. Es hatte gerade damit aufgehört.",
          "Zwei Treffer. Die Kanoniere haben kurz aufgeblickt. Das tun sie sonst nur beim Essen.",
          "Dreimal Feuer, dreimal Treffer. Nimm die Ork-Kanoniere mit. Bitte weit weg.",
        ][good]
      : goal == null
        ? `Ahhh, ein Feuermagier. ‚${spell}‘, ich rieche es bis hierher. Dann heizen wir die Sache etwas auf. Triff dreimal, und meine Ork-Kanoniere folgen dir. Freiwillig, sie mögen Rauch.`
        : [`Einmal ‚${spell}‘, bitte. Das Ziel brennt schon, es ist also eingeweiht.`, "Noch heißer. Riechst du das? Das war mein Umhang.", "Der letzte Bolzen. Triff das Ziel, nicht Benalia."][hits.length]
    : over
    ? [
        "Das Ziel ist wohlauf. Es lässt dich herzlich grüßen.",
        "Einer saß. Schlag dein Lager auf, aber bitte hinter der Ballista.",
        "Zwei Treffer. In Friedenszeiten nennt man das Begabung.",
        "Drei Bolzen, drei Treffer. Ich würde applaudieren, doch dann hört man mein eigenes Wort nicht mehr.",
      ][good]
    : goal == null
      ? `Drei Bolzen, ein Ziel, und es wird jedes Mal kleiner. Wer trifft, darf bei den Daru lagern.${grand ? " Und wer dreimal trifft, nimmt eine Ballista mit nach Hause." : ""}`
      : ["Ruhig atmen. Schieß, wenn das Visier über dem Ziel steht. Es läuft nicht weg, es hängt.", "Etwas kleiner nun. Du hattest es ja auch zu bequem.", "Der letzte Bolzen. Benalia blinzelt nicht."][hits.length];
  const pips = `<ul class="shots" aria-label="${good} Treffer">${[0, 1, 2].map((n) => `<li class="${n < hits.length ? (hits[n] ? "hit" : "miss") : ""}">${sprite("target")}</li>`).join("")}</ul>`;
  const head = `<h3>Torsten von Ursus</h3><small>${fire ? "Feuerprobe" : "Schießübung"}</small>`;
  if (over || goal == null)
    return `<img class="guff" src="/torsten.webp" width="288" height="192" alt="Torsten von Ursus mit Flügelhelm und Schnurrbart steht neben seiner Ballista vor den Mauern Benalias">
 ${head}<p class="flavor">„${line}“</p>
 ${over ? pips : `<div class="commands">${primary(fire ? "Feuer frei" : "An die Ballista", "shoot")}</div>`}`;
  return `<button type="button" class="butts ${fire ? "ablaze" : ""}" data-action="shoot" data-body="{}" aria-label="Schießen">
 <span class="mark" style="left:${goal}%;width:${size * 2}%">${sprite("target")}</span><span class="sight" id="sight" style="left:${aim.at ?? sightAt()}%">${sprite("sight")}</span></button>
 ${pips}${head}<p class="flavor">„${line}“</p>`;
}
(function sweep() {
  const el = document.getElementById("sight");
  if (el) el.style.left = (aim.at ?? sightAt()) + "%";
  requestAnimationFrame(sweep);
})();
// The moment the finger touches the screen counts, not the moment it leaves.
document.addEventListener("pointerdown", (ev) => {
  if (ev.target.closest(".butts") && !aim.busy && !working) aim.at = sightAt();
});
document.addEventListener("pointerup", (ev) => {
  if (!aim.busy && !ev.target.closest(".butts")) aim.at = null;
});
document.addEventListener("pointercancel", () => {
  if (!aim.busy) aim.at = null;
});
// The bolt flies to where the sight stood. Returns that place, or nothing while another bolt is in the air.
async function loose() {
  if (aim.busy) return null;
  const at = (aim.at ??= sightAt()),
    hit = Math.abs(at - g.range.goal) <= g.range.size,
    box = document.querySelector(".butts");
  aim.busy = true;
  chime("shoot");
  if (box && motion()) {
    const bolt = document.createElement("span");
    bolt.className = "bolt";
    bolt.innerHTML = sprite("bolt");
    box.appendChild(bolt);
    await bolt.animate(
      [
        { left: "50%", top: "76%", scale: 1.9 },
        { left: at + "%", top: "37%", scale: 0.8 },
      ],
      { duration: 260, easing: "ease-in", fill: "forwards" },
    ).finished;
  }
  chime(hit ? "hit" : "miss");
  navigator.vibrate?.(hit ? 40 : 12);
  if (motion()) document.querySelector(hit ? ".butts .mark" : ".butts > .sight")?.animate(hit ? [{ rotate: "0deg", scale: 1 }, { rotate: "-12deg", scale: 1.25 }, { rotate: "8deg", scale: 1.1 }, { rotate: "0deg", scale: 1 }] : [{ opacity: 1 }, { opacity: 0.2 }, { opacity: 1 }], { duration: 420 });
  await pause(560);
  setTimeout(() => (aim = { since: performance.now(), at: null, busy: false }), 250);
  return at;
}
// ── The Brass Herald ────────────────────────────────────────────
function heraldPage() {
  return `<img class="guff" src="/herald.webp" width="288" height="192" alt="Der Messingherold, ein Golem mit leuchtenden Augen, hebt sein geschwungenes Horn vor einem Gewitterhimmel">
 <h3>Der Messingherold</h3>
 <p class="flavor">„Sechs auf einen Streich, und alle vom selben Volk. Man hört bereits von euch, nur leider viel zu leise. Erlaube mir, das zu ändern.“</p>
 <div class="commands">${primary("Seine Dienste annehmen", "herald")}</div>`;
}
// ── The keepers of Kookus and their stolen lamp ─────────────────
// Who has it: portrait, what the goblins remember, what the thief says when asked.
const thieves = {
  agatha: ["Agatha", "Rote Haare, großer Hut, rührt in einem Kessel. Wir sagten Suppe. Danach durften wir nicht mehr zusehen.", "Die Lampe? Ich wollte Tee darin kochen. Der Tee hat geantwortet. Nimm sie bitte mit, ich trinke lieber schweigend."],
  torsten: ["Torsten von Ursus", "Flügel am Helm, kann aber nicht fliegen. Wir haben gefragt. Dann hat er auf uns gezielt, sehr höflich.", "Gestohlen? Sichergestellt. Als Zielscheibe war sie leider ungeeignet. Sie schießt zurück."],
  ali: ["Ali aus Kairo", "Turban, Lächeln und ein Stand voller Dinge, die gestern noch anderen gehörten.", "Diese Lampe? Unverkäuflich. Wirklich, ich habe es versucht. Sie beleidigt die Kundschaft. Für dich geschenkt, und sprich nie wieder davon."],
  guff: ["Commodore Guff", "Ein Glas vor dem Auge, ein roter Bart und die Nase im Buch. Er wusste schon vorher, dass wir ihn beschreiben.", "Geliehen, nicht gestohlen! Ich brauchte eine Leselampe. Dass jemand darin wohnt, steht ja erst im Nachwort."],
  champion: ["Der Stoische Champion", "Ein goldener Schild, in dem jemand sehr Hässliches wohnt. Wir haben gewinkt. Er hat zurückgewinkt.", "Ich nahm sie, um meine Geduld zu prüfen. Er redet auch nachts. Die Prüfung ist hiermit bestanden."],
  tocasia: ["Tocasia", "Brille, Spitzhacke, überall Sand. Schimpft, wenn man auf Scherben tritt. Dort sind nur Scherben.", "Ich hielt sie für ein Relikt der Thran. Dann hat sie geniest. Bring sie fort, bevor ich sie einordnen muss."],
};
function keepersPage() {
  const { cost, lamp, found, thief } = g.keepers;
  const line = lamp
    ? "Du hast sie! Wir haben sie! Alle haben sie! Reib sie, Hoheit, reib sie, und wir folgen dir ins Feuer. Dort wohnen wir ohnehin."
    : found
      ? "Jemand hat unsere Lampe zurückgeholt. Nur leider nicht zu uns. Frag nett oder tausch. Wir können beides nicht."
      : thief
        ? "Wer die Lampe hat? " + thieves[thief][1]
        : "Vier Hüter, ein Dschinn, keine Lampe. Man hat uns bestohlen! Sonst machen das immer wir.";
  return `<img class="guff" src="/keepers.webp" width="288" height="192" alt="Vier Goblins mit gehörnten Kappen stehen im Feuerschein um ein leeres Kissen, über dem der Umriss einer Lampe schwebt">
 <h3>Die Hüter von Kookus</h3>
 <p class="flavor">„${line}“</p>
 ${lamp ? `<div class="commands">${rich("Die Lampe reiben " + orbs(cost), "take", { key: "kookus" }, "primary", g.p.ap < cost)}${g.p.ap < cost ? `<small class="lacking">Dafür reichen deine Funken nicht.</small>` : ""}</div>`
   : found || thief ? ""
   : `<div class="commands">${primary("Wer war es?", "listen")}</div>`}`;
}
// Kookus is gone, his lamp stayed. It is dusty, and it is not empty.
function polishPage() {
  const { cost, left, wiped } = g.polish;
  const [line, buttons] = wiped
    ? ["Du reibst und reibst. Sie glänzt längst, und niemand beschwert sich darüber. Wirklich niemand.", ""]
    : !left
      ? ["An der Tülle hängt ein Zettel: Unbekannt verzogen. Bitte keine Wünsche einwerfen. Mitnehmen oder putzen, beides geht nicht.", primary("Die Lampe mitnehmen", "touch", { take: true }) + btn("Lieber putzen", "touch", { take: false })]
      : ["Kookus ist ausgezogen? Endlich. Er hat geschnarcht. Putz die Lampe, sie ist eine Zumutung. Dann reden wir über meine Dienste.",
          rich("Die Lampe putzen " + orbs(cost), "take", { key: "lampe" }, "primary", g.p.ap < cost) + (g.p.ap < cost ? `<small class="lacking">Dafür reichen deine Funken nicht.</small>` : "")];
  return `<img class="guff" src="/${left ? "lamp" : "lamp-empty"}.webp" width="288" height="192" alt="${left ? "Eine goldene Lampe steht auf einem Kissen, blauer Rauch steigt auf und formt einen Dschinn mit verschränkten Armen" : "Eine goldene Lampe steht still auf einem Kissen in einer dunklen Höhle"}">
 <h3>Die verlassene Lampe</h3>
 <p class="flavor">„${line}“</p>
 ${buttons ? `<div class="commands">${buttons}</div>` : ""}`;
}
function thiefPage() {
  const [name, , line] = thieves[g.thief];
  return `${g.thief === "champion" ? championArt() : encounterArt(g.thief, name)}
 <h3>${name}</h3><small>Du fragst nach der gestohlenen Lampe</small>
 <p class="flavor">„${line}“</p>
 <div class="commands">${primary("Die Lampe mitnehmen", "lamp")}</div>`;
}
// ── The contested cliffs: what the hunt still asks for ──────────
function cliffsPage() {
  const { forest, mountain, beasts, need } = g.cliffs;
  const mark = (ok, text) => `<li class="${ok ? "done" : ""}">${text}${ok ? " ✓" : ""}</li>`;
  return `<div class="talk q-legend cold"><div class="portrait">${sprite("gem", "#ffd36b")}</div><div><h3>Die umkämpften Klippen</h3><small>Zwischen Llanowar und Shiv</small></div></div>
 <p class="flavor">„An diesen Klippen wird gejagt. Bring ein eigenes Rudel mit, dann gehörst du zu den Jägern. Ohne gehörst du zum Abendessen.“</p>
 <ul class="wants signs">${mark(forest, `${manaSymbol("G")} Wald`)}${mark(mountain, `${manaSymbol("R")} Gebirge`)}${mark(beasts >= need, `Bestien ${Math.min(beasts, need)} / ${need}`)}</ul>`;
}
// ── The call of the kin and the altar ───────────────────────────
const tribes = { Elf: "Elfen", Goblin: "Goblins", Zombie: "Zombies", Soldier: "Soldaten", Beast: "Bestien" };
const riteTile = (a, on, i, body, note = "") => `<button class="choose ingredient ${on ? "on" : ""}" data-action="${a}" data-body="${e(JSON.stringify(body))}" aria-pressed="${on}">${mini(i)}${note}</button>`;
function kinPage() {
  const { used, cost, need, goal, tribes: all } = g.kin;
  const x = all.find((t) => t.tribe === rite.tribe),
    name = x && tribes[x.tribe],
    treasure = x && x.free && x.n >= goal;
  const line = treasure
    ? `${x.n} ${name} folgen dir. Nimm, was ihnen gehört. Sie bestehen darauf.`
    : used
      ? "Der Wald ist heiser. Auf der nächsten Etappe trägt er deinen Ruf wieder."
      : !x
        ? "Ruf hinein, und der Wald ruft weiter. Es kommt, wer dich schon kennt. Und die größte Herde hütet etwas."
        : x.n < need
          ? `${name} kommen nicht zu Fremden. Bring einen von ihnen mit, dann reden wir.`
          : x.left
            ? `${name}! Man hört sie schon durchs Unterholz brechen.`
            : `Alle ${name} haben bereits jemanden gefunden.`;
  const call = x && !used && x.n >= need && x.left;
  return `${vista("S")}<h3>Ruf der Sippe</h3>
 <p class="flavor">„${line}“</p>
 <div class="hand small packs kin">${all.map((t) => (t.card ? riteTile("tribe", t.tribe === rite.tribe, t.card, { tribe: t.tribe }, `<b>${tribes[t.tribe]} ${Math.min(t.n, goal)} / ${goal}</b><small>${t.free ? "Schatz wartet" : t.holder && g.players[t.holder] ? "bei " + e(g.players[t.holder].name) : "vergeben"}</small>`) : "")).join("")}</div>
 <div class="commands">${treasure ? primary("Den Schatz annehmen", "heirloom", { tribe: x.tribe }) : ""}${used || g.stage !== "Reise" ? "" : rich((name ? name + " rufen " : "Rufen ") + orbs(cost), "kin", { tribe: rite.tribe }, treasure ? "" : "primary", !call || g.p.ap < cost)}${!used && g.stage === "Reise" && g.p.ap < cost ? `<small class="lacking">Du hast keine Funken mehr.</small>` : ""}</div>`;
}
const tribeOf = (i) => (g.cards[i].type?.split("—")[1] || "").trim().split(/\s+/).filter(Boolean);
// Constructs may be laid down, but the altar only sneers at them.
const hollowLines = [
  "Das tickt nur. Die Toten haben gelauscht und sich beleidigt wieder hingelegt.",
  "Kein Blut, kein Schrei, nur Öl. Damit weckt man keinen Toten, damit weckt man höchstens einen Schmied.",
  "Ich habe nach der Seele gesucht. Gefunden habe ich eine Schraube.",
];
function altarPage() {
  const { cost, cards, hollow, need, secret } = g.altar;
  rite.victims = rite.victims.filter((i) => cards.includes(i));
  if (rite.hollow && !hollow.includes(rite.hollow)) rite.hollow = false;
  const n = rite.victims.length,
    kindred = n > 1 && tribeOf(rite.victims[0]).some((w) => rite.victims.every((i) => tribeOf(i).includes(w))),
    ready = n === 1 || (n === need && kindred && secret);
  const line = rite.hollow
    ? hollowLines[hollow.indexOf(rite.hollow) % hollowLines.length]
    : !cards.length
    ? "Der Altar wartet. Etwas unter dem Tuch auch. Bring ein Lebewesen mit."
    : n === 1
      ? `${e(g.cards[rite.victims[0]].name_de || g.cards[rite.victims[0]].name)}? Leg es hin. Es merkt sich den Weg zurück.`
      : n && !kindred
        ? "Ein Durcheinander. Der Patriarch nimmt nur ganze Familien."
        : n && n < need
          ? "Zwei vom selben Volk. Unter dem Tuch hat sich gerade etwas bewegt."
          : n
            ? "Drei vom selben Volk. Der Patriarch erhebt sich. Das tut er sonst nie."
            : `Lege ein Lebewesen auf den Altar. Du lernst dafür, wie man Tote weckt.${secret ? " Bei drei vom selben Volk hebt sich sogar das Tuch." : ""}`;
  return `<img class="guff" src="/altar.webp" width="288" height="192" alt="Die Nekromantin mit weinroter Kapuze und grün glimmenden Augen hält eine Hand über die leuchtende Schale auf ihrem Altar">
 <h3>Der Altar von Urborg</h3><small>Die Nekromantin</small>
 <p class="flavor">„${line}“</p>
 ${secret ? `<div class="hand small">${mini(secret)}</div>` : ""}
 ${cards.length ? `<p class="pickline">Deine Kreaturen</p><div class="hand small sacrifices">${cards.map((i) => riteTile("victim", rite.victims.includes(i) || rite.hollow === i, i, { card: i })).join("")}</div>
 <div class="commands">${rich((n === need && ready ? "Dem Patriarchen geben " : "Opfern ") + orbs(cost), "altar", { cards: rite.victims }, "primary", !!rite.hollow || !ready || g.p.ap < cost)}${g.p.ap < cost ? `<small class="lacking">Du hast keine Funken mehr.</small>` : ""}</div>` : ""}`;
}
// ── The Stoic Champion: a card for the start of a cycling deck ──
function championArt() {
  const home = hue[g.players[g.me]?.home] || "#93bdff";
  return `<div class="guff champion"><img src="/champion.webp" width="288" height="192" alt="Der Stoische Champion mit Kriegshammer. In seinem goldenen Schild siehst du dich selbst."><span class="mirror" style="--home:${home}">${bust(playerLook(g.me))}</span></div>`;
}
function championPage() {
  const { used, cards, packs, cost } = g.champion;
  if (!packs.some((x) => x.name === training.pack)) training.pack = "";
  if (!cards.includes(training.card)) training.card = "";
  const pack = packs.find((x) => x.name === training.pack);
  const line = used
    ? "Genug für heute. Auch Gelassenheit will geübt sein. Komm auf der nächsten Etappe wieder."
    : !cards.length
      ? "Du hast nichts, was du fortwerfen könntest. Beneidenswert. Komm wieder, wenn du etwas besitzt."
      : pack
        ? "Eine gute Wahl. Nun trenne dich von etwas. Es tut nur beim ersten Mal weh."
        : "Nimm eines meiner Bündel und wirf dafür etwas fort. Ich habe es mit meinem Zorn versucht. Er kam doppelt so groß zurück.";
  const tile = (a, on, i, body, note = "") => `<button class="choose ingredient ${on ? "on" : ""}" data-action="${a}" data-body="${e(JSON.stringify(body))}" aria-pressed="${on}">${mini(i)}${note}</button>`;
  return `${championArt()}
 <h3>Der Stoische Champion</h3>
 <p class="flavor">„${line}“</p>
 ${
   used || !cards.length
     ? ""
     : `<div class="hand small packs">${packs.map((x) => tile("pack", x.name === training.pack, x.card, { pack: x.name }, `<b>${x.n}× + ${x.extra} Cycling</b>`)).join("")}</div>
 ${pack ? `<p class="pickline">Welche Karte gibst du dafür her?</p><div class="hand small sacrifices">${cards.map((i) => tile("gift", i === training.card, i, { card: i })).join("")}</div>` : ""}
 <div class="commands">${rich("Tauschen " + orbs(cost), "champion", { pack: training.pack, card: training.card }, "primary", !pack || !training.card || g.p.ap < cost)}${g.p.ap < cost ? `<small class="lacking">Du hast keine Funken mehr.</small>` : ""}</div>`
 }`;
}
// Socket centres on the painted disc, in percent of the whole illustration.
const runeSockets = { W: [50, 40.2], U: [75.4, 55.2], B: [66.1, 80.4], R: [33.9, 80.4], G: [24.6, 55.2] };
function runePage() {
  const { n, over, seq, last } = g.circle;
  const line = over
    ? n === last
      ? "Der Kreis verneigt sich vor dir. So weit kommen nur wenige."
      : "Die Steine sind dunkel. Auf der nächsten Etappe singen sie wieder."
    : n
      ? rune.busy
        ? "Sieh hin und hör zu …"
        : "Jetzt du. Berühre die Steine in derselben Reihenfolge."
      : "Fünf Steine, fünf Stimmen. Sie singen dir etwas vor, und du antwortest.";
  const steps = [3, 4, 6, 8, 10].map((k) => `<li class="${n > k || (over && n === last) ? "won" : ""}"><b>${k}</b>${{ 3: `1 ${sprite("clue")}`, 4: "1 Karte", 6: "2 Karten", 8: "2 Karten + Buch", 10: "3 Karten + Buch" }[k]}</li>`).join("");
  const stones = entries(runeSockets)
    .map(([c, [x, y]]) => {
      return `<button type="button" class="mana" data-stone="${c}" style="left:${x}%;top:${y}%;--tone:${hue[c]}" data-action="stone" data-body='{"c":"${c}"}' aria-label="Runenstein ${colors[c]}">${manaSymbol(c)}</button>`;
    })
    .join("");
  return `<div class="runes ${over ? "dark" : ""} ${n && !over && !rune.busy ? "yours" : ""}">${stones}</div>
 <h3>Die Runen der Akademie</h3>
 <p class="flavor" id="runeline">„${line}“</p>
 <ul class="runesteps">${steps}</ul>
 ${n ? (over ? "" : `<p class="pickline runecount">${n} Runen · <b>${rune.guess.length} / ${n}</b></p>`) : `<div class="commands">${primary("Den Kreis berühren", "runes")}</div>`}`;
}
function flash(c, ms = 380) {
  const el = document.querySelector(`[data-stone="${c}"]`);
  if (!el) return false;
  chime("rune" + c);
  el.classList.add("lit");
  setTimeout(() => el.classList.remove("lit"), ms);
  return true;
}
// Plays the part of the sequence that is due, once per round.
async function sing() {
  const c = g?.circle;
  if (!c || c.over || !c.n || rune.busy || rune.shown === c.n || !document.querySelector(".runes")) return;
  rune = { guess: "", busy: true, shown: c.n };
  document.querySelector(".runes").classList.remove("yours");
  const seq = c.seq,
    // Even pace at first, from the sixth rune on every round is faster.
    beat = c.n < 6 ? 620 : 520 - 40 * (c.n - 6);
  const line = $("runeline");
  if (line) line.textContent = "„Sieh hin und hör zu …“";
  await pause(900);
  // Cards just won take the stage first.
  while (document.querySelector(".arrival, #landfall")) await pause(200);
  for (const s of seq) {
    // Whoever turns the page meanwhile sees the round again from the start.
    if (!flash(s, beat * 0.62)) {
      rune = { guess: "", busy: false, shown: 0 };
      return;
    }
    await pause(beat);
  }
  rune.busy = false;
  render();
}
async function touch(c) {
  const due = g.circle;
  if (!due?.n || due.over || rune.busy || working) return;
  flash(c, 260);
  rune.guess += c;
  const count = document.querySelector(".runecount b"),
    right = due.seq.startsWith(rune.guess);
  if (count) count.textContent = `${rune.guess.length} / ${due.n}`;
  if (right && rune.guess.length < due.n) return;
  rune.busy = true;
  document.querySelector(".runes")?.classList.remove("yours");
  if (!right) {
    chime("fail");
    const box = document.querySelector(".runes");
    box?.classList.add("broken");
    if (motion()) box?.animate([{ translate: "0" }, { translate: "-7px" }, { translate: "6px" }, { translate: "-4px" }, { translate: "0" }], { duration: 320 });
    await pause(520);
  } else await pause(380);
  const guess = rune.guess;
  rune = { guess: "", busy: false, shown: due.n };
  await rpc("runes", { guess });
  // Without an answer the same round is simply sung again.
  if (g.circle?.n === due.n && !g.circle.over) rune.shown = 0;
  sing();
}

// ── Paying ──────────────────────────────────────────────────────
// What an action costs: sparks, treasure and clues. Nothing for everything that is free.
function bill(a, d) {
  const p = g?.p;
  if (a === "bet" && p?.coins && d.runner >= 0) return { title: "Auf " + runners[d.runner] + " setzen", verb: "Wetten", coins: 1, icon: runnerFace(d.runner) };
  if (!p || !roams(g)) return null;
  const name = (i) => g.cards[i]?.name_de || g.cards[i]?.name || "Eine verdeckte Karte";
  if (a === "take") {
    const q = g.quests.find((x) => x.key === d.key);
    return q?.cost ? { title: q.title, verb: "Quest annehmen", ap: q.cost, icon: bust(givers[p.loc] || "hero") } : null;
  }
  if (a === "move" && d.warp) return !g.guided?.includes(d.dest) && { title: named(d.dest) ? "Weltenwandeln nach " + g.places[d.dest] : "Weltenwandeln ins Ungewisse", verb: "Portal öffnen", ap: 1, icon: sprite("gem", tone(d.dest)) };
  if (a === "unlock") {
    const r = g.rumors?.find((x) => x.key === d.key);
    return r && { title: r.title, verb: "Dem Gerücht folgen", hints: r.price_hints, coins: r.price_coins, icon: sprite("clue") };
  }
  if (a === "riddle" && g.master && (p.sphinx?.asked || 0) >= 3) return { title: "Die Meisterfrage der Enigmasphinx", verb: "Frage hören", ap: 1, icon: sprite("clue") };
  if (a === "kin") return { title: `Ruf der Sippe: ${tribes[d.tribe]}`, verb: "Rufen", ap: g.kin?.cost, icon: bust(givers.S || "elf") };
  if (a === "altar") return { title: "Der Altar von Urborg", verb: "Opfern", ap: g.altar?.cost, card: d.cards[0] };
  if (a === "champion") return { title: "Lehrstunde beim Champion", verb: "Tauschen", ap: g.champion?.cost, card: d.card };
  if (a === "cameo") return { title: name(d.card), verb: "Kaufen", coins: 2, card: d.card };
  if (a === "bottle") return { title: "Suleimans Flasche", verb: "Kaufen", coins: 3, card: g.bottle?.[0] };
  if (a === "bazaar") return { title: name(d.card), verb: "Kaufen", coins: g.prices?.[d.card] || 1, card: d.card };
  if (a === "buy") return { title: name(d.card), verb: "Kaufen", coins: g.swap?.price, card: d.card };
  if (a === "market") return { title: `${d.role} in ${colors[d.color]}`, verb: "Handel eingehen", coins: 1, hints: 1, icon: bust("necro") };
  if (a === "guild" && g.guild?.price === "donation") return { title: "Spende an die Abenteurergilde", verb: "Spenden", coins: p.coins, hints: p.hints, icon: sprite("cards") };
  if (a === "accept") {
    const t = g.trades.find((x) => x.id === d.id);
    return t?.price && t.ids.length < 2 ? { title: name(t.ids[0]), verb: "Kaufen", coins: t.price, card: t.ids[0] } : null;
  }
  return null;
}
const purse = { ap: ["Funke", "Funken", () => '<i class="orb big"></i>'], coins: ["Treasure", "Treasure", () => sprite("gold")], hints: ["Hinweis", "Hinweise", () => sprite("clue")] };
function askPrice() {
  const c = bill(asking.a, asking.d);
  if (!c) {
    asking = null;
    return "";
  }
  const due = Object.keys(purse).filter((k) => c[k]);
  const short = due.some((k) => g.p[k] < c[k]);
  return `<div class="curtain payment"><section class="frame" role="dialog" aria-modal="true" aria-label="Bezahlen"><small class="kicker">Bist du sicher?</small><h2>${e(c.title)}</h2>
 <div class="altar">${c.card ? mini(c.card) : `<div class="portrait">${c.icon}</div>`}</div>
 <div class="price">${due.map((k) => `<div>${purse[k][2]()}<b>${c[k]}</b><span>${purse[k][c[k] === 1 ? 0 : 1]}</span></div>`).join("")}</div>
 <p class="afterwards">${short ? "Das reicht leider nicht." : `Danach hast du noch ${due.map((k) => `${g.p[k] - c[k]} ${purse[k][g.p[k] - c[k] === 1 ? 0 : 1]}`).join(" und ")}.`}</p>
 <div class="commands centered">${primary(c.verb, "pay", {}, short)}${btn("Doch nicht", "unpay")}</div></section></div>`;
}
// Sparks, coins and clues leave the counters above and drop into the quest one after the other.
async function spend(c) {
  const goal = document.querySelector(".payment .altar > *");
  if (!c || !goal || !motion()) return;
  document.querySelector(".payment")?.classList.add("paid");
  const to = goal.getBoundingClientRect(),
    x = to.left + to.width / 2,
    y = to.top + to.height / 2;
  const flights = [];
  let n = 0;
  for (const [k, stat] of [["ap", "stat-ap"], ["coins", "stat-coins"], ["hints", "stat-hints"]])
    for (let j = 0; j < Math.min(c[k] || 0, 6); j++) {
      const from = $(stat)?.getBoundingClientRect() || { left: innerWidth / 2, top: 0, width: 0, height: 0 };
      const sx = from.left + from.width / 2,
        sy = from.top + from.height / 2,
        delay = 130 * n++;
      const el = document.createElement("i");
      el.className = "toll " + k;
      el.innerHTML = purse[k][2]();
      el.style.cssText = `left:${sx}px;top:${sy}px`;
      document.body.appendChild(el);
      const bend = (n % 2 ? 1 : -1) * 46;
      const flight = el.animate(
        [
          { translate: "0 0", scale: 0.6, rotate: "0deg", opacity: 0 },
          { translate: `${bend * 0.4}px 26px`, scale: 1.5, rotate: "90deg", opacity: 1, offset: 0.2 },
          { translate: `${(x - sx) * 0.5 + bend}px ${(y - sy) * 0.45}px`, scale: 1.7, rotate: "300deg", opacity: 1, offset: 0.6 },
          { translate: `${x - sx}px ${y - sy}px`, scale: 0.5, rotate: "720deg", opacity: 1 },
        ],
        { duration: 620, delay, easing: "ease-in", fill: "both" },
      );
      flights.push(
        flight.finished.then(() => {
          el.remove();
          chime(k === "coins" ? "coin" : k === "ap" ? "spark" : "page");
          goal.animate([{ scale: 1, filter: "brightness(1)" }, { scale: 1.12, filter: "brightness(2.1)" }, { scale: 1, filter: "brightness(1)" }], { duration: 200 });
          for (let s = 0; s < 6; s++) {
            const bit = document.createElement("i");
            bit.className = "grit";
            bit.style.cssText = `left:${x}px;top:${y}px;background:${{ ap: "#ffb347", coins: "#ffe08a", hints: "#cfe6ff" }[k]}`;
            document.body.appendChild(bit);
            const a = (s / 6) * Math.PI * 2 + n;
            bit.animate([{ translate: "0 0" }, { translate: `${Math.cos(a) * 54}px ${Math.sin(a) * 54}px`, opacity: 0 }], { duration: 380, easing: "ease-out" }).finished.then(() => bit.remove());
          }
        }),
      );
    }
  await Promise.all(flights);
  await new Promise((done) => setTimeout(done, 140));
}
// Tocasia's dig: every tile takes a few blows, the finds are shared by the whole table.
const BLOWS = 6;
const digIcon = { coin: "gold", hint: "clue", card: "cards", diamond: "gem" };
function digPage() {
  const { field, left } = g.dig;
  const line = left
    ? left === 3
      ? "Klopf, bis der Sand nachgibt. Aber vorsichtig! Was tausend Jahre im Sand lag, verträgt keine Eile. Nun ja, ein bisschen Eile."
      : "Schöner Schlag. Such dir das nächste Feld aus."
    : "Genug für heute. Der Sand läuft uns nicht weg.";
  return `<img class="guff" src="/tocasia.webp" width="288" height="192" alt="Tocasia mit Schutzbrille und Spitzhacke vor ihrem Zelt hält einen leuchtenden Kraftstein">
 <h3>Tocasia</h3><small>Ausgrabung</small>
 <p class="flavor">„${line}“</p>
 <div class="gain picks-left" role="img" aria-label="Noch ${left} von 3 Grabungen">${[0, 1, 2].map((n) => `<span class="${n < left ? "" : "spent"}">${sprite("pick")}</span>`).join("")}</div>
 <div class="digsite ${left ? "" : "closed"}">${field
   .map((f, n) => {
     if (f)
       return `<span class="tile open ${f[1]}" style="--tone:${tone(g.players[f[0]]?.home)}" title="${who(f[0])}">${digIcon[f[1]] ? sprite(digIcon[f[1]], "#e8fbff") : ""}</span>`;
     return `<button type="button" class="tile" style="background-position:${(n % 5) * 25}% ${Math.floor(n / 5) * 25}%" data-blows="${blows[n] || 0}" data-action="dig" data-body='{"tile":${n}}' aria-label="Feld ${n + 1} ausgraben" ${left ? "" : "disabled"}></button>`;
   })
   .join("")}</div>`;
}
// One blow with the pickaxe. Returns true while the tile still holds.
function hack(n, el) {
  blows[n] = (blows[n] || 0) + 1;
  el.dataset.blows = blows[n];
  navigator.vibrate?.(blows[n] < BLOWS ? 12 : 40);
  if (motion()) {
    const r = el.getBoundingClientRect(),
      x = r.left + r.width / 2,
      y = r.top + r.height / 2;
    el.animate([{ translate: "0 0" }, { translate: "-2px 2px" }, { translate: "2px 0" }, { translate: "0 0" }], { duration: 140 });
    const tool = document.createElement("i");
    tool.className = "hackpick";
    tool.innerHTML = sprite("pick");
    tool.style.cssText = `left:${x}px;top:${y}px`;
    document.body.appendChild(tool);
    tool.animate([{ rotate: "50deg" }, { rotate: "-12deg", offset: 0.4 }, { rotate: "10deg" }], { duration: 190 }).finished.then(() => tool.remove());
    for (let j = 0; j < 7; j++) {
      const s = document.createElement("i");
      s.className = "grit";
      s.style.cssText = `left:${x}px;top:${y}px;background:${["#e8c884", "#a97a48", "#f8e4b0"][j % 3]}`;
      document.body.appendChild(s);
      const dx = (Math.random() - 0.5) * 70,
        dy = -20 - Math.random() * 34;
      s.animate([{ translate: "0 0" }, { translate: `${dx * 0.7}px ${dy}px`, offset: 0.4 }, { translate: `${dx}px 26px`, opacity: 0 }], { duration: 420, easing: "ease-out" }).finished.then(() => s.remove());
    }
  }
  if (blows[n] < BLOWS) return true;
  delete blows[n];
  return false;
}
// ── Teferi's whirl of time ──────────────────────────────────────
const whirlText = {
  mixed: ["Teferi wirkt einen Zeitstrudel", "Erinnerungen an vergangene Reisen tauchen auf. Eine davon gehört dir."],
  lands: ["Ein zweiter Strudel", "Du hast wenig Land gesehen. Teferi zeigt dir noch einen fast vergessenen Ort."],
  cards: ["Während andere weiterträumen", "Du kennst schon viele Länder. Dir zeigt der Strudel, wem du dort begegnet bist."],
};
const serverNow = () => (Date.now() + clockDiff) / 1000;
function turnOf(x, id) {
  const wave = x.waves.findIndex((w) => w.includes(id)),
    picked = x.items.find((i) => i.by === id),
    wait = wave < 0 ? 0 : x.at[wave] - serverNow();
  return { wave, picked, wait, left: wait + g.carousel.time };
}
function whirl() {
  return `<main class="whirls ${g.carousel.groups.length > 1 ? "twin" : ""}">${g.carousel.groups
    .map((x) => {
      const [title, own] = whirlText[x.kind],
        mine = turnOf(x, g.me),
        playing = mine.wave >= 0,
        myTurn = playing && !mine.picked && mine.wait <= 0;
      const line = playing ? own : { mixed: "Jeder Planeswalker erinnert sich an einen Ort. Wer wenig Länder hat, wählt zuerst.", lands: "Wer am wenigsten Länder hat, erinnert sich an einen fast vergessenen Ort.", cards: "Wer schon viele Länder kennt, erinnert sich an Weggefährten." }[x.kind];
      if (playing && !x.items.some((i) => i.id === memory && !i.by)) memory = "";
      const order = x.waves
        .map(
          (w) =>
            `<span class="wave">${w
              .map((id) => {
                const t = turnOf(x, id);
                return `<span class="${t.picked ? "done" : t.wait <= 0 ? "now" : ""} ${id === g.me ? "me" : ""}">${figure(id, true)}<small>${who(id)}</small></span>`;
              })
              .join("")}</span>`,
        )
        .join('<i aria-hidden="true">›</i>');
      const n = x.items.length;
      const spin = 80;
      const cards = x.items
        .map(({ id, by }, j) => {
          const label = g.cards[id]?.name_de || g.cards[id]?.name || landName(id);
          return `<div class="orbit" style="--a:${(j / n) * 360}deg"><div class="upright">${
            by
              ? `<div class="gone" style="--tone:${tone(g.players[by].home)}">${mini(id, "", true)}<span>${figure(by, true)}</span></div>`
              : `<button type="button" class="recall ${memory === id ? "on" : ""}" data-action="memory" data-body="${e(JSON.stringify({ card: id }))}" aria-label="${e(label)}" aria-pressed="${memory === id}">${mini(id, "", true)}</button>`
          }</div></div>`;
        })
        .join("");
      const chosenCard = memory && x.items.some((i) => i.id === memory) ? memory : "";
      const label = (id) => e(g.cards[id]?.name_de || g.cards[id]?.name || landName(id));
      const state = !playing
        ? ""
        : mine.picked
          ? `<p class="call">Deine Erinnerung: <b>${label(mine.picked.id)}</b></p>`
          : myTurn
            ? `<p class="call now">Du bist dran! <b data-count></b></p><div class="sand"><i></i></div>`
            : `<p class="call">${mine.wave ? "Wer weniger Länder hat, wählt zuerst." : "Schau dich um."} Du bist dran in <b data-count></b></p>`;
      return `<section class="frame whirl kind-${x.kind}"><small class="kicker">${g.carousel.step === 1 ? "Der Zeitstrudel" : "Der zweite Strudel"}</small><h2>${title}</h2><p class="flavor">${line}</p>
 <div class="order">${order}</div>
 ${state}
 <div class="vortex" style="--spin:${spin}s;--from:-${((performance.now() / 1000) % spin).toFixed(2)}s"><i class="swirl"></i><i class="swirl two"></i><div class="teferi"><img src="/teferi.webp" alt="Teferi webt mit beiden Händen einen Strudel aus Licht"></div>${cards}</div>
 ${playing && !mine.picked ? `<div class="commands">${primary(chosenCard ? `${label(chosenCard)} wählen` : "Tippe eine Erinnerung an", "recall", {}, !myTurn || !chosenCard)}${chosenCard ? btn("Ansehen", "zoom", { card: chosenCard }) : ""}</div>` : ""}</section>`;
    })
    .join("")}${g.admin ? `<div class="commands centered skipwhirl">${phaseButton()}</div>` : ""}</main>`;
}
// Count down between two answers of the server and redraw when somebody's turn begins.
setInterval(() => {
  if (g?.stage !== "Karussell" || !g.carousel) return;
  const state = g.carousel.groups.map((x) => x.at.map((t) => t <= serverNow())).join();
  if (state !== whirlState) {
    whirlState = state;
    render();
  }
  document.querySelectorAll(".whirl").forEach((el, n) => {
    const t = turnOf(g.carousel.groups[n], g.me),
      count = el.querySelector("[data-count]"),
      sand = el.querySelector(".sand i");
    if (count) count.textContent = Math.max(0, Math.ceil(t.wait > 0 ? t.wait : t.left)) + " s";
    if (sand) sand.style.width = Math.max(0, Math.min(100, (t.left / g.carousel.time) * 100)) + "%";
  });
}, 250);
// Keep the controls in reach while a question or a shop is open.
function encounterArt(key, alt, compact = false) {
  return `<img class="guff${compact ? " compact" : ""}" src="/${key}.webp" width="288" height="192" alt="${e(alt)}">`;
}
// The travelling merchant: one swap per journey, good ware only, or cash.
function cartPage() {
  const { used, cards, price } = g.swap;
  if (!g.shop.includes(cart.want)) cart.want = "";
  if (used || !cards.includes(cart.give)) cart.give = "";
  const line = !g.shop.length
    ? "Der Karren ist leer. Das Pferd ist erleichtert."
    : used
      ? "Ein Tausch pro Etappe, sonst weiß ich nicht mehr, was mir gehört. Für Treasure mache ich gern eine Ausnahme."
      : !cards.length
        ? "Tauschen? Mit dem da? Ich führe gute Ware, keinen Trödel. Aber Treasure ist nie Trödel."
        : "Tausch mir etwas Gutes oder zahl etwas Glänzendes. Gewöhnliches habe ich selbst zu Hause.";
  const tile = (part, i) => `<button class="choose ingredient ${cart[part] === i ? "on" : ""}" data-action="cart" data-body="${e(JSON.stringify({ part, card: i }))}" aria-pressed="${cart[part] === i}">${mini(i)}</button>`;
  if (!g.shop.length) return `<p class="flavor">„${line}“</p>`;
  return `<p class="flavor">„${line}“</p><div class="hand small packs">${g.shop.map((i) => tile("want", i)).join("")}</div>
 ${used || !cards.length ? "" : `${flow(back(cart.give ? "on" : ""), back(cart.want ? "on fine" : ""))}<div class="hand small sacrifices">${cards.map((i) => tile("give", i)).join("")}</div>`}
 <div class="commands">${used || !cards.length ? "" : primary("Tauschen", "swap", { card: cart.want, give: cart.give }, !cart.want || !cart.give)}${rich(`Kaufen ${sprite("gold").repeat(price)}`, "buy", { card: cart.want }, used || !cards.length ? "primary" : "", !cart.want || g.p.coins < price)}</div>`;
}
const unknown = () => entries(g.places).map(([k]) => k).filter((k) => !named(k));
function npcPage(key) {
  const info = npcInfo[key],
    p = g.p;
  let body = "";
  if (key === "haendler") body = cartPage();
  if (key === "wetterlicht")
    body = g.aboard
      ? `<div class="row dests">${entries(
          g.places,
        )
          .filter(([k]) => k !== p.loc && named(k))
          .map(([k, t]) => btn(t, "board", { dest: k }))
          .join("")}${unknown().length ? btn("Ins Ungewisse", "board", { dest: unknown()[g.rev % unknown().length] }) : ""}</div>`
      : "<p>Du bist auf dieser Etappe schon mitgeflogen.</p>";
  return `${encounterArt(key, info.name, key === "haendler")}<h3>${info.name}</h3><small>${info.line}</small>${body}${advice(key, key === "haendler" ? "Kein Geschäft heute? Dann nimm wenigstens ein Gerücht mit." : "Von hier oben sieht man so einiges.")}`;
}
// ── Met on the way: a walk sometimes brings a Treasure ──────────
const encounters = [
  ["Ein Händler mit zu vielen Koffern", "Du trägst drei davon über den Pass. Er zahlt mit einer Münze und zwölf Ratschlägen. Die Münze behältst du."],
  ["Wegelagerer", "Sie wollten deine Börse. Jetzt hast du ihre."],
  ["Ein verlassener Karren", "Der Besitzer ist gerannt, die Truhe nicht."],
  ["Adel in Eile", "Du hältst die Kutsche hoch, bis das Rad sitzt, und schweigst über die Perücke. Beides wird vergütet."],
  ["Eine Trollbrücke", "Der Troll stellt dir ein Rätsel, vergisst selbst die Antwort und zahlt vor lauter Scham."],
  ["Kartenspieler am Feuer", "Eine Runde, ein Bluff, ein sehr schneller Abschied."],
  ["Ein alter Stiefel", "Du schüttelst ihn aus. Kein Stein, eine Münze. Den Stiefel lässt du trotzdem stehen."],
  ["Ein Goblin mit Landkarte", "Er hat sich verlaufen. Du drehst die Karte richtig herum. Er hält dich für ein Genie und bezahlt dich auch so."],
];
const unseen = (key, id) => id && localStorage.getItem(key + room) !== id;
// Small scenes in a window of their own: a picture, what it brings and a few words.
const tableau = (key, id, picture, kicker, gain, title, text, verb = "Weiter") =>
  `<div class="curtain wayside"><section class="frame" role="dialog" aria-modal="true" aria-labelledby="road-title">
 ${picture}
 <div class="road-reward"><small class="kicker">${kicker}</small>${gain ? `<div class="gain found">${gain}</div>` : ""}</div>
 <h2 id="road-title">${title}</h2><p class="flavor">${text}</p>
 <div class="commands centered">${primary(verb, "onward", { key, id })}</div></section></div>`;
// Discoveries wait in a row: one window after the other, each lifts its own patch of fog.
const spotted = () => {
  const all = g.p?.spots || [];
  return all.slice(all.findIndex((s) => !unseen("spots", s.id)) + 1);
};
// A look at the place, cut out of the map.
const outlook = (k) => {
  const at = (n) => clamp(((n / 100) * 380 - 50) / 280) * 100,
    [x, y] = coords()[k] || [50, 50];
  return `<div class="outlook" role="img" aria-label="${e(g.places[k])}" style="background-position:${at(x)}% ${at(y - 4)}%"></div>`;
};
function roadside(p) {
  const { met, spook } = p;
  if (g.ring === g.me && unseen("ring", "given"))
    return tableau("ring", "given", `<div class="gift" role="img" aria-label="Kapitänin Sisay hält dir einen goldenen Ring hin"></div>`, "Die Wetterlicht", "<b>Sisays Ring</b>", "Ein Geschenk von Sisay", "„Für unsere gemeinsame Reise. Du hast kein einziges Mal gefragt, wann wir da sind.“", "Annehmen");
  if (!roams(g) || p.offer) return "";
  if (unseen("spook", spook?.id) && !road(g.me))
    return tableau("spook", spook.id, `<img class="wide" src="/norin.webp" width="288" height="192" alt="Norin der Vorsichtige flieht und blickt erschrocken zurück">`, loc(p.loc), spook.hint ? `${sprite("clue")}<b>+ 1 Hinweis</b>` : "", "Norin der Vorsichtige", spook.hint ? "Er hat dich gesehen. Du siehst nur noch seine Fersen und einen Zettel, den er verloren hat." : "Er hat dich gesehen. Verloren hat er diesmal nichts, er lernt dazu.");
  const [spot, more] = road(g.me) ? [] : spotted();
  if (spot) return tableau("spots", spot.id, outlook(spot.loc), spot.known ? "Du findest den Weg" : "Neuer Ort entdeckt", "", e(g.places[spot.loc]), e(lore[spot.loc]?.[0] || ""), more ? "Weiter" : "Auf der Karte zeigen");
  if (!unseen("met", met?.id)) return "";
  const tale = met.tale % encounters.length;
  const [title, text] = encounters[tale];
  return tableau("met", met.id, `<img src="/road-${tale}.webp" width="288" height="192" alt="">`, "Unterwegs", `${sprite("gold")}<b>+ ${met.gold || 1} Treasure</b>`, title, text);
}
function company(k) {
  const ids = entries(g.players)
    .filter(([id, t]) => id !== g.me && t.loc === k && !t.out)
    .map(([id]) => id);
  if (!ids.length) return "";
  const names = ids.map(who);
  if (k !== g.p.loc)
    return `<div class="company">${ids.map((i) => figure(i, true)).join("")}<span class="fill">${names.join(", ")} ${ids.length === 1 ? "ist" : "sind"} dort.</span></div>`;
  return ids
    .map(
      (i) =>
        `<button class="company" data-action="deal" data-body="${e(JSON.stringify({ id: i }))}">${figure(i, true)}<span class="fill">${who(i)} ist auch hier.</span><span class="go">Tauschen ›</span></button>`,
    )
    .join("");
}
// Sparks that are left over: up to two of them glow on until the next journey.
const SAVE = 2;
const savings = (n) => (n && g.round < g.total ? ` ${Math.min(SAVE, n) === 1 ? "<b>1 Funke</b> glüht" : `<b>${Math.min(SAVE, n)} Funken</b> glühen`} bis zur nächsten Etappe weiter.` : "");
let deckAt = { round: 0, loc: "" };
function decksPage(p) {
  const out = p.cards.filter((i) => !p.sent.includes(i)).length + Object.values(g.returns || {}).filter((x) => x.player === g.me).length;
  const done = Object.values(g.players).filter((t) => t.ready && !t.out).length,
    all = Object.values(g.players).filter((t) => !t.out).length;
  return `<h3>${p.ready ? "Dein Deck ist fertig." : `Zeit für dein Deck · ${size()} Karten`}</h3>
 <p>${p.ready ? "Bis alle so weit sind, steht dir die Welt offen." : "Hol deine Karten bei der Spielleitung ab und bau dein Deck."} Alles, was keine Funken kostet, geht weiter: tauschen, die Sphinx besuchen, Artefakte verkaufen oder ein Duell in der Arena.</p>
 ${p.saved ? `<p class="restnote"><i class="orb big"></i><span>${savings(p.saved)}</span></p>` : ""}
 <div class="commands">${btn(out ? `Karten abholen (${out})` : "Inventar", "tab", { tab: "Inventar" }, out && !p.ready ? "primary" : "")}${btn(p.ready ? "Doch noch bauen" : "Mein Deck ist fertig", "ready", {}, !out && !p.ready ? "primary" : "")}</div>
 ${g.admin ? `<div class="commands">${btn("Karten ausgeben", "tab", { tab: "Leitung" })}${btn("Turnier auslosen", "next", { stage: g.stage })}</div>` : ""}
 <small>${done} von ${all} Decks sind fertig</small>`;
}
function travel() {
  const p = g.p,
    c = p.loc,
    k = dest || c;
  const rest = road(g.me),
    inside = tall && c === k && !rest;
  const frame = (body, cls = "") =>
    `<article class="frame dialog ${cls} ${inside ? "tall" : ""} ${rest || c !== k ? "fixed" : ""}" id="location" style="--tone:${tone(k)}">${grip}${body}</article>`;
  if (rest) {
    const from = g.players[g.me].src,
      ms = trip(g.me),
      warp = g.players[g.me].warp;
    clearTimeout(arrival);
    arrival = setTimeout(render, rest + 60);
    return frame(`<div class="dialogtop"><div class="place"><span>${warp ? "Du wandelst zwischen den Welten" : "Unterwegs"}</span></div></div>
 <p class="flavor">${loc(from)} → <b style="color:${hue[c] || "var(--gold)"}">${loc(c)}</b></p>
 <div class="trek ${warp ? "warp" : ""}" style="--t:${ms}ms;--d:-${ms - rest}ms"><span class="mark from">${sprite("gem", hue[from] || "#b88742")}</span><span class="path"></span><span class="hiker">${walker(g.me)}</span><span class="mark to">${sprite("gem", hue[c] || "#b88742")}</span></div>`);
  }
  const fading = named(k) && g.ley[k] < 3 ? `<small>${g.ley[k] === 1 ? "Das Mana ist fast erschöpft" : "Das Mana schwindet"}</small>` : "";
  const label = `<div class="place"><span style="color:${hue[k] || "var(--gold)"}">${loc(k)}</span>${fading}</div>`;
  const [flavor, purpose] = lore[k] || ["Ein unbekannter Ort.", ""];
  if (!named(k)) {
    const free = g.guided?.includes(k),
      shut = g.stage === "Deckbau";
    return frame(`<div class="dialogtop"><div class="place"><span>Unbekannter Ort</span></div></div>
 <p class="flavor">${shut ? "Der Nebel ist dicht. Solange ihr Decks baut, führt niemand dich hindurch." : "Kein Weg führt dorthin, jedenfalls keiner, den du kennst. Wer zwischen den Welten wandelt, braucht keinen."}</p>
 <div class="commands">${shut ? "" : rich("Ins Ungewisse wandeln " + (free ? sprite("compass") : orbs(1)), "move", { dest: k, warp: true }, "primary", !p.ap && !free)}${btn("Zurück", "dest", { k: c, map: true })}</div>`);
  }
  if (c !== k) {
    const ok = g.routes.includes(k);
    const npcs = entries(g.npcs || {})
      .filter(([, at]) => at === k)
      .map(([n]) => npcInfo[n].name);
    const guided = g.guided?.includes(k);
    const toll = g.stage === "Deckbau"
      ? `<div class="tollbar"><span>Solange ihr Decks baut, kostet <b>Weltenwandeln</b> nichts.</span></div>`
      : guided
      ? `<div class="tollbar">${sprite("compass")}<span>${g.guided.length > 1 ? "Vier Kompasse, vier Himmelsrichtungen: <b>Weltenwandeln</b> kostet dich nichts mehr." : "Dein Kompass zeigt nach Hause. <b>Weltenwandeln</b> hierher kostet dich nichts."}</span></div>`
      : ok
      ? `<div class="tollbar"><span><b>Zu Fuß</b> zum Nachbarort ist kostenlos und dauert 10 Sekunden. <b>Weltenwandeln</b> bringt dich sofort hin, kostet aber einen Funken.</span></div>`
      : `<div class="tollbar ${p.ap ? "" : "broke"}"><span>${p.ap ? `Kein direkter Weg von ${loc(c)}. Möchtest du weltenwandeln?` : `Kein direkter Weg und kein Funke mehr. Geh über einen Nachbarort.`}</span><span class="fill"></span>${orbs(1)}</div>`;
    return frame(`<div class="dialogtop">${label}</div>${vista(k)}<p class="flavor">${e(flavor)}</p>
 ${purpose ? `<small class="purpose">${e(purpose)}</small>` : ""}${company(k)}
 ${npcs.length ? `<small class="purpose">Dort: ${npcs.join(", ")}</small>` : ""}
 ${k === "P" && g.calls?.length ? `<small class="purpose">Der Pool ruft nach ${g.calls.map((x) => called4[x]).join(" und ")}.</small>` : ""}
 ${toll}
 <div class="commands">${ok ? btn("Zu Fuß · 10 s", "move", { dest: k }, g.stage === "Deckbau" ? "" : "primary") : ""}${rich("Weltenwandeln " + (g.stage === "Deckbau" ? "" : guided ? sprite("compass") : orbs(1)), "move", { dest: k, warp: true }, ok && g.stage !== "Deckbau" ? "" : "primary", !p.ap && !guided)}${btn("Zurück", "dest", { k: c, map: true })}</div>`);
  }
  const events = g.quests.filter((q) => !(g.grenzo && q.key === "grenzo") && !(g.keepers && q.key === "kookus") && !(g.polish && q.key === "lampe")).map((q) => ({ key: "quest", q }));
  if (g.dig) events.push({ key: "dig" });
  if (g.cauldron) events.push({ key: "cauldron" });
  if (g.altar) events.push({ key: "altar" });
  if (g.cliffs && !g.quests.some((q) => q.key === "jagd")) events.push({ key: "cliffs" });
  if (g.circle) events.push({ key: "runes" });
  if (g.range) events.push({ key: "range" });
  if (g.mangara) events.unshift({ key: "mangara" });
  if (g.keepers) events.unshift({ key: "keepers" });
  if (g.polish) events.unshift({ key: "polish" });
  if (g.grenzo) events.unshift({ key: "grenzo" });
  if (g.kin) events.unshift({ key: "kin" });
  if (g.champion) events.unshift({ key: "champion" });
  if (g.herald) events.unshift({ key: "herald" });
  if (g.thief) events.unshift({ key: "thief" });
  if (c === "H") events.push({ key: "stall" });
  for (const r of g.rumors || []) events.push({ key: "rumor", r });
  for (const [n, at] of entries(g.npcs || {}))
    if (at === c && n !== "norin") events.push({ key: "npc", n });
  if (lore[c] && specials(c, p)) events[c === "A" && duelCalls(g) ? "unshift" : "push"]({ key: "local" });
  if (c === "H" && g.market) events.push({ key: "market" });
  if (c === "H") events.push({ key: "exchange" });
  if (c === "H" && g.guild) events[g.guild.state === "help" ? "unshift" : "push"]({ key: "guff" });
  if (g.stage === "Deckbau") {
    events[deckAt.loc === c ? "unshift" : "push"]({ key: "decks" });     // first where you stand, later only at the end
    if (deckAt.loc !== c) deckAt.loc = "";
  } else if (p.ready) events.unshift({ key: "finish" });
  else if (!p.ap) events.push({ key: "finish" });
  if (!events.length) events.push({ key: "empty" });
  // Out on the map the sheet only says where you are; everything else waits inside.
  if (sheeted.matches && !inside) {
    const n = events.filter((x) => !["empty", "finish", "decks"].includes(x.key)).length;
    return frame(`<div class="dialogtop">${label}<small class="waiting">${n ? `${n} ${n === 1 ? "Begegnung" : "Begegnungen"}` : "Nichts mehr zu tun"}</small></div>${vista(c)}${company(c)}
 <small class="purpose roam">Tippe auf der Karte einen Ort an, um weiterzuziehen.</small><div class="commands">${primary("Ort betreten", "sheet")}</div>`);
  }
  encounter = (encounter + events.length) % events.length;
  const q = events[encounter];
  const page =
    events.length > 1
      ? `<div class="paging">${btn("‹", "cycle", { step: -1 }, "arrow")}<span>${encounter + 1} / ${events.length}</span>${btn("›", "cycle", { step: 1 }, "arrow")}</div>`
      : "";
  let story = "";
  if (q.key === "decks") story = decksPage(p);
  else if (q.key === "finish")
    story = p.ready
      ? `<h3>Dein Lager steht.</h3><p>Du wartest am Feuer, bis alle Planeswalker zurück sind.</p>${g.players[g.me]?.rested ? `<p class="restnote">${sprite("ap")}<span>Früh gerastet: In deinem ersten Turnierspiel startest du mit <b>einer Karte mehr</b>.${savings(p.ap)}</span></p>` : ""}<div class="commands">${primary("Weiterziehen", "ready")}${g.admin ? phaseButton() : ""}</div>`
      : `<h3>Deine Funken sind verglüht.</h3><p>Zu Fuß gehen, Handeln und der Schrein am Reflecting Pool kosten nichts. Wenn du fertig bist, schlag dein Lager auf.</p>${g.guild?.state === "help" ? `<p class="deal">Deine Bibliothek ist noch zu klein. Commodore Guff von der Abenteurergilde hilft dir im ${e(g.places.H)}.</p>` : ""}<div class="commands">${primary("Lager aufschlagen", "ready")}${g.admin ? phaseButton() : ""}</div>`;
  else if (q.key === "rumor") {
    const r = q.r;
    const price = [
      r.price_hints ? `${r.price_hints} ${sprite("clue")}` : "",
      r.price_coins ? `${r.price_coins} ${sprite("gold")}` : "",
    ]
      .filter(Boolean)
      .join(" ");
    story = `<div class="talk rumor"><div class="portrait">${sprite(r.key.startsWith("kompass") ? "compass" : "clue")}<i class="mist"></i></div><div><h3>${e(r.title)}</h3></div></div>
 ${tales[r.key]?.[0] ? `<p class="flavor">„${tales[r.key][0]}“</p>` : ""}
 <div class="commands">${rich("Dem Gerücht folgen · " + price, "unlock", { key: r.key }, "primary", !r.ready)}</div>`;
  } else if (q.key === "guff") story = guffPage();
  else if (q.key === "stall") story = stall();
  else if (q.key === "mangara") story = mangaraPage();
  else if (q.key === "dig") story = digPage();
  else if (q.key === "cauldron") story = cauldronPage();
  else if (q.key === "runes") story = runePage();
  else if (q.key === "range") story = rangePage();
  else if (q.key === "grenzo") story = grenzoPage();
  else if (q.key === "champion") story = championPage();
  else if (q.key === "keepers") story = keepersPage();
  else if (q.key === "polish") story = polishPage();
  else if (q.key === "thief") story = thiefPage();
  else if (q.key === "cliffs") story = cliffsPage();
  else if (q.key === "kin") story = kinPage();
  else if (q.key === "altar") story = altarPage();
  else if (q.key === "herald") story = heraldPage();
  else if (q.key === "market") story = blackMarket();
  else if (q.key === "local") story = `<div class="special">${specials(c, p)}</div>`;
  else if (q.key === "exchange") story = exchange();
  else if (q.key === "npc") story = npcPage(q.n);
  else if (q.key === "empty")
    story = `<p class="flavor">${e(flavor)}</p><p>Hier ist nichts mehr zu tun.</p>`;
  else {
    const t = q.q;
    const tier = t.limit === "global" ? "q-legend" : t.limit === "player" ? "q-once" : "";
    const plain = plainQuests.includes(t.kind);
    story = `<div class="talk ${tier} ${p.ap < t.cost ? "cold" : ""}"><div class="portrait">${t.kind === "sign" ? sprite("seal") : ["fixed", "bundle", "choice"].includes(t.kind) ? sprite("gem", "#ffd36b") : bust(givers[c] || "hero")}${tier === "q-legend" ? '<i class="glint"></i><i class="glint"></i><i class="glint"></i>' : ""}</div><div><h3>${e(t.title)}</h3>${plain ? gainRow(t) : ""}</div></div>${!plain && tales[t.key]?.[0] ? `<p class="flavor">„${tales[t.key][0]}“</p>` : ""}
 <div class="commands">${rich("Annehmen " + orbs(t.cost), "take", { key: t.key }, "primary", p.ap < t.cost)}${p.ap < t.cost ? `<small class="lacking">${p.ap ? "Dafür reichen deine Funken nicht." : "Du hast keine Funken mehr."}</small>` : ""}</div>`;
  }
  const line = typeline(q, c);
  if (line) story = story.includes("</h3>") ? story.replace("</h3>", "</h3>" + line) : line + story;
  const alone = q.key === "exchange" && !story.replace(line, "").includes("<button") && !story.includes("<input");
  const solo = alone || ["quest", "rumor", "finish", "empty"].includes(q.key) ? " solo" : "";
  const top = sheeted.matches
    ? `${vista(c, "mast")}<div class="dialogtop">${btn("‹ Karte", "sheet", {}, "tomap")}${page}</div>${label}`
    : `<div class="dialogtop">${label}${page}</div>`;
  return frame(
    `${top}${sheeted.matches || (q.key === "local" && ["V", "X", "A", "P"].includes(c)) || ["npc", "guff", "stall", "mangara", "dig", "cauldron", "runes", "range", "herald", "grenzo", "champion", "keepers", "polish", "thief", "kin", "altar"].includes(q.key) ? "" : vista(c)}${company(c)}${story}`,
    (q.key === "npc"
      ? "npc-" + q.n
      : q.key === "rumor"
        ? "q-rumor"
        : q.key === "quest"
        ? q.q.limit === "global"
          ? "q-legend"
          : q.q.limit === "player"
            ? "q-once"
            : ""
        : "") + solo,
  );
}
function render() {
  const p = g.p,
    stage = g.stage,
    traveling = roams(g),
    lobbying = stage === "Lobby";
  const opened = [...document.querySelectorAll("details[open]")].map(
    (x) => x.querySelector("summary").textContent,
  );
  const tabs = lobbying
    ? ["Lager", ...(g.admin ? ["Regeln", "Quests", "Kartenpool"] : [])]
    : [
        traveling ? "Welt" : "Turnier",
        ...(p ? ["Inventar", ...(traveling ? ["Handel"] : [])] : []),
        ...(g.admin ? ["Leitung"] : []),
      ];
  if (!tabs.includes(tab)) tab = tabs[0];
  const home = tabs[0] === tab;
  // Whoever reaches a place sees it once in full, then the large sheet opens.
  const landed = home && traveling && p && !p.out && !menuOpen && !road(g.me) && greeted() !== `${g.round}:${p.loc}` && !(stage === "Deckbau" && !greeted().startsWith(g.round + ":"));
  if (landed) tall = true;
  // The first look at a new building phase is what to do now.
  if (stage === "Deckbau" && traveling && p && deckAt.round !== g.round) {
    deckAt = { round: g.round, loc: p.loc };
    encounter = 0;
    dest = "";
    tall = true;
  }
  let page;
  const back = btn("‹ Zurück", "tab", { tab: tabs[0] }, "back");
  if (!home) {
    const actions =
      tab === "Leitung"
        ? `<div class="row">${stage === "Reise" ? btn(g.paused ? "Fortsetzen" : "Pause", "pause") + (g.deadline ? btn("+5 min", "extend") : btn("Endspurt · " + g.minutes + " min", "omen", { minutes: g.minutes })) : ""}${phaseButton()}</div>`
        : "";
    const content = {
      Leitung: host,
      Inventar: pool,
      Quests: editor,
      Kartenpool: cardpool,
      Regeln: settings,
      Handel: trade,
    }[tab]();
    page = `<main class="book"><div class="row between">${back}${actions}</div>${content}</main>`;
  } else if (lobbying) page = `<main class="center">${lobby()}</main>`;
  else if (stage === "Rennen" && g.race) page = racePage();
  else if (stage === "Karussell" && g.carousel) page = whirl();
  else if (!traveling)
    page = `<main class="book">${round()}${g.admin && !g.winner ? phaseButton() : ""}</main>`;
  else if (p && !p.out)
    page = `<main class="journey">${map(p.loc)}${travel()}</main>`;
  else if (tv) page = board();
  else
    page = `<main class="journey spectator">${map("")}<div class="frame"><small class="kicker">${e(g.title)}</small><h2>${g.stage === "Reise" ? "" : "Deckbau · "}Runde ${g.round}</h2>${g.admin && g.stage === "Deckbau" ? btn("Karten ausgeben", "tab", { tab: "Leitung" }) : ""}${entries(
      g.players,
    )
      .map(
        ([id, t]) =>
          `<div class="item row between">${figure(id, true)}<span class="fill">${who(id)}${t.ready ? (g.stage === "Reise" ? " · rastet" : " · Deck fertig") : ""}</span><b>${loc(t.loc)}</b></div>`,
      )
      .join("")}${g.admin ? phaseButton() : ""}</div></main>`;
  const place = p && traveling && home ? p.loc : "";
  document.body.dataset.place = place;
  document.body.style.setProperty("--mood", tone(place));
  const sheet = $("location"),
    scrolled = sheet?.scrollTop || 0;
  document.body.className =
    "game" +
    (tv ? " tv" : "") +
    (offline ? " offline" : "") +
    (traveling && home ? " playing" : "") +
    (lobbying && home ? " camping" : "");
  const glory = p?.offer && traveling ? reward(p.offer) : "";
  const dealing = p && dealWith && g.players[dealWith] ? deal(dealWith) : sealsOpen && p ? seals() : "";
  const big = zoomed && picture(zoomed)
    ? `<div class="curtain zoomview" data-action="zoom" data-body='{"card":""}'><div class="tilt ${foil(g.cards[zoomed])}"><img src="${e(picture(zoomed))}" draggable="false" alt="${e(g.cards[zoomed]?.name || landName(zoomed))}"><i class="glare"></i></div><small>${e(g.cards[zoomed]?.type || "Standardland")} · Tippen zum Schließen</small></div>`
    : "";
  $("app").innerHTML =
    `${lobbying ? "" : hud()}${page}${glory}${dealing}${asking && p ? askPrice() : p ? roadside(p) : ""}${big}${menuOpen && !tv ? gameMenu() : ""}${g.paused && !menuOpen ? `<div class="curtain"><div class="frame"><h2>Die Zeit ruht</h2>${g.admin ? primary("Fortsetzen", "pause") : ""}</div></div>` : ""}`;
  for (const el of document.querySelectorAll("details"))
    if (opened.includes(el.querySelector("summary").textContent))
      el.open = true;
  // The same page keeps its scroll position, a new one starts at the top.
  const view = [place, dest, encounter, tall, p?.offer?.id, scrapFor, marketRole].join();
  if ($("location") && view === sheetView) $("location").scrollTop = scrolled;
  sheetView = view;
  balance();
  sing();
  enliven();
  openVista();
  daylight();
  lightFire();
  animateMap();
  climb();
  film();
  if (g.winner && home) party();
  timer();
  more();
  if (landed) landfall(p.loc);
}
// A small arrow bottom right whenever there is more to see further down.
function scroller() {
  const open = [...document.querySelectorAll(".curtain")].pop();
  const box = open || $("location");
  return box && box.scrollHeight > box.clientHeight + 4 ? box : null;
}
function more() {
  let hint = $("more");
  if (!hint) {
    hint = document.createElement("button");
    hint.id = "more";
    hint.setAttribute("aria-label", "Weiter unten geht es weiter");
    hint.innerHTML = "<span>▾</span>";
    hint.addEventListener("click", () => {
      const box = scroller();
      const step = (box ? box.clientHeight : innerHeight) * 0.7;
      (box || window).scrollBy({ top: step, behavior: "smooth" });
    });
    document.body.appendChild(hint);
    addEventListener("scroll", more, true);
    addEventListener("resize", more);
  }
  const box = scroller();
  const left = box
    ? box.scrollHeight - box.scrollTop - box.clientHeight
    : document.documentElement.scrollHeight - scrollY - innerHeight;
  hint.classList.toggle("shown", left > 60);
}
// Figures that changed place walk there instead of jumping.
function animateMap() {
  const xy = coords();
  const walk = (el, from, to, ms, rest = ms, linear = rest !== ms || ms === TRAVEL) => {
    if (!motion() || !xy[from] || !xy[to] || from === to) return;
    const dx = xy[from][0] - xy[to][0],
      dy = xy[from][1] - xy[to][1];
    const move = el.animate(
      [
        { translate: `${dx}cqw ${dy}cqw` },
        { translate: "0 0" },
      ],
      { duration: ms, easing: linear ? "linear" : "ease-in-out" },
    );
    move.currentTime = ms - rest;
  };
  // Planeswalkers on the road keep walking across re-renders.
  for (const el of document.querySelectorAll(".folk")) {
    const key = el.dataset.key,
      at = el.dataset.loc,
      id = key.startsWith("p") ? key.slice(1) : "";
    const rest = id ? road(id) : 0;
    if (rest) walk(el, g.players[id].src, at, trip(id), rest, true);
    else if (seen[key] && seen[key] !== at)
      walk(el, seen[key], at, el.classList.contains("wetterlicht") ? 2600 : 1600);
    seen[key] = at;
  }
  const walker = document.querySelector(".walker"),
    ground = document.querySelector(".lookout > .atlas");
  const rest = g.me ? road(g.me) : 0;
  if (walker && rest) walk(walker, g.players[g.me].src, g.p.loc, trip(g.me), rest, true);
  if (ground && rest && motion()) {
    const [a, b] = [g.players[g.me].src, g.p.loc].map((k) => ({ translate: lean(k).map((n) => n + "%").join(" ") }));
    ground.animate([a, b], { duration: trip(g.me), easing: "ease-in-out" }).currentTime = trip(g.me) - rest;
  }
  beforeMove = null;
}
// Copies of cards travel from where they are shown to the inventory.
function fly(sources, opts = {}) {
  const bag = $("bag");
  if (!bag || !motion() || !sources.length) {
    bump();
    return;
  }
  const to = bag.getBoundingClientRect();
  sources.forEach(({ rect, html }, j) => {
    const ghost = document.createElement("div");
    ghost.className = "ghost";
    ghost.innerHTML = html;
    Object.assign(ghost.style, {
      left: rect.left + "px",
      top: rect.top + "px",
      width: rect.width + "px",
      height: rect.height + "px",
    });
    document.body.appendChild(ghost);
    const dx = to.left + to.width / 2 - (rect.left + rect.width / 2),
      dy = to.top + to.height / 2 - (rect.top + rect.height / 2);
    const out = opts.out;
    const frames = out
      ? [
          { transform: "translate(0,0) scale(.25)", opacity: 1, offset: 0 },
          {
            transform: `translate(${-dx * 0.4}px,${-dy * 0.4 - 60}px) scale(.8) rotate(-8deg)`,
            opacity: 1,
            offset: 0.5,
          },
          {
            transform: `translate(${-dx * 0.7}px,${-dy * 0.7 - 40}px) scale(.5) rotate(-14deg)`,
            opacity: 0,
          },
        ]
      : [
          { transform: "translate(0,0) scale(1)", offset: 0 },
          {
            transform: `translate(${dx * 0.35}px,${dy * 0.35 - 70}px) scale(1.08) rotate(${j % 2 ? 6 : -6}deg)`,
            offset: 0.35,
          },
          {
            transform: `translate(${dx}px,${dy}px) scale(.12) rotate(${j % 2 ? 20 : -20}deg)`,
            opacity: 0.4,
          },
        ];
    if (out) {
      ghost.style.left = to.left + to.width / 2 - rect.width / 2 + "px";
      ghost.style.top = to.top + to.height / 2 - rect.height / 2 + "px";
    }
    ghost
      .animate(frames, {
        duration: 900,
        delay: j * 110,
        easing: "cubic-bezier(.5,0,.4,1)",
        fill: "both",
      })
      .finished.then(() => {
        ghost.remove();
        if (!out) {
          bump();
          sparkle(to);
        }
      });
  });
}
function bump() {
  const bag = $("bag");
  if (!bag) return;
  bag.classList.remove("bump");
  void bag.offsetWidth;
  bag.classList.add("bump");
}
function sparkle(rect) {
  if (!motion()) return;
  for (let j = 0; j < 6; j++) {
    const s = document.createElement("i");
    s.className = "spark";
    s.style.left = rect.left + rect.width / 2 + "px";
    s.style.top = rect.top + rect.height / 2 + "px";
    document.body.appendChild(s);
    const a = (j / 6) * Math.PI * 2;
    s.animate(
      [
        { transform: "translate(0,0) scale(1)", opacity: 1 },
        {
          transform: `translate(${Math.cos(a) * 34}px,${Math.sin(a) * 34}px) scale(.2)`,
          opacity: 0,
        },
      ],
      { duration: 520, easing: "ease-out" },
    ).finished.then(() => s.remove());
  }
}
function floatText(anchor, text, good = true) {
  const el = $(anchor);
  if (!el || !motion()) return;
  const r = el.getBoundingClientRect();
  const f = document.createElement("span");
  f.className = "float " + (good ? "good" : "bad");
  f.textContent = text;
  f.style.left = r.left + r.width / 2 + "px";
  f.style.top = r.bottom + "px";
  document.body.appendChild(f);
  f.animate(
    [
      { transform: "translate(-50%,0)", opacity: 0 },
      { transform: "translate(-50%,8px)", opacity: 1, offset: 0.2 },
      { transform: "translate(-50%,30px)", opacity: 0 },
    ],
    { duration: 1400, easing: "ease-out" },
  ).finished.then(() => f.remove());
}
// Cards that arrive without a visible source pop up in the middle first.
function arrive(ids, title) {
  if (!ids.length) return;
  chime("trade");
  const box = document.createElement("div");
  box.className = "arrival";
  box.innerHTML = `<small class="kicker">${e(title)}</small><div class="hand">${ids.map((i) => mini(i)).join("")}</div>`;
  document.body.appendChild(box);
  setTimeout(
    () => {
      const sources = [...box.querySelectorAll(".mtg")].map((el) => ({
        rect: el.getBoundingClientRect(),
        html: el.outerHTML,
      }));
      box.remove();
      fly(sources);
    },
    motion() ? 1500 : 0,
  );
}
function depart(ids, title) {
  if (!ids.length) return;
  const bag = $("bag");
  if (!bag) return;
  const r = bag.getBoundingClientRect();
  const html = ids.map((i) => mini(i));
  fly(
    html.map((h) => ({
      rect: { left: r.left, top: r.top, width: 96, height: 134 },
      html: h,
    })),
    { out: true },
  );
  if (title) toast(title);
}
// Selecting a card only flips its own frame; nothing is redrawn.
function pickIn(set, id, max, selector, swap) {
  if (set.has(id)) set.delete(id);
  else if (set.size < max) set.add(id);
  else if (swap) {
    set.clear();
    set.add(id);
  }
  for (const b of document.querySelectorAll(selector)) {
    const on = set.has(JSON.parse(b.dataset.body).card);
    b.classList.toggle("on", on);
    b.setAttribute("aria-pressed", on);
    b.querySelector(".mtg")?.toggleAttribute("data-chosen", on);
  }
}
function syncCount(label, n, need, button) {
  const el = document.querySelector(label);
  if (el) el.textContent = label.endsWith(" b") ? `${n} / ${need}` : `${n} / ${need} gewählt`;
  const b = document.querySelector(button);
  if (b) b.disabled = n !== need;
}
function uiAction(a, d) {
  if (a === "joinCode" || a === "creating") {
    if (a === "joinCode") joinCode = !joinCode;
    else creating = !creating;
    startMenu();
    return true;
  }
  if (a === "sound") {
    sound = !sound;
    localStorage.setItem("nebelklang", sound ? "on" : "off");
    chime("join");
    if (!g) startMenu();
    else render();
    return true;
  }
  if (a === "stone") {
    touch(d.c);
    return true;
  }
  chime(a);
  if (a === "ingredient") {
    ingredients = ingredients.includes(d.card) ? ingredients.filter((i) => i !== d.card) : [...ingredients, d.card].slice(0, 2);
    retort = "";
    render();
    return true;
  }
  if (a === "pack" || a === "gift") {
    if (a === "pack") training.pack = training.pack === d.pack ? "" : d.pack;
    else training.card = training.card === d.card ? "" : d.card;
    render();
    return true;
  }
  if (duelAction(a, d)) return true;
  if (a === "cart") {
    cart[d.part] = cart[d.part] === d.card ? "" : d.card;
    render();
    return true;
  }
  if (a === "tribe" || a === "victim") {
    if (a === "tribe") rite.tribe = rite.tribe === d.tribe ? "" : d.tribe;
    else if (g.altar.hollow.includes(d.card)) rite.hollow = rite.hollow === d.card ? false : d.card;
    else rite.victims = rite.victims.includes(d.card) ? rite.victims.filter((i) => i !== d.card) : [...rite.victims, d.card].slice(0, g.altar.secret ? g.altar.need : 1);
    if (a === "victim" && !g.altar.hollow.includes(d.card)) rite.hollow = false;
    render();
    return true;
  }
  if (a === "brew") d.cards = [...ingredients];
  if (a === "dig") return hack(d.tile, document.querySelector(`[data-action="dig"][data-body='{"tile":${d.tile}}']`));
  if (a === "unpay") {
    asking = null;
    render();
    return true;
  }
  if (a === "pour") {
    if (d.k) pour(d.k, wish.lands[d.k] + d.n);
    else {
      wish.key = "";
      render();
    }
    return true;
  }
  if (a === "tribute") {
    // The same gold card cannot speak for both neighbours.
    const off = tribute[d.side] === d.card;
    for (const k in tribute) if (tribute[k] === d.card) delete tribute[k];
    if (off) delete tribute[d.side];
    else tribute[d.side] = d.card;
    render();
    return true;
  }
  if (a === "peace") d.cards = { ...tribute };
  if (a === "memory") {
    memory = memory === d.card ? "" : d.card;
    render();
    return true;
  }
  if (a === "often") {
    toast(d.text);
    return true;
  }
  if (a === "recall") d.card = memory;
  if (a === "onward") {
    localStorage.setItem(d.key + room, d.id);
    // After the last discovery the map shows how the fog lifts.
    if (d.key === "spots" && !spotted().length && sheeted.matches) pull(false);
    render();
    return true;
  }
  if (a === "gather") {
    togglePick(d.key);
    render();
    return true;
  }
  if (a === "handto") {
    handTo = d.id;
    render();
    return true;
  }
  if (a === "zoom") {
    zoomed = d.card;
    render();
    return true;
  }
  if (a === "look") {
    lookPick = d.look;
    redress();
    return true;
  }
  if (a === "sheet") {
    pull(!tall);
    return true;
  }
  if (a === "deal") {
    dealWith = d.id || "";
    sealsOpen = false;
    render();
    return true;
  }
  if (a === "seals") {
    sealsOpen = !sealsOpen;
    dealWith = "";
    render();
    return true;
  }
  if (a === "scrapfor") {
    scrapFor = d.resource || "";
    scrapIds = new Set();
    render();
    return true;
  }
  if (a === "sacrifice") {
    const need = scrapFor === "ap" ? 2 : 1;
    pickIn(scrapIds, d.card, need, ".sacrifice", need === 1);
    syncCount(".scrapline b", scrapIds.size, need, '[data-action="scrap"]');
    return true;
  }
  if (a === "menu") {
    menuOpen = !menuOpen;
    render();
    return true;
  }
  if (a === "mrole") {
    marketRole = d.role;
    render();
    return true;
  }
  if (a === "cycle") {
    encounter += d.step;
    render();
    return true;
  }
  if (a === "choose") {
    const o = g.p.offer;
    pickIn(chosen.ids, d.card, o.take, ".reward .choose", o.take === 1);
    document.querySelectorAll(".reward .slots .cb").forEach((x, j) => x.classList.toggle("on", j < chosen.ids.size));
    const claim = document.querySelector('.reward [data-action="pick"]');
    if (claim) claim.lastChild.textContent = claimLabel(chosen.ids.size);
    return true;
  }
  if (a === "dest" || a === "show") {
    encounter = 0;
    const own = d.k === g.p.loc && !d.map;
    if (own && a === "dest" && sheeted.matches) {
      dest = "";
      pull(true);
      return true;
    }
    tall = own;
  }
  if (a === "tab" || a === "show") {
    menuOpen = false;
    window.scrollTo(0, 0);
  }
  if (a === "move") lastStep = g.p.loc;
  if (a === "board") lastStep = g.p.loc;
  return false;
}
function afterUpdate(action, v) {
  if (duelCalls(v) && duelCalls(v) !== duelCalls(g)) {
    encounter = 0;
    tall = true;
    if (!action || action === "state") chime("ask");
  }
  if (g?.stage !== v.stage) {
    asking = null;
    menuOpen = false;
    encounter = 0;
  }
  if (g?.round !== v.round || g?.stage !== v.stage) {
    blows = {};
    rune = { guess: "", busy: false, shown: 0 };
    aim = { since: 0, at: null, busy: false };
  }
  if (action === "move" || action === "board") {
    beforeMove = lastStep;
    tall = false; // the walk is watched on the map
    encounter = 0;
    ingredients = [];
    retort = "";
    scrapFor = "";
  }
  if (action === "scrap") {
    scrapFor = "";
    scrapIds = new Set();
  }
  if (action === "trade" || action === "accept") sealsOpen = false;
  if (action === "market" || action === "move" || action === "board") marketRole = "";
  if (action === "take" && v.p?.offer) chime("reveal");
  if (action === "ready") {
    menuOpen = false;
    encounter = 0;
  }
  if (action === "settings") tab = "Lager";
}
document.addEventListener("keydown", (ev) => {
  if (
    ev.target.matches("input,select,textarea") ||
    working ||
    ev.altKey ||
    ev.ctrlKey ||
    ev.metaKey
  )
    return;
  if (ev.key === "Escape") {
    if (!g) {
      joinCode = false;
      creating = false;
      startMenu();
      return;
    }
    if (paying) return;
    if (zoomed) zoomed = "";
    else if (asking) asking = null;
    else if (menuOpen) menuOpen = false;
    else if (dest) dest = "";
    else if (
      ["Inventar", "Handel", "Quests", "Kartenpool", "Leitung", "Regeln"].includes(
        tab,
      )
    )
      tab = "";
    else if (!tv && g.stage !== "Lobby") menuOpen = true;
    render();
  }
  if (["ArrowDown", "ArrowUp"].includes(ev.key)) {
    const items = [
      ...document.querySelectorAll(
        ".choices button:not(:disabled), .choices a",
      ),
    ];
    if (items.length) {
      ev.preventDefault();
      const n = items.indexOf(document.activeElement);
      items[
        n < 0
          ? 0
          : (n + (ev.key === "ArrowUp" ? -1 : 1) + items.length) % items.length
      ].focus();
    }
  }
  if (ev.key === "ArrowLeft" || ev.key === "ArrowRight")
    document
      .querySelectorAll(".paging .arrow")
      [ev.key === "ArrowLeft" ? 0 : 1]?.click();
});
// The inventory is sorted by colour, the most frequent one first, then by name, so copies lie side by side.
const byName = (a, b) => a.name.localeCompare(b.name, "de") || a.set?.localeCompare(b.set || "") || 0;
const isLand = (c) => c.tags.includes("Land");
const shelfOf = (c) => (isLand(c) ? "land" : c.color.length > 1 ? "gold" : c.color || "none");
const shelfName = { W: "Weiß", U: "Blau", B: "Schwarz", R: "Rot", G: "Grün", gold: "Mehrfarbig", none: "Farblos", land: "Länder" };
function shelfOrder(cards) {
  const count = (k) => cards.filter((c) => shelfOf(c) === k).length;
  return [...[..."WUBRG"].sort((a, b) => count(b) - count(a)), "gold", "none", "land"];
}
// What the menu can show apart from the roles. empty: said when nothing fits.
const views = {
  creature: { label: "Kreaturen", only: (c) => c.tags.includes("Kreatur") },
  artifact: { label: "Artefakte", only: (c) => c.tags.includes("Artefakt") },
  land: { label: "Länder", only: isLand },
  copies: { label: "Im Rudel stärker", only: (c) => !!c.themes?.includes("copies"), empty: "Noch ruft hier keine Karte nach ihresgleichen." },
  cycling: { label: "Cycling", only: (c) => !!c.themes?.includes("cycling"), empty: "Noch dreht sich hier nichts." },
  shiny: { label: "Glitzerkarten", only: isSpecial, empty: "Noch glitzert hier nichts." },
  ...Object.fromEntries(Object.entries(tribes).map(([k, label]) => [k, { label, only: (c) => tribeOf(c.id).includes(k), empty: "Sie sind weitergezogen." }])),
};
const FOLK = 3; // a tribe shows up in the menu once this many follow, the largest first
function albumMenu(cards, basics) {
  const entry = ([k, l]) => [k, `${l.label} · ${cards.filter(l.only).length + (k === "land" ? basics : 0)}`];
  const some = (...keys) => options(Object.fromEntries(keys.map((k) => entry([k, views[k]]))), filter);
  const size = (k) => cards.filter(views[k].only).length;
  const folk = Object.keys(tribes).filter((k) => size(k) >= FOLK || k === filter).sort((a, b) => size(b) - size(a));
  const byRole = Object.fromEntries(roles.filter((r) => !tribes[r]).map((r) => entry([r, { label: r, only: (c) => c.tags.includes(r) }])));
  return `<select aria-label="Karten auswählen" id="roleFilter">${options({ "": `Alle Karten · ${cards.length + basics}` }, filter)}<optgroup label="Kartentyp">${some("creature", "artifact", "land")}</optgroup><optgroup label="Lohnt sich">${some("copies", "cycling", "shiny")}</optgroup>${folk.length ? `<optgroup label="Völker">${some(...folk)}</optgroup>` : ""}<optgroup label="Rolle">${options(byRole, filter)}</optgroup></select>`;
}
function pool() {
  const p = g.p,
    n = stock(p);
  const cards = p.cards.map((id) => ({ ...g.cards[id], id }));
  const view = views[filter];
  const order = shelfOrder(cards);
  const matching = cards
    .filter((c) => !filter || (view ? view.only(c) : c.tags.includes(filter)))
    .sort((a, b) => order.indexOf(shelfOf(a)) - order.indexOf(shelfOf(b)) || byName(a, b));
  // Basic lands are only counted, so they lie in the album as stacks.
  const basics = entries(p.lands).filter(([, x]) => x).sort(([, a], [, b]) => b - a);
  const basicCount = basics.reduce((sum, [, x]) => sum + x, 0);
  const piles = filter === "land" ? basics.map(([k, x]) => stack("land-" + k + "-b", x)).join("") : "";
  const curve = Array.from(
    { length: 7 },
    (_, i) => cards.filter((c) => Math.min(6, c.mana) === i).length,
  );
  const goal = size(),
    share = Math.min(100, Math.round((n / goal) * 100)),
    most = Math.max(1, ...curve);
  const landRow = `<div class="lands">${entries(p.lands)
    .map(
      ([k, x]) =>
        `<span class="landchip c-${k} ${x ? "" : "none"}" title="${lands[k]}">${manaSymbol(k)}<b>${x}</b><small>${labels[k]}</small></span>`,
    )
    .join("")}</div>`;
  const stats = `<div class="curve" role="img" aria-label="Manakurve: ${curve.map((x, j) => `${x} für ${j}${j === 6 ? "+" : ""}`).join(", ")}">${curve.map((x, j) => `<div><b>${x || ""}</b><i style="height:${Math.max(3, (x * 56) / most)}px"></i><small>${j}${j === 6 ? "+" : ""}</small></div>`).join("")}</div><small>Manakosten deiner Karten</small>`;
  const heading = (c, j) => {
    const k = shelfOf(c);
    return filter === "land" || (j && shelfOf(matching[j - 1]) === k) ? "" : `<h3 class="shelf">${k in hue ? manaSymbol(k) : ""}${shelfName[k]} <small>${matching.filter((x) => shelfOf(x) === k).length}</small></h3>`;
  };
  const list = matching
    .map((c, j) =>
      heading(c, j) + (c.img
        ? `<button class="sleeve" data-action="zoom" data-body="${e(JSON.stringify({ card: c.id }))}" aria-label="${e(c.name)} vergrößern">${mini(c.id, "", true)}</button>`
        : `<div class="sleeve">${mini(c.id, "", true)}</div>`),
    )
    .join("");
  return `${guestDesk()}<section class="frame satchel"><div class="albumtop"><div class="dial" style="--share:${share}" role="img" aria-label="${n} von ${goal} Karten"><b>${n}</b><small>/ ${goal}</small></div><div class="fill"><h2>Inventar</h2>
 <p>${n} von ${goal} Karten für das Deck dieser Runde gesammelt.</p></div></div>
 ${landRow}
 ${landless() ? `<p class="landnote">${sprite("gem", "#c9a25a")}<span>Nur ${g.landstock.n} Länder. Für ein Deck dieser Größe solltest du mindestens ${g.landstock.need} haben.</span></p>` : ""}
 <div class="stats-panel">${stats}</div>
 ${albumMenu(cards, basicCount)}
 ${cards.length ? "" : "<p>Noch keine Karten. Nimm eine Quest an!</p>"}
 ${cards.length && !matching.length && !piles ? `<p>${view?.empty || "Keine passenden Karten."}</p>` : ""}
 <div class="album">${piles}${list}</div></section>`;
}
// Observer Mode as a game board: a large map, everyone's progress and the latest news.
function board() {
  const goal = size();
  const rows = entries(g.players)
    .filter(([, t]) => !t.out)
    .map(
      ([id, t]) =>
        `<div class="seat" style="--tone:${tone(t.home || t.loc)}">${figure(id)}<div class="fill"><div class="row between"><b>${who(id)}</b><span class="where" style="color:${tone(t.loc)}">${t.ready ? (g.stage === "Reise" ? "Im Lager" : "Deck fertig") : road(id) ? "→ " + loc(t.loc) : loc(t.loc)}</span></div>
 <div class="meter"><i style="width:${Math.min(100, ((t.stock || 0) / goal) * 100)}%"></i></div><small>${t.stock || 0} / ${goal} Karten</small></div></div>`,
    )
    .join("");
  return `<main class="journey spectator"><div class="stagebox">${map("")}</div><aside class="board"><section class="frame"><div class="row between"><div><small class="kicker">${e(g.title)}</small><h2>${g.stage === "Reise" ? "" : "Deckbau · "}Runde ${g.round} / ${g.total}</h2></div><span id="timer"></span></div>${rows}</section>
 <section class="frame news"><small class="kicker">Neuigkeiten</small>${ticker.length ? ticker.map((t) => `<p style="--tone:${t.tone}">${e(t.text)}</p>`).join("") : `<p>${g.stage === "Reise" ? "Die Planeswalker brechen auf …" : "Überall entstehen Decks …"}</p>`}</section></aside></main>`;
}
// News for observers come from comparing two states, so nothing secret is needed.
function gossip(old, v) {
  if (!tv || !old || !roams(v)) return;
  if (old.stage !== v.stage) ticker = [];
  else {
    const add = (text, k) => ticker.unshift({ text, tone: tone(k) });
    for (const [id, t] of entries(v.players)) {
      const was = old.players[id];
      if (!was || t.out) continue;
      if (was.loc !== t.loc) add(`${t.name} ${t.warp ? "wandelt nach" : "reist nach"} ${placeName(t.loc, v)}`, t.loc);
      const more = (t.stock || 0) - (was.stock || 0);
      if (more > 0) add(`${t.name} erhält ${more === 1 ? "eine Karte" : more + " Karten"}`, t.loc);
      if (t.ready && !was.ready) add(`${t.name} ${v.stage === "Reise" ? "schlägt das Lager auf" : "hat das Deck fertig"}`, t.loc);
    }
    for (const f of v.feats || [])
      if (!old.feats?.some((x) => x.id === f.id)) {
        const text = `${v.players[f.player]?.name} vollendet „${f.title}“`;
        add(text, f.loc);
        cue(f.loc, text);
      }
    for (const m of v.games)
      if (m.kind === "Arena") {
        const was = old.games.find((x) => x.id === m.id),
          [a, b] = m.pair.map((i) => v.players[i]?.name);
        const text = !was ? `Duell in der Arena: ${a} gegen ${b}` : !was.winner && m.winner ? `${v.players[m.winner]?.name || "Niemand"} gewinnt das Duell` : "";
        if (text) {
          add(text, "A");
          cue("A", text);
        }
      }
    for (const n of ["haendler", "wetterlicht"]) {
      const at = v.npcs?.[n];
      if (at && named(at, v) && old.npcs?.[n] && old.npcs[n] !== at) add(`${npcInfo[n].name}: jetzt in ${v.places[at]}`, at);
    }
  }
  ticker = ticker.slice(0, 5);
}
// Step into the place or back out onto the map. The sheet glides from where the finger left it.
function pull(up) {
  const from = $("location")?.getBoundingClientRect().top;
  tall = up;
  render();
  const el = $("location");
  if (!el || from === undefined || !sheeted.matches || !motion()) return;
  const to = el.getBoundingClientRect().top;
  if (Math.abs(to - from) > 1) el.animate([{ top: from + "px" }, { top: to + "px" }], { duration: 360, easing: "cubic-bezier(.2,.9,.3,1)" });
}
let drag = null;
document.addEventListener("pointerdown", (ev) => {
  const sheet = $("location");
  drag = sheeted.matches && sheet && !sheet.classList.contains("fixed") && ev.target.closest("#location > :is(.grip, .dialogtop)") ? { y: ev.clientY, top: sheet.getBoundingClientRect().top, moved: false } : null;
});
document.addEventListener("pointermove", (ev) => {
  if (!drag) return;
  const dy = ev.clientY - drag.y;
  if (Math.abs(dy) > 8) drag.moved = true;
  if (drag.moved && $("location")) {
    $("location").style.transition = "none";
    $("location").style.top = Math.min(innerHeight - 120, Math.max(60, drag.top + dy)) + "px";
  }
});
function release(ev) {
  if (!drag) return;
  const { y, moved } = drag,
    dy = ev.clientY - y;
  drag = null;
  if (!moved) return; // a tap is handled as a click
  pull(ev.type === "pointercancel" || Math.abs(dy) < 50 ? tall : dy < 0);
  // A drag that ends on a button must not press it.
  const stop = (c) => c.stopPropagation();
  document.addEventListener("click", stop, { capture: true, once: true });
  setTimeout(() => document.removeEventListener("click", stop, true), 50);
}
document.addEventListener("pointerup", release);
document.addEventListener("pointercancel", release);
document.addEventListener("change", (ev) => {
  if (ev.target.id === "roleFilter") {
    filter = ev.target.value;
    render();
  }
});
let swipe;
document.addEventListener(
  "touchstart",
  (ev) => {
    swipe =
      ev.target.closest(".dialog") && ev.touches.length === 1
        ? ev.touches[0]
        : null;
  },
  { passive: true },
);
document.addEventListener(
  "touchend",
  (ev) => {
    if (!swipe) return;
    const dx = ev.changedTouches[0].clientX - swipe.clientX,
      dy = ev.changedTouches[0].clientY - swipe.clientY;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.5)
      document.querySelectorAll(".paging .arrow")[dx < 0 ? 1 : 0]?.click();
    swipe = null;
  },
  { passive: true },
);
