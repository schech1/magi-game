// Plays what music.js composes: one piece of music for the moment and short melodies for special cards.
const composer = window.Worker ? new Worker("/music.js") : null;
const scores = {}; // name: a promise while it is composed, then the finished sound
let playing = null; // { name, key, source, gain }
if (composer)
  composer.onmessage = ({ data }) => {
    const sound = audioContext.createBuffer(2, data.left.length, data.rate);
    sound.copyToChannel(data.left, 0);
    sound.copyToChannel(data.right, 1);
    scores[data.name].ready(sound);
  };
function score(name) {
  if (!scores[name]) {
    let ready;
    scores[name] = new Promise((ok) => (ready = ok));
    scores[name].ready = (sound) => ready((scores[name].sound = sound));
    composer.postMessage(name);
  }
  return scores[name];
}
// Browsers only allow sound after a touch, and phones take it away again after a call.
function awake() {
  if (!sound || !composer || !window.AudioContext) return false;
  audioContext ??= new AudioContext();
  return audioContext.state === "running";
}
for (const kind of ["pointerup", "keyup"])
  document.addEventListener(kind, () => {
    if (sound && !awake()) audioContext?.resume();
  });
function hush(seconds = 0.8) {
  if (!playing) return;
  const { source, gain } = playing;
  gain.gain.setTargetAtTime(0, audioContext.currentTime, seconds / 4);
  source.stop(audioContext.currentTime + seconds);
  playing = null;
}
// What belongs to this moment: the piece, how loud, and where in it everybody is. The clock of the server keeps the table together.
function moment() {
  if (!sound || document.hidden) return null;
  if (!g) return room ? null : { name: "title", loud: 0.3, key: "title" };
  if (g.stage === "Lobby") return { name: "title", loud: 0.3, key: "title", at: serverNow() };
  if (g.stage === "Karussell") return { name: "whirl", loud: 0.3, key: "whirl", at: serverNow() };
  if (g.stage === "Rennen" && g.race) {
    if (!g.race.go) return { name: "race", loud: 0.14, key: "bets", at: serverNow() };
    const t = raceTime(); // the music starts together with the chariots, so it carries the beat of the drum
    return t < 0 || t > (g.race.blast ? BANG : g.race.run) ? null : { name: "race", loud: 0.3, key: "race", at: t };
  }
  return null;
}
function conduct() {
  const now = moment();
  if (playing && playing.key !== now?.key) hush(now || !sound ? 0.3 : 0.8);
  if (sound && awake()) for (const name of ["reward", "foil", "grail", ...(g?.stage === "Rennen" ? ["race"] : [])]) score(name); // ready before they are needed
  if (!now || playing || !awake()) return;
  const music = score(now.name).sound;
  if (!music) return; // still being composed, the next round will find it
  const source = audioContext.createBufferSource(),
    gain = audioContext.createGain();
  source.buffer = music;
  source.loop = true;
  gain.gain.setValueAtTime(0, audioContext.currentTime);
  gain.gain.linearRampToValueAtTime(now.loud, audioContext.currentTime + (now.key === "race" ? 0.02 : 1.2));
  source.connect(gain).connect(audioContext.destination);
  source.start(0, (now.at || 0) % music.duration);
  playing = { ...now, source, gain };
}
async function cue(name, delay = 0) {
  if (!awake()) return;
  const music = await score(name),
    source = audioContext.createBufferSource(),
    gain = audioContext.createGain(),
    start = audioContext.currentTime + delay;
  source.buffer = music;
  gain.gain.value = 0.42;
  source.connect(gain).connect(audioContext.destination);
  source.start(start);
  if (playing) {
    // The music steps back for a moment.
    playing.gain.gain.setTargetAtTime(playing.loud * 0.25, start, 0.1);
    playing.gain.gain.setTargetAtTime(playing.loud, start + music.duration - 0.6, 0.4);
  }
}
// New cards can be heard at the whole table. Whoever listens knows more when the Sphinx asks. Returns whether a melody plays.
function herald(cards) {
  const grail = cards.some((c) => c?.name === "Sol Grail"),
    glitter = cards.some(isSpecial);
  if (grail) cue("grail");
  else if (glitter) cue("reward");
  if (cards.some((c) => c?.foil)) cue("foil", grail ? 3.6 : glitter ? 2.6 : 0);
  return grail || glitter;
}
// app.js defines g, so the music waits until every script has run.
document.addEventListener("DOMContentLoaded", () => setInterval(conduct, 100));
document.addEventListener("visibilitychange", conduct);
