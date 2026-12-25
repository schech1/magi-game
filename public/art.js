// Tiny original indexed sprites. One character maps to a single pixel.
const pixels = {
  // How often a quest can be done, see typeline in scene.js.
  often: ["..yy...yy..", ".y..y.y..y.", "y....y....y", ".y..y.y..y.", "..yy...yy.."],
  daily: ["....y....", ".y..y..y.", "...yyy...", "..yyyyy..", "y.yyyyy.y", ".........", "ggggggggg"],
  once: [".yy.", "yyy.", ".yy.", ".yy.", ".yy.", "yyyy"],
  ap: [
    ".....yy.",
    "....ywy.",
    "...ywy..",
    "..ywy...",
    ".ywyyyy.",
    "yyyygy..",
    "...gy...",
    "..gy....",
    ".gy.....",
    ".y......",
  ],
  gold: [
    "..yyyy..",
    ".ywgyyg.",
    "ywygggyg",
    "ywgaygyg",
    "yygaygyg",
    "gyggggyA",
    ".gyyyyA.",
    "..gAAA..",
  ],
  clue: [
    "..yyyy...",
    "..wggy...",
    ".gyyyyA..",
    ".gywwyA..",
    ".gywwyA..",
    ".ggyygA..",
    "..gAgA...",
    "...gg....",
    "...gg....",
  ],
  cards: [
    "...yyyyy.",
    "..yaaaay.",
    "yyyabbay.",
    "ybyabbay.",
    "ybyabbay.",
    "ybyyyyyy.",
    "ybbby....",
    "yyyyy....",
  ],
  menu: [
    "yyyyyyyy",
    "gggggggg",
    "........",
    "yyyyyyyy",
    "gggggggg",
    "........",
    "yyyyyyyy",
    "gggggggg",
  ],
  cursor: [
    "y..........",
    "yy.........",
    "ywy........",
    "ywwy.......",
    "ywwyy......",
    "ywwwwy.....",
    "ywwyyy.....",
    "ywyy.......",
    "yyy........",
    "yy.........",
    "y..........",
  ],
  gem: [
    "...k...",
    "..kyk..",
    ".kywrk.",
    "kywfrbk",
    ".kfrbk.",
    "..kbk..",
    "...k...",
  ],
  // Distinct silhouettes keep the five stones readable even without colour.
  manaW: [
    ".......r.......",
    ".......w.......",
    "..r...rwr...r..",
    "...wr..r..rw...",
    "...rr.rrr.rr...",
    ".....rwwwr.....",
    "..r.rwwwwwr.r..",
    "rwwrrwwwyrrrwwr",
    "..r.rwwyrrr.r..",
    ".....rrrrr.....",
    "...rr.rrr.rr...",
    "...rr..r..rr...",
    "..r...ryr...r..",
    ".......r.......",
    ".......r.......",
  ],
  manaU: [
    ".......r.......",
    ".......wr......",
    "......rwr......",
    "......rwrr.....",
    ".....rrwrr.....",
    "....rrwrrrr....",
    "....rwrrrrr....",
    "...rwrrrrrrr...",
    "...rwrrrrrrt...",
    "...rwrrrrrrt...",
    "...rwwrrrrtt...",
    "....rrrrrtt....",
    ".....rrrtt.....",
    "......ttt......",
    "...............",
  ],
  manaB: [
    "...............",
    ".....rrrrr.....",
    "...rrwwrrrrr...",
    "..rrwrrrrrrrt..",
    "..rwrrrrrrrrt..",
    "..rrrrrrrrrrt..",
    "..rrkkkrrkkkr..",
    "..rkkkkrrkkkt..",
    "..rrkkrrrrkrt..",
    "...rrrrkrrrt...",
    "....rrkkkrr....",
    "....rrrrrrr....",
    "....rr.r.rr....",
    ".....t.t.t.....",
    "...............",
  ],
  manaR: [
    "........r......",
    ".......rr......",
    "......rrr......",
    ".....rrrt..r...",
    ".....rrrt.rr...",
    "....rrfrr.rr...",
    "..r.rrffrrrrr..",
    "..rrrrffrrrrr..",
    "..rrrffwffrrt..",
    "..rrffwwwfrrt..",
    "..trffwywffrt..",
    "...trfwywfrt...",
    "....trfyfrt....",
    ".....trfrt.....",
    ".......t.......",
  ],
  manaG: [
    ".......r.......",
    ".....rrwr......",
    "....rrwrrr.....",
    "...rrrrrrrrr...",
    "..rwrtrrrrwrr..",
    ".rrrtrrrrrrrrr.",
    ".rrr.rrtrr.rrt.",
    "..rtr.rt.rrrt..",
    "...t.rrtrr.t...",
    "......rrr......",
    "......rrt......",
    "......rrt......",
    ".....rrrrt.....",
    "...rrr.r.rrt...",
    "...............",
  ],
  merchant: [
    ".....kkkkkkkkk.......",
    "....kwwwwwyyymk......",
    "...kwwymywwyyymk.....",
    "..kwwymwwywwyymk..kk.",
    "..kwyymwwwyyymmk.kgk.",
    ".kwwymwwwyylmmMk.ksk.",
    ".kwwymwywwwmmmMkkrrtk",
    ".kyyyygggggggggkkrgtk",
    ".kgAaaggaagaaaaAkrtkk",
    ".kgaaAAaaAgAgAAAkbbk.",
    ".kAAkkkkAAAAkkkAkkbk.",
    ".kkkyggyk.kgyggkkakak",
    "...kgkkgk.kgkkgk.kkkk",
    "...kgyggk.kggygk.....",
    "....kkkk...kkkk......",
  ],
  norin: [
    ".......kkkkk..",
    "....kkkrhrtk..",
    "...krrhrrttk..",
    "..krhrrrttttk.",
    "..krrrknnnnnk.",
    "..krtknsssssSk",
    "..krtkswkswkSk",
    "..kttknsssssSk",
    "...krtnnkkknk.",
    "..krrrygnnnk..",
    ".krhrrggtrrkk.",
    "krrtkrrttkrssk",
    "ktrtkAAygkkkk.",
    "kttkrrrtttk...",
    "ktkAAkkAAAk...",
    "kkkak..kAAak..",
    "..kk....kkkk..",
  ],
  ship: [
    ".............k.........",
    ".........k...krrrk.....",
    "........kwk..kkk.......",
    ".......kwwk.kyk........",
    "......kwwmkkyyk........",
    ".....kwwwMkkyygk.......",
    "....kwwwwMkkyyygk......",
    "...kwwwmmMkkyyyggk.....",
    "..kmmMMMMMkkggggggk..ky",
    "..kkkkkkkkakkkkkkkk.kyg",
    "kygk..kAkkagykaak.kgygk",
    "kgAyyyyggggggyyyygyygk.",
    ".kagAAacAacAacAacAgak..",
    "..kAagggagggaggggAak...",
    "...kkAAaaaAaaaaaAkk....",
    "....kkkkkkkkkkkkk......",
    "......cc......cc.......",
  ],
  seal: [
    "..kkkk..",
    ".kyyyyk.",
    "kyggggyk",
    "kygwwgyk",
    "kygwwgyk",
    "kyggggyk",
    ".kyyyyk.",
    "..kkkk..",
  ],
  sword: [
    "...........ww",
    "..........wgw",
    ".........wgw.",
    "........wgw..",
    ".......wgw...",
    "..y...wgw....",
    "..yg.wgw.....",
    "...ygyw......",
    "...gayg......",
    "..ga..yy.....",
    ".ga..........",
    "yg...........",
  ],
  pick: [
    "...kkkkkk....",
    ".kkmmmmmmkk..",
    "kmmMkkkkmMmk.",
    "kMk....kkaMmk",
    "k......kaakMk",
    "......kaak.kk",
    ".....kaak...k",
    "....kaak.....",
    "...kaak......",
    "..kaak.......",
    ".kaak........",
    ".kkk.........",
  ],
};
// More colours for the figures in cast.js.
const tints = {};
const shade = (hex, f) =>
  "#" + [1, 3, 5].map((i) => Math.round(parseInt(hex.slice(i, i + 2), 16) * f).toString(16).padStart(2, "0")).join("");
