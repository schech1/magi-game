// Handing real cards over: the game master and the player see the same picture and both confirm.
let handTo = "";
const loaded = new Set(); // pictures already seen are not lazy again, so nothing flickers after a tap
document.addEventListener("load", (ev) => ev.target.matches?.(".handcard img") && loaded.add(ev.target.getAttribute("src")), true);
const cardCount = (n) => n + (n === 1 ? " Karte" : " Karten");
// Printed trays in the order they stand on the table. A pocket reads "Rot 3 · ICE #123", or
// "Rot 2 G–M · ICE #123" when letter dividers split the compartment. See cards.plan.
const trays = ["Weiß", "Blau", "Schwarz", "Rot", "Grün", "Gold", "Grau"];
function slotOf(i) {
  const pocket = g.cards[i]?.pocket || "",
    [, tray, divider, part] = pocket.match(/^(\S+) ([L1-6])(?: ([A-Z]–[A-Z]))?(?= · |$)/) || [];
  if (!trays.includes(tray)) return { tray: "", name: "", rest: pocket || "Ohne Fach", rank: 99 };
  return { tray, name: `${tray} ${divider}`, part: part || "", rest: pocket.split(" · ").slice(1).join(" · "), rank: trays.indexOf(tray) * 10 + (+divider || 0) };
}
// Within a compartment the cards stand in alphabetical order.
const byPocket = (a, b) => {
  const x = slotOf(a),
    y = slotOf(b);
  return x.rank - y.rank || (x.tray ? 0 : x.rest.localeCompare(y.rest, "de", { numeric: true })) || (g.cards[a]?.name || a).localeCompare(g.cards[b]?.name || b, "de");
};
const slotTag = (i) => {
  const s = slotOf(i);
  return `${s.tray ? `<span class="traytag" data-tray="${s.tray}">${s.name}${s.part ? ` <i>${s.part}</i>` : ""}</span>` : ""}<small>${e(s.rest)}</small>`;
};
function tile(i, button, state = "", pocket = false) {
  const c = g.cards[i];
  const face = loaded.has(picture(i)) ? mini(i) : mini(i).replace("<img ", '<img loading="lazy" ');
  return `<div class="handcard ${state}">${face}<b>${e(c?.name || i)}</b>${pocket ? slotTag(i) : ""}${button}</div>`;
}
// What still has to change hands with one player.
function dealings(player, cards, sent) {
  return {
    in: Object.keys(g.returns || {}).filter((i) => g.returns[i].player === player),
    out: g.stage === "Ende" ? [] : cards.filter((i) => !sent.includes(i)),
  };
}
// Cards that still have to change hands before the decks are complete.
const undealt = () => entries(g.players).filter(([, t]) => !t.out).reduce((n, [id, t]) => n + dealings(id, t.cards, t.sent).out.length, 0) + Object.keys(g.returns || {}).length;
const confirmed = (way, i) => (way === "in" ? g.returns[i]?.ok : g.handing?.[i]) || [];
const words = {
  host: { in: "Erhalten", out: "Übergeben", other: "Spieler" },
  guest: { in: "Zurückgegeben", out: "Erhalten", other: "Spielleitung" },
};
function handover(way, side, player, ids) {
  const other = side === "host" ? "guest" : "host",
    word = words[side][way],
    partner = side === "host" ? g.players[player]?.name || words.host.other : words.guest.other,
    held = (i) => way === "out" && (side === "host" ? i in g.returns : g.held?.includes(i)),
    mine = (i) => confirmed(way, i).includes(side),
    theirs = (i) => confirmed(way, i).includes(other);
  const open = ids.filter((i) => !held(i) && !mine(i));
  const data = (cards, more) => ({ player, cards, way, side, ...more });
  // The order never depends on confirmations, so no other card slips under the finger.
  const tiles = [...ids]
    .sort(byPocket)
    .map((i) =>
      held(i)
        ? tile(i, `<small class="note">Noch bei ${e(side === "host" ? g.returns[i].name : "einem Mitspieler")}</small>`, "held", side === "host")
        : mine(i)
          ? tile(i, `<small class="note">Wartet auf ${e(partner)}</small>${btn("Rückgängig", "hand", data([i], { ok: false }), "quiet")}`, "waiting", side === "host")
          : tile(i, (theirs(i) ? `<small class="note">${e(partner)} hat bestätigt</small>` : "") + btn(word, "hand", data([i]), theirs(i) ? "primary" : ""), theirs(i) ? "called" : "", side === "host"),
    )
    .join("");
  return `<div class="handhead"><h3>${way === "in" ? "Zurück an die Spielleitung" : side === "host" ? "Ausgeben" : "Neue Karten"} · ${ids.length}</h3>${open.length > 1 ? btn(`Alle ${open.length} ${word.toLowerCase()}`, "hand", data(open, { all: true })) : ""}</div><div class="handcards">${tiles}</div>`;
}
// One walk along the trays for everybody: each card goes behind the player's number in the hand-out tray.
const picked = new Set(JSON.parse(sessionStorage.getItem("picked") || "[]"));
let tourOpen = false;
// The security policy forbids inline handlers; toggle does not bubble, so it is caught on the way down.
document.addEventListener("toggle", (ev) => ev.target.isConnected && ev.target.matches?.(".tour") && (tourOpen = ev.target.open), true);
const pickKey = (i, player) => [room, player, i].join(":");
function togglePick(key) {
  if (!picked.delete(key)) picked.add(key);
  sessionStorage.setItem("picked", JSON.stringify([...picked]));
}
function pickTour(jobs) {
  const list = jobs
    .flatMap(([id, , d], n) => d.out.filter((i) => !(i in g.returns) && !confirmed("out", i).includes("host")).map((i) => ({ i, id, n: n + 1 })))
    .sort((a, b) => byPocket(a.i, b.i) || a.n - b.n);
  if (!list.length) return "";
  const left = list.filter((x) => !picked.has(pickKey(x.i, x.id))).length;
  const rows = list
    .map(({ i, id, n }) => {
      const key = pickKey(i, id),
        on = picked.has(key);
      return `<button class="pick ${on ? "on" : ""}" aria-pressed="${on}" data-action="gather" data-body="${e(JSON.stringify({ key }))}">${slotTag(i)}<b>${e(g.cards[i]?.name || i)}</b><span class="dest">→ ${n} ${who(id)}</span></button>`;
    })
    .join("");
  return `<details class="tour" ${tourOpen ? "open" : ""}><summary>Sammelrunde · ${left ? `noch ${cardCount(left)}` : "alles gezogen"}</summary><p>Geh die Laden einmal von links nach rechts durch. Steck jede Karte in der Lade Ausgabe hinter die Nummer des Spielers und tippe sie hier ab.</p><div class="picks">${rows}</div></details>`;
}
// The game master deals with one player at a time, as at the table.
function hostDesk() {
  const jobs = entries(g.players).map(([id, t]) => [id, t, dealings(id, t.cards, t.sent)]);
  const lost = Object.keys(g.returns).filter((i) => !g.players[g.returns[i].player]);
  if (!g.players[handTo]) handTo = (jobs.find(([, t, d]) => d.in.length || d.out.length || (g.stage === "Ende" && t.cards.length)) || jobs[0])?.[0] || "";
  if (!handTo) return "";
  const [, t, d] = jobs.find(([id]) => id === handTo);
  const chips = jobs
    .map(([id, x, y], n) => {
      const text = [y.in.length && y.in.length + " zurück", y.out.length && y.out.length + " ausgeben", g.stage === "Ende" && x.cards.length && x.cards.length + " einfordern"].filter(Boolean).join(" · ");
      return `<button class="handchip ${id === handTo ? "on" : ""}" aria-pressed="${id === handTo}" data-action="handto" data-body="${e(JSON.stringify({ id }))}">${figure(id, true)}<span><b>${n + 1} · ${who(id)}</b><small>${text || "Alles erledigt"}</small></span></button>`;
    })
    .join("");
  const demand = t.cards.length
    ? `<div class="handcards">${[...t.cards].sort(byPocket).map((i) => tile(i, btn("Einfordern", "remove", { player: handTo, card: i }), "", true)).join("")}</div>`
    : "";
  const stuck = [...d.in.map((i) => ["in", i]), ...d.out.map((i) => ["out", i])].filter(([way, i]) => confirmed(way, i).includes("host"));
  const skip = (way) => {
    const cards = stuck.filter(([w]) => w === way).map(([, i]) => i);
    return cards.length ? btn(`${way === "in" ? "Rückgabe" : "Ausgabe"} von ${cardCount(cards.length)} abschließen`, "hand", { player: handTo, cards, way, side: "host", force: true }) : "";
  };
  return panel(
    "Kartenübergabe",
    `<p>Eine Übergabe gilt, sobald du und der Spieler sie bestätigt habt.</p>${pickTour(jobs)}<div class="handchips">${chips}</div>
 ${lost.length ? lost.map((i) => tile(i, btn("Erhalten", "hand", { player: g.returns[i].player, cards: [i], way: "in", side: "host", force: true }), "", true)).join("") : ""}
 ${d.in.length ? handover("in", "host", handTo, d.in) : ""}
 ${d.out.length ? handover("out", "host", handTo, d.out) : ""}
 ${d.in.length || d.out.length || (g.stage === "Ende" && demand) ? "" : `<p>Mit ${who(handTo)} ist alles erledigt.</p>`}
 ${stuck.length && handTo !== g.me ? fold("Spieler kann nicht bestätigen?", `<p>Schließt nur ab, was du schon bestätigt hast. Im Verlauf steht, dass ${who(handTo)} nicht bestätigt hat.</p><div class="row">${skip("in")}${skip("out")}</div>`) : ""}
 ${!demand ? "" : g.stage === "Ende" ? `<div class="handhead"><h3>Einfordern · ${t.cards.length}</h3>${t.cards.length > 1 ? btn(`Alle ${t.cards.length} einfordern`, "remove", { player: handTo, cards: t.cards }) : ""}</div>${demand}` : fold("Karten einfordern", `<p>Die Karte verschwindet sofort aus dem Inventar von ${who(handTo)}. War sie schon ausgegeben, bestätigt ihr danach beide die Rückgabe.</p>${demand}`)}`,
  );
}
// The player's side. During a journey only what the game master is waiting for.
function guestDesk() {
  const p = g.p;
  if (!p || offline) return "";
  const d = dealings(g.me, p.cards, p.sent);
  if (["Reise", "Rennen", "Karussell"].includes(g.stage)) d.out = d.out.filter((i) => confirmed("out", i).length);
  if (!d.in.length && !d.out.length) return "";
  return panel(
    "Kartenübergabe",
    `<p>Vergleiche das Bild mit der echten Karte und bestätige. Die Spielleitung bestätigt ebenfalls.</p>
 ${d.in.length ? handover("in", "guest", g.me, d.in) : ""}${d.out.length ? handover("out", "guest", g.me, d.out) : ""}`,
  );
}
// Tell a player what the game master just handed over or wants back.
function called(old, v) {
  if (!v.p || !old?.p || (v.admin && v.me === handTo)) return;
  const mine = (x) => Object.keys(x.returns || {}).filter((i) => x.returns[i].player === v.me);
  const given = (x) => x.p.cards.filter((i) => x.handing?.[i]?.includes("host"));
  const fresh = (f) => {
    const was = new Set(f(old));
    return f(v).filter((i) => !was.has(i));
  };
  const name = (ids) => (ids.length === 1 ? v.cards[ids[0]]?.name || "eine Karte" : cardCount(ids.length));
  const where = ["Reise", "Rennen", "Karussell", "Deckbau"].includes(v.stage) ? " Bestätige im Inventar." : " Bitte bestätigen.";
  const back = fresh(mine),
    out = fresh(given);
  if (back.length) toast(`Zurück an die Spielleitung: ${name(back)}.${where}`);
  else if (out.length) toast(`Die Spielleitung übergibt dir ${name(out)}.${where}`);
}
