const $ = (id) => document.getElementById(id);
const e = (x) =>
  String(x ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
const entries = Object.entries;
const colors = { W: "Weiß", U: "Blau", B: "Schwarz", R: "Rot", G: "Grün" };
const lands = { W: "Ebene", U: "Insel", B: "Sumpf", R: "Gebirge", G: "Wald" };
const hue = {
  W: "#ffedae",
  U: "#70bcff",
  B: "#bf92da",
  R: "#f68765",
  G: "#85dba3",
};
const roles = [
  "Günstige Kreatur",
  "Spotremoval",
  "Card Draw",
  "Massremoval",
  "Ramp",
  "Counterspell",
  "Große Kreatur",
  "Elf",
  "Farbfixing",
  "Artefakt/Verzauberung entfernen",
  "Bounce",
  "Discard",
  "Friedhof zurückholen",
  "Lebensgewinn",
];
const cities = ["WUBRG", "WBR", "UBR", "WB", "G", "U", "WUBRG", "G", "S"];
const pos = {
  W: [50, 18],
  G: [18, 46],
  U: [88, 41],
  R: [16, 77],
  B: [87, 79],
  S: [17, 20],
  V: [81, 20],
  X: [46, 89],
  D: [14, 91],
  A: [76, 59],
  P: [54, 72],
  H: [50, 50],
};
const url = new URL(location.href),
  tv = url.searchParams.has("tv");
let offline = false;
let room = (url.searchParams.get("raum") || "").toUpperCase(),
  g = null,
  tab = "",
  dest = "",
  working = false,
  update = 0,
  clockDiff = 0,
  toastTimer,
  edit = "",
  filter = "",
  flight = [];
function random() {
  return Array.from(crypto.getRandomValues(new Uint8Array(24)), (n) =>
    n.toString(16).padStart(2, "0"),
  ).join("");
}
let token = tv ? random() : localStorage.getItem("access" + room) || random();
fireflies();
// A large message for everyone at once, e.g. when the game master starts the final minutes.
function announce(title, line) {
  const el = document.createElement("div");
  el.className = "omen";
  el.innerHTML = `<b>${e(title)}</b><small>${e(line)}</small>`;
  document.body.appendChild(el);
  if (typeof chime === "function") chime("reveal");
  setTimeout(() => el.remove(), 6500);
}
function toast(s) {
  $("toast").hidden = false;
  $("toast").textContent = s;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => ($("toast").hidden = true), 4200);
}
const val = (k) => $(k).value;
const btn = (text, action, data = {}, cls = "", off = false) =>
  `<button class="${cls}" data-action="${action}" data-body="${e(JSON.stringify(data))}" ${off ? "disabled" : ""}>${e(text)}</button>`;
const primary = (text, a, d = {}, off = false) =>
  btn(text, a, d, "primary", off);
// Sparks are shown as small glowing orbs instead of "2 AP".
const orbs = (n) =>
  `<span class="orbs" aria-label="${n} ${n === 1 ? "Funke" : "Funken"}">${'<i class="orb"></i>'.repeat(Math.max(0, n))}</span>`;
// A button whose label already is safe HTML (text parts escaped by the caller).
const rich = (html, action, data = {}, cls = "", off = false) =>
  `<button class="${cls}" data-action="${action}" data-body="${e(JSON.stringify(data))}" ${off ? "disabled" : ""}>${html}</button>`;
const options = (obj, cur = "") =>
  entries(obj)
    .map(
      ([id, t]) =>
        `<option value="${e(id)}" ${id === cur ? "selected" : ""}>${e(t)}</option>`,
    )
    .join("");
const field = (label, id, v = "", type = "text") =>
  `<label>${label}<input type="${type}" id="${id}" value="${e(v)}"></label>`;
const select = (label, id, opts, cur) =>
  `<label>${label}<select id="${id}">${options(opts, cur)}</select></label>`;
const panel = (title, body) =>
  `<section class="panel"><h2>${e(title)}</h2>${body}</section>`;
const fold = (title, body) =>
  `<details><summary>${e(title)}</summary>${body}</details>`;
