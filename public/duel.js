// Duels in the arena: both sides name a stake here, the fight itself happens at the table with three real cards.
let dueling = { foe: "", wish: "", card: "", legendary: false };
const lustNames = { W: "weiße", U: "blaue", B: "schwarze", R: "rote", G: "grüne" };
// A wish is a colour, a thing (artifact or role), or both: "R|Günstige Kreatur".
const parts = (w) => {
  const all = w.split("|").filter(Boolean);
  return [all.find((x) => colors[x]) || "", all.find((x) => !colors[x]) || ""];
};
const wishOf = (c, t) => [c, t].filter(Boolean).join("|");
function oneOf(w) {
  const [c, t] = parts(w);
  if (t === "Artefakt") return c ? `ein ${lustNames[c]}s Artefakt` : "ein Artefakt";
  return `eine ${c ? lustNames[c] + " " : ""}Karte${t ? ` „${t}“` : ""}`;
}
const beats = [
  ["Hummer", "Echse"],
  ["Echse", "Tiger"],
  ["Tiger", "Hummer"],
];
function lustPicker(list) {
  const [c0, t0] = parts(dueling.wish);
  const chip = (x, on, wish, inner, cls = "") =>
    `<button type="button" class="lust ${cls} ${on ? "on" : ""}" ${colors[x] ? `style="--tone:${hue[x]}" aria-label="${lustNames[x]} Karte"` : ""} data-action="lust" data-body="${e(JSON.stringify({ part: x }))}" aria-pressed="${on}" ${on || list.includes(wish) ? "" : "disabled"}>${inner}</button>`;
  return `<p class="pickline">Was willst du? Farbe, Rolle oder beides.</p><div class="lusts">${["W", "U", "B", "R", "G"].map((c) => chip(c, c === c0, wishOf(c, t0), manaSymbol(c))).join("")}</div>
 <div class="lusts">${list.filter((w) => !w.includes("|") && !colors[w]).map((t) => chip(t, t === t0, wishOf(c0, t), e(t), "word")).join("")}</div>
 ${dueling.wish ? `<p class="deal">Du verlangst: <b>${e(oneOf(dueling.wish))}</b></p>` : ""}`;
}
function shinyPicker(mine) {
  return `<p class="pickline">Welche Glitzerkarte legst du in den Sand?</p><div class="hand small sacrifices">${mine.map((i) => riteTile("wager", dueling.card === i, i, { card: i })).join("")}</div>`;
}
// Who gets what, seen from this player.
function stakesOf(m) {
  const foe = m.pair.find((i) => i !== g.me),
    mine = m.stakes[g.me],
    theirs = m.stakes[foe];
  if (m.legendary) return `<div class="hand small packs"><div>${mini(mine)}<b>Dein Einsatz</b></div><div>${mini(theirs)}<b>Von ${who(foe)}</b></div></div>`;
  return `<p class="deal">Du gewinnst: <b>${e(oneOf(mine))}</b> von ${who(foe)}<br>Du verlierst: <b>${e(oneOf(theirs))}</b></p><p class="aside">Welche Karte es ist, entscheidet das Los.</p>`;
}
// My duels of this journey, the undecided ones first.
const myDuels = (v) => (v?.games || []).filter((x) => x.kind === "Arena" && x.round === v.round && !x.closed && x.stakes && x.pair.includes(v.me)).sort((a, b) => !!a.winner - !!b.winner);
function duelResult(m) {
  const won = m.winner === g.me,
    foe = who(m.pair.find((i) => i !== g.me));
  return `<p class="deal">${m.legendary ? "Legendäres Duell" : "Duell"} gegen ${foe}: <b>${won ? "gewonnen" : "verloren"}</b></p>${m.prize && g.cards[m.prize] ? `<div class="hand small">${mini(m.prize)}</div>` : ""}`;
}
function duelPage() {
  const { used, poor, mine, rivals, dares } = g.arena;
  const head = (small) => `${encounterArt("arena", "Zwei Duellantinnen im Sand der Arena von Estark", !!m || dares.length > 0 || Object.keys(rivals).length > 0)}<h3>Duell in der Arena</h3><small>${small}</small>`;
  const duels = myDuels(g),
    m = duels.find((x) => !x.winner),
    results = duels.filter((x) => x.winner).map(duelResult).join("");
  if (m) {
    const foe = m.pair.find((i) => i !== g.me);
    const told = m.proposal;
    return `${head(`${m.legendary ? "Legendär · " : ""}Du gegen ${who(foe)}`)}${stakesOf(m)}
 <p class="flavor">Legt beide verdeckt eine eurer drei Karten hin und deckt gleichzeitig auf. Wer zuerst zwei Runden gewinnt, siegt.</p>
 <ul class="beats">${beats.map(([a, b]) => `<li><b>${a}</b> schlägt ${b}</li>`).join("")}</ul>
 ${told ? `<p class="deal">${told[0] === g.me ? `Du meldest: ${who(told[1])} hat gewonnen. Jetzt muss ${who(foe)} bestätigen.` : `${who(foe)} meldet: ${who(told[1])} hat gewonnen. Stimmt das?`}</p>` : `<p class="pickline">Wer hat gewonnen?</p>`}
 <div class="commands">${m.pair.map((i) => btn(g.players[i].name, "result", { id: m.id, winner: i }, told && told[0] !== g.me && told[1] === i ? "primary" : "")).join("")}</div>`;
  }
  const asked = dares.find((t) => t.pair[1] === g.me),
    asking2 = dares.find((t) => t.pair[0] === g.me);
  if (asked) {
    const foe = asked.pair[0],
      legendary = asked.legendary,
      list = rivals[foe]?.wishes || [];
    if (!list.includes(dueling.wish)) dueling.wish = "";
    if (!mine.includes(dueling.card)) dueling.card = "";
    return `${head(`${who(foe)} fordert dich heraus`)}
 ${legendary ? `<p class="deal"><b>Legendäres Duell.</b> Auf dem Spiel steht:</p><div class="hand small">${mini(asked.stake)}</div>${shinyPicker(mine)}` : `<p class="deal">${who(foe)} will von dir: <b>${e(oneOf(asked.stake))}</b></p>${lustPicker(list)}`}
 <div class="commands">${primary("Annehmen", "reply", { id: asked.id, ...(legendary ? { card: dueling.card } : { wish: dueling.wish }) }, legendary ? !dueling.card : !dueling.wish)}${btn("Ablehnen", "reply", { id: asked.id, no: true })}</div>`;
  }
  if (asking2)
    return `${head(`Du forderst ${who(asking2.pair[1])}`)}${asking2.legendary ? `<div class="hand small">${mini(asking2.stake)}</div>` : `<p class="deal">Du willst: <b>${e(oneOf(asking2.stake))}</b></p>`}
 <p class="flavor">„Die Menge wartet. Dein Gegenüber überlegt noch, wie man würdevoll ablehnt.“</p><div class="commands">${btn("Zurückziehen", "reply", { id: asking2.id, no: true })}</div>`;
  const rule = "Pro Reise ein gewöhnliches und ein legendäres Duell";
  if (used[0] && used[1]) return `${head(rule)}<p class="flavor">„Für heute ist der Sand geharkt. Komm auf der nächsten Reise wieder.“</p>${results}`;
  const foes = entries(rivals);
  if (!foes.length)
    return `${head(rule)}<p class="flavor">„${poor ? "Du hast nichts zu verlieren. Das klingt mutiger, als es ist." : results ? "Niemand mehr da, der sich traut. Man nennt es Ruf." : "Niemand da, der dich fürchten könnte. Bring jemanden mit."}“</p>
 ${results || `<p class="deal">Ihr nennt beide, was ihr wollt: eine Farbe, eine Rolle oder beides. Wer gewinnt, bekommt so eine Karte.</p>`}`;
  if (!rivals[dueling.foe]) dueling.foe = foes.length === 1 ? foes[0][0] : "";
  const foe = rivals[dueling.foe];
  if (foe && !foe.shiny) dueling.legendary = false;
  if (foe && !foe.wishes.length) dueling.legendary = true;
  if (!foe?.wishes.includes(dueling.wish)) dueling.wish = "";
  if (!mine.includes(dueling.card)) dueling.card = "";
  return `${head(rule)}
 ${foes.length > 1 ? `<p class="pickline">Wen forderst du?</p><div class="row">${foes.map(([i]) => btn(g.players[i].name, "foe", { player: i }, i === dueling.foe ? "primary" : "")).join("")}</div>` : `<p class="deal">Dein Gegenüber: <b>${who(foes[0][0])}</b></p>`}
 ${foe ? `<div class="row">${btn("Gewöhnlich", "legendary", { on: false }, dueling.legendary ? "" : "primary", !foe.wishes.length)}${btn("Legendär", "legendary", { on: true }, dueling.legendary ? "primary" : "", !foe.shiny)}</div>
 ${dueling.legendary ? `<p class="deal">Beide setzen eine Glitzerkarte. Wer gewinnt, nimmt beide mit.</p>${shinyPicker(mine)}` : lustPicker(foe.wishes)}
 <div class="commands">${primary("Herausfordern", "arena", { player: dueling.foe, ...(dueling.legendary ? { card: dueling.card } : { wish: dueling.wish }) }, dueling.legendary ? !dueling.card : !dueling.wish)}</div>` : ""}${results}`;
}
function duelAction(a, d) {
  if (a === "foe") dueling = { ...dueling, foe: d.player, wish: "" };
  else if (a === "lust") {
    const [c, t] = parts(dueling.wish),
      x = d.part;
    dueling.wish = colors[x] ? wishOf(c === x ? "" : x, t) : wishOf(c, t === x ? "" : x);
  }
  else if (a === "wager") dueling.card = dueling.card === d.card ? "" : d.card;
  else if (a === "legendary") dueling.legendary = d.on;
  else return false;
  render();
  return true;
}
// Something in the arena waits for this player: a challenge, a running duel, a result just in.
const duelCalls = (v) => {
  return v?.arena ? [v.arena.dares.map((t) => t.id).join(), ...myDuels(v).map((m) => [m.id, m.proposal, m.winner].join())].filter(Boolean).join("|") : "";
};