function sprite(kind, tone, style = "") {
  const rows = pixels[kind];
  const palette = {
    ...tints,
    h: "#fff2cc",
    t: shade(tone || "#c44339", 0.53),
    k: "#100f1c",
    a: "#9f6339",
    A: "#784323",
    w: "#fffbd7",
    g: "#cb9139",
    y: "#ffe589",
    f: "#ff9962",
    r: tone || "#c44339",
    b: "#52203a",
  };
  const paths = {};
  rows.forEach((s, y) =>
    [...s].forEach((ch, x) => {
      if (ch !== ".")
        paths[ch] = (paths[ch] || "") + "M" + x + " " + y + "h1v1h-1z";
    }),
  );
  return (
    '<svg aria-hidden="true" class="pixel ' +
    kind +
    '" ' +
    style +
    ' viewBox="0 0 ' +
    rows[0].length +
    " " +
    rows.length +
    '" shape-rendering="crispEdges">' +
    Object.entries(paths)
      .map(([ch, d]) => '<path fill="' + palette[ch] + '" d="' + d + '"/>')
      .join("") +
    "</svg>"
  );
}
let audioContext;
let sound = localStorage.getItem("nebelklang") === "on";
function chime(kind) {
  if (!sound || !window.AudioContext) return;
  audioContext ??= new AudioContext();
  if (audioContext.state === "suspended") audioContext.resume();
  const melody = {
    take: [392, 523, 659],
    pick: [523, 659, 784, 1047],
    reveal: [659, 784],
    trade: [440, 554, 659],
    coin: [988, 1319],
    spark: [740, 1110],
    page: [587, 698],
    ask: [330, 392],
    shrine: [523, 587, 698, 880, 1047],
    market: [147, 139, 98],
    plop: [220, 147],
    brew: [196, 247, 294, 370, 494],
    fail: [165, 117],
    shoot: [196, 98],
    hit: [659, 880],
    miss: [131],
    drum: [110, 73],
    beat: [147],
    boom: [98, 73, 55, 41],
    runes: [392, 587, 784],
    runeW: [784],
    runeU: [659],
    runeG: [523],
    runeR: [440],
    runeB: [330],
    join: [261, 392, 523],
    next: [293, 440, 587],
    move: [196, 293],
    dig: [98],
    recall: [523, 784, 1047, 1568],
    peace: [392, 494, 587, 784],
    create: [196, 247, 293, 392],
  }[kind] || [392];
  melody.forEach((frequency, i) => {
    const start = audioContext.currentTime + i * 0.09;
    const oscillator = audioContext.createOscillator(),
      gain = audioContext.createGain();
    oscillator.type = "triangle";
    oscillator.frequency.value = frequency;
    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(0.085, start + 0.01);
    gain.gain.exponentialRampToValueAtTime(
      0.0001,
      start + (melody.length > 1 ? 0.46 : 0.13),
    );
    oscillator.connect(gain);
    gain.connect(audioContext.destination);
    oscillator.start(start);
    oscillator.stop(start + 0.5);
  });
}
function fireflies() {
  const sky = document.getElementById("sky");
  for (let i = 0; i < 27; i++) {
    const star = document.createElement("i");
    star.style.cssText =
      "left:" +
      Math.random() * 98 +
      "%;bottom:" +
      Math.random() * 48 +
      "%;animation-delay:-" +
      Math.random() * 12 +
      "s;animation-duration:" +
      (6 + Math.random() * 8) +
      "s";
    sky.appendChild(star);
  }
}