const who = (i) => e(g.players[i]?.name || "Freilos");
const loc = (k) => e(g.places[k]);
const size = () => (g.round === 1 ? 30 : g.round === 2 ? 40 : 60);
const link = () => location.origin + "/?raum=" + room;
function enter(code) {
  location.href = "/?raum=" + encodeURIComponent(code.trim().toUpperCase());
}
async function rpc(action, data = {}, poll = false) {
  if (working) return;
  let seq = ++update;
  if (!poll) working = true;
  try {
    const request = {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...data,
        room,
        token,
        nonce: random(),
        action,
        rev: offline ? null : g?.rev,
      }),
    };
    const send = () =>
      fetch("/api", {
        ...request,
        signal: AbortSignal.timeout(7000),
      });
    // Both attempts carry the same command ID, even after a lost response.
    const r = await send().catch((err) => {
      if (poll) throw err;
      return send();
    });
    const v = await r.json();
    if (seq !== update) return;
    if (v.error) {
      if (
        !poll &&
        v.error.startsWith("Die gewünschte Rolle") &&
        confirm(v.error)
      ) {
        working = false;
        return rpc(action, { ...data, fallback: true });
      }
      if (!g && action == "state") {
        room = "";
        startMenu();
      }
      toast(v.error);
      return;
    }
    if (offline) {
      offline = false;
      document.body.classList.remove("offline");
      if (g) render();
    }
    if (v.same) return;
    if (
      poll &&
      g?.stage === "Lobby" &&
      v.stage === "Lobby" &&
      ["Quests", "Regeln", "Kartenpool"].includes(tab)
    )
      return;
    if (!tv) {
      localStorage.setItem("access" + v.room, token);
      localStorage.setItem("recent", v.room);
    }
    if (action == "create") {
      room = v.room;
      history.replaceState(null, "", "?raum=" + room);
    }
    if (
      g &&
      g.stage === v.stage &&
      poll &&
      document.querySelector("input[type=checkbox]:checked, .lane details[open]")
    )
      return;
    if (g?.stage !== v.stage) {
      tab = "";
      dest = "";
      filter = "";
    }
    if (action === "move" || action === "join") dest = "";
    if (action === "quest") edit = "";
    if (
      poll &&
      g &&
      !tv &&
      g.stage === v.stage &&
      ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)
    )
      return;
    afterUpdate(action, v);
    const omen = g && g.stage === "Reise" && v.stage === "Reise" && !g.deadline && v.deadline;
    const nameValue = $("name")?.value,
      locValue = $("loc")?.value;
    const old = g;
    v.at = performance.now();
    g = v;
    gossip(old, v);
    if (!tv && v.p) {
      const snapshot = {
        ...v,
        admin: false,
        players: { [v.me]: { name: v.p.name, loc: v.p.loc } },
        cards: Object.fromEntries(v.p.cards.map((i) => [i, v.cards[i]])),
        p: { ...v.p, offer: null, last: [] },
        custom: [],
        trades: [],
        games: [],
        partners: [],
        returns: {},
        log: [],
        stage: "Deckbau",
        deadline: 0,
      };
      try {
        localStorage.setItem("pool" + room, JSON.stringify(snapshot));
      } catch {}
    }
    clockDiff = v.now * 1000 - Date.now();
    render();
    react(old, v, action);
    rifts(old, v);
    if (omen) announce("Das Jahr neigt sich dem Ende zu …", "Die Reise endet in " + Math.round((v.deadline - v.now) / 60) + " Minuten.");
    if (nameValue && $("name")) $("name").value = nameValue;
    if (locValue && $("loc")) $("loc").value = locValue;
    if (action === "next" || action === "join") $("toast").hidden = true;
    if (v.msg) toast(v.msg);
    else if (["settings", "place", "quest", "unquest", "import"].includes(action))
      toast("Gespeichert");
  } catch (err) {
    console.error(err);
    if (!g && room && !tv && localStorage.getItem("pool" + room)) {
      g = JSON.parse(localStorage.getItem("pool" + room));
      tab = "Inventar";
      render();
    }
    if (g) {
      offline = true;
      document.body.classList.add("offline");
    }
    if (!poll) toast("Verbindung unterbrochen. Bitte erneut versuchen.");
  } finally {
    if (!poll) working = false;
  }
}
// Show what changed: flying cards, floating numbers and arrivals.
function react(old, v, action) {
  const before = old?.p,
    now = v.p;
  // The ring is handed over when the journey ends.
  if (before && now && old.stage === "Reise" && v.stage !== "Reise" && v.ring === v.me && old.ring !== v.me) {
    arrive(now.cards.filter((i) => v.cards[i]?.name === "Sisay's Ring"), "Du bist als Letztes mit der Wetterlicht geflogen");
  }
  raceNews(old, v);
  if (!before || !now || old.stage !== "Reise" || v.stage !== "Reise") return;
  const had = new Set(before.cards);
  const gained = now.cards.filter((i) => !had.has(i));
  const lost = before.cards.filter((i) => !now.cards.includes(i));
  // Exploring Koilos adds the stone at once, but it is only seen when the reward has been accepted.
  const henge = (p, all) => !p.offer && p.cards.some((i) => all[i]?.name === "Henge of Ramos");
  if (henge(now, v.cards) && !henge(before, old.cards) && !before.cards.some((i) => old.cards[i]?.name === "Henge of Ramos" && i !== before.offer?.gift) && !now.done.includes("steinkreis")) setTimeout(awaken, 900);
  if (["pick", "buy", "bazaar", "cameo", "accept"].includes(action)) {
    const sources = flight.filter((f) => action === "pick" || gained.includes(f.id));
    if (sources.length) {
      chime(action === "pick" ? "pick" : "trade");
      fly(sources);
    }
    const rest = gained.filter((i) => !sources.some((f) => f.id === i));
    if (rest.length) arrive(rest, "Erhalten");
  } else if (gained.length) {
    const t = old.trades?.find((t) => t.ids.some((i) => gained.includes(i)));
    arrive(gained, t ? "Handel mit " + (v.players[t.pair[0] === v.me ? t.pair[1] : t.pair[0]]?.name || "") : "Erhalten");
  }
  if (lost.length && action !== "scrap") {
    const t = old.trades?.find((t) => t.ids.some((i) => lost.includes(i)));
    depart(lost, t ? "Karte übergeben an " + (v.players[t.pair[0] === v.me ? t.pair[1] : t.pair[0]]?.name || "") : "");
  }
  flight = [];
  for (const [key, id] of [["coins", "stat-coins"], ["hints", "stat-hints"], ["ap", "stat-ap"]]) {
    const delta = now[key] - before[key];
    if (delta) {
      floatText(id, (delta > 0 ? "+" : "") + delta, delta > 0);
      if (key === "coins" && delta > 0) chime("coin");
    }
  }
  if (action === "trade" && v.trades.length > (old.trades?.length || 0)) {
    const lane = document.querySelector(".lane.outgoing:last-of-type .goods.forward");
    if (lane) lane.classList.add("sent");
  }
  for (const [id, t] of entries(v.players)) {
    const was = old.players[id];
    if (id !== v.me && was && was.loc !== t.loc && t.loc === now.loc && !t.out)
      toast(t.name + " ist in " + v.places[t.loc] + " eingetroffen.");
  }
}
// Look up card images by name, 75 names per request as Scryfall allows.
async function withImages(rows) {
  const names = [...new Set(rows.filter((r) => !r.img).map((r) => r.name.trim()))];
  const found = {};
  for (let i = 0; i < names.length; i += 75) {
    try {
      const r = await fetch("https://api.scryfall.com/cards/collection", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ identifiers: names.slice(i, i + 75).map((name) => ({ name })) }),
      });
      for (const c of (await r.json()).data || []) {
        const uris = c.image_uris || c.card_faces?.[0]?.image_uris;
        const hit = uris && { img: uris.normal, type: c.type_line };
        if (!hit) continue;
        found[c.name.toLowerCase()] = hit;
        if (c.card_faces) found[c.card_faces[0].name.toLowerCase()] = hit;
      }
    } catch {}
    await new Promise((ok) => setTimeout(ok, 120));
  }
  for (const r of rows) Object.assign(r, found[r.name.trim().toLowerCase()] || {});
}
function settings() {
  return panel(
    "Regeln",
    `${field("Name des Abenteuers", "advtitle", g.title)}
 ${field("Turnierrunden (1–12)", "total", g.total, "number")}
 ${field("Endspurt in Minuten (1–90)", "minutes", g.minutes, "number")}
 <div class="row">${g.ap.map((x, i) => `<div class="fill">${field("Funken Reise " + (i + 1) + (i === 2 ? "+" : ""), "ap" + i, x, "number")}</div>`).join("")}</div>
 ${select("Gleichstand an der Spitze", "tie", { yes: "Gegnerpunkte, dann Finale", no: "Direkt ins Finale" }, g.tie ? "yes" : "no")}
 ${primary("Regeln speichern", "settings")}`,
  );
}
function card(i, actions = "", pocket = false) {
  const c = g.cards[i];
  if (!c)
    return `<div class="card">${i.startsWith("land-") ? lands[i[5]] : "✦ Verdeckte Karte"} ${actions}</div>`;
  return `<div class="card" style="--color:${hue[c.color[0]] || "#b5b2ac"}"><strong>${e(c.name)}</strong> · ${c.mana}
 <small>${[...c.color].map((k) => colors[k]).join(" / ") || "Farblos"} · ${e(c.tags.join(" · "))}</small>${pocket && c.pocket ? `<small>${e(i)} · ${e(c.pocket)}</small>` : ""}${actions}</div>`;
}
function specials(c, p) {
  if (c === "X") {
    const offered = new Set(g.trades.flatMap((t) => t.ids));
    const spare = p.cards.filter(
      (i) => g.cards[i].kind === "normal" && !g.cards[i].special && !g.cards[i].tags.includes("Land") && !offered.has(i),
    );
    const deals = {
      ap: ["1 Funke", 2, "ap"],
      coins: ["1 Treasure", 1, "gold"],
      hints: ["1 Hinweis", 1, "clue"],
    };
    const head = `<div class="talk"><div class="portrait">${sprite("sword")}</div><div><h3>Die Plünderer von Koilos</h3><small>Sie nehmen Karten und geben dir etwas dafür.</small></div></div>`;
    if (!spare.length) return head + "<p>Du hast nichts, was sie gebrauchen könnten.</p>";
    if (!scrapFor || !deals[scrapFor])
      return `${head}<p>Was willst du haben?</p><div class="barter">${entries(deals)
        .map(([resource, [label, n, icon]]) => {
          const off = resource === "ap" && (p.flags.includes("scrap") || spare.length < 2);
          return `<button class="deal" data-action="scrapfor" data-body='${JSON.stringify({ resource })}' ${off ? "disabled" : ""}>${sprite(icon)}<b>${label}</b><small>für ${n === 1 ? "1 Karte" : n + " Karten"}${resource === "ap" ? " · einmal pro Reise" : ""}</small></button>`;
        })
        .join("")}</div>`;
    const [label, need, icon] = deals[scrapFor];
    return `${head}<div class="tollbar">${sprite(icon)}<span>Du erhältst <b>${label}</b> für ${need === 1 ? "1 Karte" : need + " Karten"}</span></div>
 <p class="pickline scrapline">${need === 1 ? "Wähle die Karte, die du abgibst" : "Wähle 2 Karten, die du abgibst"} · <b>${scrapIds.size} / ${need}</b></p>
 <div class="hand small sacrifices">${spare.map((i) => `<button class="choose sacrifice ${scrapIds.has(i) ? "on" : ""}" data-action="sacrifice" data-body="${e(JSON.stringify({ card: i }))}" aria-pressed="${scrapIds.has(i)}">${mini(i, scrapIds.has(i) ? "data-chosen" : "")}</button>`).join("")}</div>
 <div class="commands">${primary("Abgeben für " + label, "scrap", { resource: scrapFor }, scrapIds.size !== need)}${btn("Zurück", "scrapfor", { resource: "" })}</div>`;
  }
  if (c === "V") return sphinxPage(p);
  if (c === "A") {
    const rivals = entries(g.players).filter(
      ([i, t]) => i !== g.me && t.loc === "A",
    );
    return `<div class="talk"><div class="portrait">${sprite("sword")}</div><div><h3>Arena von Estark</h3><small>Ein Duell pro Reise, ohne Turnierpunkte. Beide müssen hier sein.</small></div></div>
 <div class="row">${rivals.map(([player, t]) => btn(t.name + " herausfordern", "arena", { player })).join("") || "<p>Niemand da, den du fordern könntest.</p>"}</div>${games("Arena")}`;
  }
  if (c === "P") return shrine(p);
  return "";
}
function coins(n) {
  return n
      ? `<span class="coins">${Array.from({ length: Math.min(n, 5) }, () => sprite("gold")).join("")}${n > 5 ? "×" + n : ""}</span>`
      : `<span class="coins dim">Geschenk</span>`;
}
function tradeLane(t) {
  const p = g.p;
    const [from, to] = t.pair,
      mine = from === g.me,
      swap = t.ids.length === 2;
    return `<div class="lane ${mine ? "outgoing" : "incoming"}">
 <div class="side">${figure(from)}<small>${who(from)}</small></div>
 <div class="track">
  <div class="goods forward">${mini(t.ids[0])}<span class="arrow-run">›››</span></div>
  ${swap ? `<div class="goods back"><span class="arrow-run">‹‹‹</span>${mini(t.ids[1])}</div>` : t.price ? `<div class="goods back"><span class="arrow-run">‹‹‹</span>${coins(t.price)}</div>` : `<div class="goods back">${coins(0)}</div>`}
 </div>
 <div class="side">${figure(to)}<small>${who(to)}</small></div>
 <div class="laneactions">${
   t.pair[1] === g.me
     ? primary(swap ? "Tausch annehmen" : t.price ? "Kaufen · " + t.price + " Treasure" : "Annehmen", "accept", { id: t.id }, !swap && p.coins < t.price) +
       (!swap && p.cards.length
         ? fold(
             "Lieber Karte gegen Karte?",
             select("Deine Karte", "swap" + t.id, Object.fromEntries(p.cards.map((i) => [i, g.cards[i].name]))) +
               btn("Gegenangebot", "counter", { id: t.id }),
           )
         : "")
     : `<small>Wartet auf ${who(t.pair[1])} …</small>`
 }${btn(mine ? "Zurückziehen" : "Ablehnen", "cancel", { id: t.id })}</div>
 </div>`;
}
// One offer form; with a partner given it sends only to them.
function offerForm(partner) {
  const p = g.p;
  if (!p.cards.length) return "<p>Du hast noch keine Karten zum Tauschen.</p>";
  const list = partner ? [partner] : g.partners;
  const offered = new Set(g.trades.flatMap((t) => t.ids));
  const free = p.cards.filter((i) => !offered.has(i));
  if (!free.length) return "<p>Alle deine Karten liegen schon in Angeboten.</p>";
  if (!list.length) return "<p>Gerade ist kein Handelspartner erreichbar.</p>";
  return `<div class="offer"><h3>Neues Angebot</h3>
 ${partner ? `<input type="hidden" name="other" value="${e(partner)}">` : `<div class="partners">${list.map((i, j) => `<label class="partner"><input type="radio" name="other" value="${e(i)}" ${j ? "" : "checked"}>${figure(i)}<span>${who(i)}</span></label>`).join("")}</div>`}
 <label>Deine Karte<select name="tradecard">${options(Object.fromEntries(free.map((i) => [i, g.cards[i].name])), "")}</select></label>
 <label>Preis in Treasure (0 = verschenken)<input name="price" type="number" value="1" min="0"></label>
 ${primary("Angebot senden", "trade")}</div>`;
}
function trade() {
  const p = g.p;
  const seal = g.sealed
    ? `<p class="sealnote">${sprite("seal")} Dein Petschaft verbindet dich mit allen, die ebenfalls eines tragen.</p>`
    : `<p class="sealnote">Ohne Petschaft tauschst du nur im Bazaar of Baghdad. Ein Petschaft erhältst du mit dem Bibliotheksschein der Tolarianischen Akademie.</p>`;
  return panel("Handel", `${seal}${g.trades.map(tradeLane).join("")}${offerForm()}`);
}
// The Tauschbörse in the Bazaar: everyone here, one tap to trade.
function exchange() {
  const here = entries(g.players)
    .filter(([i, t]) => i !== g.me && t.loc === "H" && !t.out)
    .map(([i]) => i);
  return `<div class="talk"><div class="portrait">${sprite("seal")}</div><div><h3>Die Tauschbörse</h3><small>Hier tauscht jeder mit jedem, auch ohne Petschaft.</small></div></div>
 ${here.length ? `<div class="pickpartner">${here.map((i) => `<button class="company" data-action="deal" data-body="${e(JSON.stringify({ id: i }))}">${figure(i, true)}<span class="fill">${who(i)}</span><span class="go">Tauschen ›</span></button>`).join("")}</div>` : "<p>Gerade ist kein anderer Planeswalker im Basar. Warte, bis jemand kommt.</p>"}
 ${g.trades.map(tradeLane).join("")}`;
}
// Trading with one planeswalker, opened from the place or the signet.
function deal(id) {
  const t = g.players[id],
    open = g.partners.includes(id);
  const lanes = g.trades.filter((x) => x.pair.includes(id)).map(tradeLane).join("");
  return `<div class="curtain dealing"><section class="frame dialog">
 <div class="dialogtop"><div class="place"><span>Tauschen mit ${who(id)}</span></div>${btn("×", "deal", { id: "" }, "arrow")}</div>
 <div class="faceoff">${figure(g.me)}<span class="arrow-run">⇄</span>${figure(id)}</div>
 ${lanes}
 ${open ? offerForm(id) : `<p class="sealnote">${t.loc === g.p.loc ? "Hier könnt ihr nicht tauschen." : e(t.name) + " ist zu weit weg."} Tauschen geht im Bazaar of Baghdad oder wenn ihr beide ein Petschaft tragt. Ein Petschaft gibt es mit dem Bibliotheksschein der Tolarianischen Akademie.</p>`}
 </section></div>`;
}
// Everyone who carries a signet, reachable from anywhere.
function seals() {
  const list = g.sealers || [];
  return `<div class="curtain dealing"><section class="frame dialog">
 <div class="dialogtop"><div class="place"><span>${sprite("seal")} Petschaft</span></div>${btn("×", "seals", {}, "arrow")}</div>
 <p>Diese Planeswalker tragen ebenfalls ein Petschaft. Mit ihnen kannst du von überall tauschen.</p>
 ${list.length ? list.map((i) => `<button class="company" data-action="deal" data-body="${e(JSON.stringify({ id: i }))}">${figure(i, true)}<span class="fill">${who(i)} · ${e(g.places[g.players[i].loc] || "")}</span><span class="go">Tauschen ›</span></button>`).join("") : "<p>Noch hat niemand sonst ein Petschaft.</p>"}
 </section></div>`;
}
function games(kind) {
  return g.games
    .filter((m) => m.round === g.round && m.kind === kind && !m.closed)
    .map((m) => {
      const [a, b] = m.pair;
      const opts = [a, b, ...(kind === "Swiss" ? ["draw"] : [])];
      const title = (i) => (i === "draw" ? "Remis" : g.players[i].name);
      const can = !m.winner && m.pair.includes(g.me);
      const rested = [a, b].filter((i) => i && g.players[i]?.rested && kind === "Swiss");
      const fighter = (i, side) =>
        i
          ? `<div class="fighter ${side} ${m.winner === i ? "won" : m.winner && m.winner !== "draw" ? "lost" : ""}" style="--tone:${tone(g.players[i].home)}">${m.winner === i && b ? crown() : ""}${figure(i)}<b>${who(i)}</b>${kind === "Arena" ? "" : `<small>${g.stats[i]?.points ?? 0} Punkte</small>`}</div>`
          : `<div class="fighter ${side} none"><b>Freilos</b></div>`;
      return `<div class="item duel"><div class="ring">${fighter(a, "left")}<span class="versus">${b ? "VS" : "–"}</span>${fighter(b, "right")}</div>
 ${rested.length ? `<p class="restnote"><span>${rested.map(who).join(" und ")} ${rested.length > 1 ? "starten" : "startet"} mit einer Karte mehr auf der Hand.</span></p>` : ""}
 ${m.winner ? `<b>${b ? "Ergebnis" : "Freilos"} · ${e(title(m.winner))}</b>` : m.proposal ? `<p>${who(m.proposal[0])} meldet ${e(title(m.proposal[1]))}. Gegenseite bestätigt durch dieselbe Auswahl.</p>` : "<p>Ergebnis offen</p>"}
 ${can ? `<div class="row">${opts.map((winner) => btn(title(winner), "result", { id: m.id, winner })).join("")}</div>` : ""}
 ${g.admin && b && g.stage === kind ? fold("Ergebnis festlegen", opts.map((winner) => btn(title(winner), "result", { id: m.id, winner, override: true })).join("")) : ""}</div>`;
    })
    .join("");
}
function ladder() {
  const rows = byRank(),
    most = Math.max(1, ...rows.map(([, s]) => s.points));
  return panel(
    "Rangliste",
    `<table class="ladder"><thead><tr><th></th><th>Spieler</th><th>Punkte</th><th title="Punkte aller bisherigen Gegner, entscheidet bei Gleichstand">Gegner</th><th>Verloren</th></tr></thead><tbody>
 ${rows
   .map(
     ([i, s], n) =>
       `<tr data-id="${e(i)}" class="${i === g.me ? "mine" : ""}" style="--tone:${tone(g.players[i].home)}"><td class="rank">${n + 1}</td><td><span class="entrant">${figure(i, true)}${who(i)}</span><i class="score" style="width:${Math.round((s.points / most) * 100)}%"></i></td><td><b>${s.points}</b></td><td>${s.buchholz}</td><td>${s.losses}</td></tr>`,
   )
   .join("")}</tbody></table>`,
  );
}
function round() {
  if (g.winner) return `<div class="split finish">${ceremony()}${ladder()}</div>`;
  return `<div class="split">${panel(
    g.stage === "Deckbau"
      ? "Deckbau · " + size() + " Karten"
      : g.stage === "Finale"
        ? "Entscheidung · Best-of-One"
        : "Swiss · Runde " + g.round,
    g.stage === "Deckbau"
      ? "<p>Hol deine Karten bei der Spielleitung ab. Bau dein Deck und nutze den Kartenpool zur Kontrolle.</p>"
      : games(g.stage),
  )}${ladder()}</div>`;
}
function host() {
  const pending = [],
    back = [];
  for (let [player, t] of entries(g.players))
    for (let card of t.cards) {
      let send = !t.sent.includes(card);
      if (send || g.stage === "Ende")
        (send && g.stage !== "Ende" ? pending : back).push({ player, card });
    }
  const list = (items, action) =>
    items
      .sort((a, b) =>
        g.cards[a.card].pocket.localeCompare(g.cards[b.card].pocket),
      )
      .map((d) =>
        card(
          d.card,
          btn(
            g.players[d.player].name +
              " · " +
              (action === "send" ? "ausgeben" : "einfordern"),
            action,
            d,
          ),
          true,
        ),
      )
      .join("");
  const players = entries(g.players)
    .map(([player, t]) =>
      fold(
        t.name + " · " + t.cards.length + " Karten",
        `<p>${entries(t.lands)
          .map(([k, v]) => lands[k] + " " + v)
          .join(" · ")}</p>
 ${["ap", "coins", "hints"].map((key, j) => `<div class="row">${btn("−", "correct", { key, player, delta: -1 })}${["Funken", "Treasure", "Hinweise"][j]} ${t[key]}${btn("+", "correct", { key, player, delta: 1 })}</div>`).join("")}
 ${
   g.stage === "Deckbau"
     ? `<p>Abenteurergilde · bis zu 4 günstige Kreaturen ergänzen, falls weniger als ${[18, 23, 36][Math.min(2, g.round - 1)]} Nichtländer vorliegen.</p><div class="row">${entries(
         colors,
       )
         .map(([color, label]) => btn(label, "aid", { player, color }))
         .join("")}</div>`
     : ""
 }
 ${!t.out && ["Reise", "Deckbau"].includes(g.stage) ? btn("Ausstieg", "resign", { player }) : ""}
 ${field("Freies Exemplar per ID", "give" + player)}${btn("Zuweisen", "give", { player })}
 ${t.cards.map((i) => card(i, btn("Einfordern", "remove", { player, card: i }), true)).join("")}`,
      ),
    )
    .join("");
  return `<div class="split"><div>${panel(
    "Spielleitung",
    `<p>${g.free} freie Karten · ${g.demo ? "Demo-Binder" : "Eigener Bestand"}</p>
 ${tvButton()}${players}`,
  )}
 ${panel("Verlauf", g.log.slice().reverse().map(e).join("<br>"))}</div><div>
 ${panel(
   "Rückgabe · " + Object.keys(g.returns).length,
   entries(g.returns)
     .map(([i, n]) => card(i, btn(n + " · erhalten", "returned", { card: i }), true))
     .join("") || "<small>Keine offenen Rückgaben</small>",
 )}
 ${panel("Ausgabe · " + pending.length, list(pending, "send") || "<small>Nichts auszugeben</small>")}
 ${back.length ? panel("Abschluss", list(back, "remove")) : ""}</div></div>`;
}
const kinds = {
  lands: "Nur Standardländer der Region",
  cards: "Karten der Region",
  rich: "Bessere Karten (Rolle, Gastfarbe)",
  any: "Beliebige Karten aus dem ganzen Pool",
  artifacts: "Artefakte",
  wild: "Wildnis: Land und Artefakt",
  sign: "Petschaft",
  fixed: "Legendäre Karte",
  bundle: "Feste Questkarten (nur eingebaute Quests)",
  ruin: "Schaden und Zerstörung in Rot oder Schwarz",
  choice: "Eine von mehreren Questkarten (nur eingebaute Quests)",
};
const tiers = {
  "": "Alle Karten",
  common: "Commons, dazu 1 Uncommon",
  uncommon: "Uncommons (auch Rares), dazu 1 Common",
};
const conditions = {
  "": "Keine, immer sichtbar",
  color: "Mindestens N Karten einer Farbe",
  artifacts: "Mindestens N Artefakte",
  lands: "Mindestens N Länder",
  allcolors: "Karten aller fünf Farben",
  first: "Als Erster an diesem Ort angekommen",
  card: "Besitzt eine bestimmte Karte",
  role: "Mindestens N Karten einer Rolle",
  compass: "Hat noch keinen Sternkompass selbst gefunden",
  hunt: "Besitzt Wälder, Gebirge und drei Bestien",
};
const limits = {
  repeat: "Wiederholbar",
  player: "Einmal pro Spieler",
  phase: "Einmal pro Spieler und Reise",
  global: "Legendär: nur ein Spieler am Tisch",
};
function editor() {
  let q = g.custom.find((q) => q.key === edit) || {};
  const byPlace = entries(g.places)
    .map(([k, title]) => {
      const list = g.custom.filter((x) => x.loc === k);
      return list.length
        ? `<div class="questgroup"><small style="color:${hue[k] || "var(--gold)"}">${e(title)}</small>${list
            .map(
              (x) =>
                `<button class="questrow ${x.key === edit ? "selected" : ""} ${x.limit === "global" ? "q-legend" : x.limit === "player" ? "q-once" : ""}" data-action="edit" data-body="${e(JSON.stringify({ key: x.key }))}"><span class="fill">${e(x.title)}</span><small>${x.cost} Funken · ${x.take}/${x.show}${x.rarity ? " · " + (x.rarity === "common" ? "Commons" : "Uncommons") : ""}${x.phase > 1 ? " · ab Runde " + x.phase : ""}${x.price_hints || x.price_coins ? " · Gerücht" : ""}</small></button>`,
            )
            .join("")}</div>`
        : "";
    })
    .join("");
  return `<div class="split"><div>${panel(
    q.key ? "Quest bearbeiten" : "Neue Quest",
    `${field("Name der Quest", "title", q.title)}
 ${select("Ort", "qloc", g.places, q.loc)}
 ${select("Belohnung", "kind", kinds, q.kind || "cards")}
 ${select("Rarität", "rarity", tiers, q.rarity || "")}
 <div class="grid">${[
   ["Funken-Kosten", "cost", 1],
   ["Karten gezeigt", "show", 3],
   ["Davon behalten", "take", 2],
   ["Ab Runde", "phase", 1],
 ]
   .map(([l, k, v]) => field(l, k, q[k] ?? v, "number"))
   .join("")}</div>
 ${select("Häufigkeit", "limit", limits, q.limit || "repeat")}
 ${fold(
   "Freischalten (Gerücht)",
   `<p>Mit einem Preis ist die Quest zuerst verborgen. Fehlt dem Spieler höchstens die Gerüchte-Schwelle, erscheint sie im Nebel. Nach dem Bezahlen bleibt sie für ihn offen. Pro Besuch taucht höchstens ein neues Gerücht auf.</p>
 <div class="grid">${field("Preis in Hinweisen", "price_hints", q.price_hints || 0, "number")}${field("Preis in Treasure", "price_coins", q.price_coins || 0, "number")}${field("Gerücht ab fehlenden", "near", q.near ?? 1, "number")}</div>`,
 )}
 ${fold(
   "Zugangsbedingung und Extras",
   `<p>Die Quest erscheint nur, wenn der Spieler die Bedingung erfüllt. Bei „Legendär“ bekommt sie der Erste, der sie erfüllt und annimmt.</p>
 ${select("Zugangsbedingung", "cond", conditions, q.cond || (q.need ? "role" : ""))}
 <div class="grid">${field("Anzahl N", "count", q.count || 0, "number")}${select("Farbe", "color", { "": "–", ...colors }, q.color || "")}</div>
 ${select("Rolle", "need", { "": "–", ...Object.fromEntries(roles.map((r) => [r, r])) }, q.need)}
 ${field("Kartenname (genau wie auf der Karte)", "card", q.card || "")}
 ${select("Gesuchte Rolle in der Belohnung", "tag", { "": "Beliebig", ...Object.fromEntries(roles.map((r) => [r, r])) }, q.tag)}
 ${select("Legendäre Karte", "fixed", { "": "Keine", ...g.legends }, q.fixed)}
 <div class="grid">${field("Zusätzlich Treasure", "coins", q.coins || 0, "number")}${field("Zusätzlich Hinweise", "hints", q.hints || 0, "number")}</div>`,
 )}
 <div class="row">${primary("Quest speichern", "quest")}${q.key ? btn("Löschen", "unquest", { key: q.key }) : ""}${btn("Neue Quest", "edit", { key: "" })}</div>`,
  )}
 ${panel("Ort hinzufügen", field("Name des Ortes", "placeName") + select("Weg nach", "connect", g.places) + btn("Ort hinzufügen", "place"))}</div>
 <div>${panel("Quests nach Ort", byPlace || "Noch keine Quests.")}</div></div>`;
}
function cardpool() {
  const pool = Object.values(g.cards || {});
  return panel(
    "Kartenpool",
    `<p>${g.demo ? "Zum Ausprobieren ist ein fiktiver Demo-Binder geladen." : "Euer eigener Binder ist geladen."} ${g.free} Exemplare sind frei.</p>
 <p>Importiere deinen Binder als CSV mit Semikolon oder als JSON-Liste. Eine Zeile pro Exemplar. Das Lagerfach siehst nur du als Spielleitung.</p>
 <a href="/beispiel.csv" download>Musterdatei herunterladen</a>
 <input type="file" id="file" accept=".csv,.json">${primary("Kartenpool ersetzen", "import")}`,
  );
}
function timer() {
  if (!$("timer") || !g.deadline) return;
  let n = Math.max(
    0,
    Math.ceil(g.deadline - (g.paused || (Date.now() + clockDiff) / 1000)),
  );
  $("timer").textContent =
    Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0");
}
document.addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && ev.target.id === "code")
    document.querySelector('[data-action="enter"]')?.click();
  if (ev.key === "Enter" && ev.target.id === "name")
    document.querySelector('[data-action="join"]')?.click();
});
document.addEventListener("click", async (ev) => {
  let b = ev.target.closest("[data-action]");
  if (!b || working) return;
  if (offline && !["filter", "tab"].includes(b.dataset.action))
    return toast("Offline · nur Lesen möglich");
  let a = b.dataset.action,
    d = JSON.parse(b.dataset.body);
  // Whatever costs something is asked for once more, then the price flies into the quest.
  if (a === "pay") {
    if (!asking || paying) return;
    const deal = asking;
    paying = true;
    await spend(bill(deal.a, deal.d));
    paying = false;
    asking = null;
    a = deal.a;
    d = deal.d;
    b = [...document.querySelectorAll(`[data-action="${a}"]`)].find((x) => x.dataset.body === deal.body) || b;
  } else if (!paying && bill(a, d)) {
    asking = { a, d, body: b.dataset.body };
    chime("ask");
    return render();
  }
  if (paying || uiAction(a, d)) return;
  if (a === "brew") {
    const why = refusal(ingredients);
    if (why) return decline(why);
    paying = true;
    try {
      await stew();
    } finally {
      paying = false;
    }
    ingredients = [];
  }
  if (a === "enter")
    return val("code").trim().length === 5
      ? enter(val("code"))
      : toast("Fünf Zeichen eingeben");
  if (a === "watch") {
    const wanted = val("code").trim().toUpperCase();
    if (wanted.length !== 5) return toast("Fünf Zeichen eingeben");
    location.href = "/?raum=" + encodeURIComponent(wanted) + "&tv";
    return;
  }
  if (a === "resume") return enter(localStorage.getItem("recent"));
  if (
    a === "tab" ||
    a === "show" ||
    a === "dest" ||
    a === "filter" ||
    a === "edit"
  ) {
    if (a === "tab") {
      tab = d.tab;
      dest = "";
    }
    if (a === "show") {
      tab = "Welt";
      dest = d.k;
    }
    if (a === "dest") dest = d.k;
    if (a === "show" && d.k === g.p.loc) {
      const index = g.quests.findIndex((q) => q.tag === filter);
      if (index !== -1) encounter = index;
    }
    if (a === "filter") filter = d.role;
    if (a === "edit") edit = d.key;
    render();

    return;
  }
  if (a === "create") d = { title: $("advname")?.value || "" };
  if (a === "join")
    d = { name: val("name").trim() || "Wanderer", loc: val("loc"), look: lookPick };
  if (a === "settings")
    d = {
      minutes: +val("minutes"),
      total: +val("total"),
      tie: val("tie") === "yes",
      ap: [0, 1, 2].map((i) => +val("ap" + i)),
      title: val("advtitle"),
    };
  if (
    a === "next" &&
    g.stage === "Reise" &&
    !confirm(
      "Die Reise endet jetzt für alle. Wer noch eine Belohnung offen hat, bekommt sie automatisch. Weiter zum Goblinrennen?",
    )
  )
    return;
  if (a === "pick") d.ids = [...chosen.ids];
  if (a === "scrap") d.ids = [...scrapIds];
  if (a === "shrine") d.lands = wish.lands;
  // Remember where cards are shown so they can fly to the inventory.
  flight = [];
  if (a === "pick")
    flight = [...document.querySelectorAll(".reward [data-chosen]")];
  if (a === "shoot" && g.range?.goal != null && (d.at = await loose()) == null) return;
  if (a === "buy" || a === "bazaar" || a === "cameo")
    flight = [b.closest(".ware")?.querySelector(".mtg")];
  if (a === "accept")
    flight = [...b.closest(".lane").querySelectorAll(".goods .mtg")];
  if (a === "trade") flight = [];
  flight = flight
    .filter(Boolean)
    .map((el) => ({ id: el.dataset.card, rect: el.getBoundingClientRect(), html: el.outerHTML }));
  const box = b.closest(".offer") || document;
  if (a === "trade")
    d = {
      player: box.querySelector("input[name=other][type=hidden], input[name=other]:checked")?.value,
      card: box.querySelector("[name=tradecard]")?.value,
      price: +box.querySelector("[name=price]")?.value,
    };
  if (a === "counter") d.card = b.closest(".lane")?.querySelector("select")?.value || val("swap" + d.id);
  if (
    a === "resign" &&
    !confirm("Spieler für den Rest dieser Kampagne aus der Wertung nehmen?")
  )
    return;
  if (a === "give") d.card = val("give" + d.player);
  if (a === "place") d = { title: val("placeName"), loc: val("connect") };
  if (a === "quest") {
    d = { key: edit, loc: val("qloc") };
    for (let k of ["title", "kind", "limit", "tag", "need", "fixed", "cond", "color", "card", "rarity"])
      d[k] = val(k);
    for (let k of ["cost", "show", "take", "count", "phase", "coins", "hints", "price_hints", "price_coins", "near"])
      d[k] = +val(k);
  }
  if (a === "unquest" && !confirm("Diese Quest löschen?")) return;
  if (a === "import") {
    try {
      const f = $("file").files[0],
        txt = (await f.text()).trim();
      if (f.name.endsWith(".json")) d.rows = JSON.parse(txt);
      else {
        const [header, ...lines] = txt.split(/\r?\n/);
        d.rows = lines.map((line) => {
          const parts = line.split(";");
          let r = Object.fromEntries(
            header.split(";").map((k, i) => [k.trim(), parts[i].trim()]),
          );
          r.tags = r.tags.split("|");
          return r;
        });
      }
      if (!confirm(d.rows.length + " Exemplare in dieser Lobby verwenden?"))
        return;
      toast("Kartenbilder werden bei Scryfall gesucht …");
      await withImages(d.rows);
    } catch {
      return toast("Datei und Spalten prüfen.");
    }
  }
  await rpc(a, d);
});
if (room) rpc("state");
else startMenu();
let beat = 0;
setInterval(() => {
  // The whirl of time needs quicker news than a journey.
  if (room && !document.hidden && (++beat % 3 === 0 || (["Karussell", "Rennen"].includes(g?.stage) && beat % 2))) rpc("state", {}, true);
}, 600);
setInterval(timer, 1000);
if ("serviceWorker" in navigator && isSecureContext)
  navigator.serviceWorker.register("/sw.js");
