{
// --- What the game knows. The words come from Passport.asset and Dutch.txt; words that are new have a * in the README ---
const STOPS = [
  { id: "earth", art: "sputnik1", stamp: "earth", angle: 7, planet: ["Earth", "Aarde"], name: ["Sputnik 1", "Spoetnik 1"], answer: ["Beep, beep!", "Piep, piep!"], learned: [["The space station", "circles Earth", "16 times a day."], ["Het ruimtestation", "gaat elke dag 16", "keer om de aarde."]], photo: "earth-1", photoName: ["First in space", "De allereerste"] },
  { id: "mars", art: "curiosity", stamp: "mars", angle: 4, planet: ["Mars", "Mars"], name: ["Curiosity", "Curiosity"], answer: ["I'm still driving!", "Ik rij nog steeds!"], learned: [["Round pebbles", "show that a river", "flowed on Mars."], ["Ronde kiezels: op", "Mars stroomde ooit", "een rivier."]], photo: "mars-1", photoName: ["A river on Mars", "Rivier op Mars"] },
  { id: "venus", art: "venera13", stamp: "venus", angle: -8, planet: ["Venus", "Venus"], name: ["Venera 13", "Venera 13"], answer: ["We landed here!", "Wij landden hier!"], learned: [["Thick air makes", "Venus the hottest", "planet."], ["Door dikke lucht is", "Venus de heetste", "planeet."]] },
  { id: "mercury", art: "mariner10", stamp: "mercury", angle: 6, planet: ["Mercury", "Mercurius"], name: ["Mariner 10", "Mariner 10"], answer: ["I saw two planets!", "Ik zag er twee!"], learned: [["430 °C by day,", "−180 °C at night."], ["Overdag 430 °C,", "’s nachts −180 °C."]] },
  { id: "jupiter", art: "juno", stamp: "jupiter", angle: -3, planet: ["Jupiter", "Jupiter"], name: ["Juno", "Juno"], answer: ["People still beep!", "Ze piepen nog!"], learned: [["Juno photographs", "strip by strip", "while it turns."], ["Juno draait en", "maakt een foto,", "strook voor strook."]] },
  { id: "saturn", art: "cassini", stamp: "saturn", angle: 7, size: 1.32, planet: ["Saturn", "Saturnus"], name: ["Cassini", "Cassini"], answer: ["We came together!", "Wij kwamen samen!"], learned: [["The rings are ice", "that slowly rains", "on the planet."], ["De ringen zijn ijs,", "dat heel langzaam", "omlaag regent."]] },
  { id: "uranus", art: "voyager2", stamp: "far", angle: -6, size: 1.32, planet: ["Uranus", "Uranus"], name: ["Voyager 2", "Voyager 2"], answer: ["Ask me at Neptune!", "Pas bij Neptunus!"], learned: [["It is so dark here", "that one photo", "takes a long time."], ["Het is hier zo", "donker dat een foto", "heel lang duurt."]] },
  { id: "neptune", art: "voyager2", stamp: "far", angle: -6, planet: ["Neptune", "Neptunus"], name: ["Voyager 2", "Voyager 2"], answer: ["I'm still going!", "Nog onderweg!"] },
];
STOPS[7].learned = STOPS[6].learned;
const PLACES = [["Base camp", "Basiskamp", 0, 0, 2], ["Curiosity", "Curiosity", 62, -26, 1], ["Old rocks", "Oude rotsen", 50, 17, 0], ["High rock", "Hoge rots", -58, -27, 0], ["Dust devil", "Stofhoos", -10, -34, 0], ["Shiny rock", "Glimsteen", -88, 8, 0], ["Parachute", "Parachute", 86, 3, 0], ["Downstream", "Verderop", -44, 24, 0]];
const SAY = {
  question: [["Did anybody", "come after me?"], ["Kwam er na mij", "nog iemand?"]], who: ["Who lives there?", "Wie woont daar?"], home: ["Tell Sputnik!", "Zeg het Spoetnik!"], story: ["Our story", "Ons verhaal"],
  learn: ["Learn more", "Meer weten"], learnTwo: [["Learn", "more"], ["Meer", "weten"]], fresh: ["New", "Nieuw"], stamp: [["Your stamp", "goes here"], ["Hier je", "stempel"]],
  space: ["IN SPACE", "IN DE RUIMTE"], mars: ["ON MARS", "OP MARS"], ahead: ["Look to your right and point at it.", "Kijk naar rechts en wijs ernaar."], next: ["Next: ", "Nu: "],
  keys: [["Continue", "Move Sun", "Settings", "To the kiosk"], ["Verder", "Verzet de zon", "Instellingen", "Naar de kiosk"]], toSpace: ["To space", "Naar de ruimte"],
  done: ["Done", "Klaar"], back: ["Back", "Terug"], forward: ["Next", "Verder"], of: ["of", "van"],
  gift: ["This photo goes with it. There's a story behind it!", "Deze foto hoort erbij. Er zit een verhaal achter!"],
  ask: ["Press it, and I'll show you more.", "Druk erop, dan laat ik je meer zien."],
  every: ["Every planet has one. Press Done when you've seen enough.", "Elke planeet heeft er een. Genoeg gezien? Druk op Klaar."],
  keep: ["It stays right here, in your passport.", "Hij blijft hier zitten, in je paspoort."],
};
const EARTH_SLIDES = [{ en: ["The first one up there", ["On <b>4 October 1957</b> a rocket brought <b>Sputnik 1</b> into space. It was a metal ball with four antennas, 58 centimetres wide. Before that day, nothing made by people had ever flown around the Earth.", "It went around once every 96 minutes, and it could do only one thing: beep. Radio amateurs all over the world listened to it."], "The launch in our game."],
  nl: ["De eerste daarboven", ["Op <b>4 oktober 1957</b> bracht een raket <b>Spoetnik 1</b> naar de ruimte. Het was een metalen bal met vier antennes, 58 centimeter breed. Nog nooit had iets van mensen om de aarde gevlogen.", "Hij deed 96 minuten over een rondje, en hij kon maar één ding: piepen. Radioamateurs over de hele wereld luisterden mee."], "De lancering in ons spel."] }];
const FLOW = [["The stamp", "Back in space the passport opens on Earth. Only the paper side: the keys stay folded away."], ["The photo", "Wubbo clips a photo on the page, next to the new stamp."], ["Press it", "He asks you to press it. If nobody does, he does it himself after 8 seconds."], ["The screen", "It rolls down with the first slide. \"Done\" works at once."], ["It stays here", "He shows where to find it again. Then the keys fold out."]];

// --- What the person looking at this chose ---
const state = { version: "new", page: "story", done: 3, language: 0, step: -1, lesson: null, slide: 0, opened: new Set() };
const $ = id => document.getElementById(id), world = $("world"), art = name => `art/${name}.webp`;
const t = words => words[state.language], img = (name, style = "", kind = "") => `<img src="${art(name)}" alt="" class="${kind}" style="${style}">`;
const at = (x, y, more = "") => `left:${x}px;top:${y}px;${more}`;
const words = (text, x, y, size, more = "") => `<span class="abs" style="${at(x, y)}font-size:${size}px;white-space:nowrap;${more}">${text}</span>`;
const isNew = () => state.version === "new";
let timers = [], isPlaying = false, isMoving = false;

// --- The journey, new: a board game ---
const X = [37, 97, 158, 216], ROWS = [42, 101], GAP = 13.5;
const spot = i => i < 4 ? [X[i], ROWS[0]] : [X[7 - i], ROWS[1]];

function route() {
  const parts = STOPS.slice(1).map((_, i) => {
    const [ax, ay] = spot(i), [bx, by] = spot(i + 1);
    const line = ay !== by ? `M${ax + GAP} ${ay} C${ax + 37} ${ay + 4} ${ax + 37} ${by - 4} ${bx + GAP} ${by}` : ay === ROWS[0] ? `M${ax + GAP} ${ay} Q${(ax + bx) / 2} ${ay - 7} ${bx - GAP} ${by}` : `M${ax - GAP} ${ay} Q${(ax + bx) / 2} ${ay - 7} ${bx + GAP} ${by}`;
    return [line, i + 1 <= state.done];
  });
  if (state.done === 8)
    parts.push([`M${X[0] - GAP} ${ROWS[1]} C0 ${ROWS[1] - 4} 0 ${ROWS[0] + 4} ${X[0] - GAP} ${ROWS[0]}`, true]);
  return `<svg class="route" viewBox="0 0 256 156" aria-hidden="true">${parts.map(([d, been]) => `<path d="${d}" fill="none" stroke="${been ? "#9c2418" : "#8b7552"}" stroke-width="1.3" stroke-linecap="round" stroke-dasharray="0 3.4"/>`).join("")}</svg>`;
}

/** As even as possible. Short words stay on one line. In the corner with the arrow, the second line is the short one. */
function twoLines(text, isAtArrow) {
  if (text.length < 12) return text;
  const spaces = [...text].flatMap((c, i) => c === " " ? [i] : []), longest = i => Math.max(i, text.length - i);
  const best = spaces.reduce((a, b) => (isAtArrow ? b > a : longest(b) < longest(a)) ? b : a);
  return text.slice(0, best) + "<br>" + text.slice(best + 1);
}

function stop(s, i) {
  const [x, y] = spot(i), place = at(x - 29, y - 10.5);
  const pencil = img("pencil", "", "pencil");
  if (i >= state.done) {
    const next = i === state.done;
    return `<div class="stop abs ${next ? "next" : "later"}" style="${place}"><span class="pic">${img(s.id + (next ? "-next" : "-later"))}${next ? pencil : ""}</span><b>${t(s.planet)}</b>${next ? `<i>${twoLines(t(SAY.who))}</i>` : ""}</div>`;
  }
  const isHome = i === 0 && state.done === 8;
  const badge = state.opened.has(s.id) ? "" : `<span class="badge"><u style="background-image:${s.photo ? `url(${art(s.photo)})` : "none"};background-color:#b98f63"></u></span>`;
  const ink = isHome ? "" : img(s.id + "-ink", `left:-9.5px;top:12px;width:8.4px;height:8.4px;`);
  return `<button type="button" class="stop" data-go="${s.id}" style="${place}"><span class="pic"><span class="pic face">${img(s.art)}</span>${isHome ? pencil : ""}${ink}${badge}</span><b>${t(s.name)}</b><i>${twoLines(t(isHome ? SAY.home : s.answer), i === 4)}</i></button>`;
}

const storyWide = () => img("asker", at(32, 7, "width:19px;height:19px")) + `<span class="abs title" style="${at(56, 11)}font-size:12.4px">${t(SAY.question).join(" ")}</span>` + route() + STOPS.map(stop).join("");

// --- A trip, new ---
function photo(s) {
  const name = s.photo ? t(s.photoName) : t(s.planet);
  const picture = s.photo ? `<img src="${art(s.photo)}" alt="" style="object-position:50% ${s.id === "earth" ? 32 : 72}%">` : `<span style="display:grid;place-items:center;margin:0;width:74px;height:54px;background:#d9b98a;position:relative">${img(s.id + "-next", "width:38px;height:38px")}</span>`;
  return `<button type="button" class="photo" id="photo" data-lesson="${s.id}" aria-label="${t(SAY.learn)}: ${name}">
    <span class="print">${picture}<span>${name}</span></span>${img("clip", "", "clip")}
    ${state.opened.has(s.id) || state.step >= 0 ? "" : `<span class="new">${t(SAY.fresh)}</span>`}
    <span class="board">${img("label")}<span>${t(SAY.learn)}</span></span>${img("pencil-teal", "", "ring")}</button>`;
}

const tripWide = s => `<span class="abs title" style="${at(0, 14)}width:128px;text-align:center;font-size:16.4px">${t(s.planet).toUpperCase()}</span>
  <div class="wait" id="wait" ${state.step === 0 ? "" : "hidden"} style="${at(40, 41, "width:48px;height:48px")}"><span>${t(SAY.stamp).join("<br>")}</span></div>
  ${img("stamp-" + s.stamp, at(37, 38, `width:54px;height:54px;rotate:${s.angle}deg`), "stamp")}
  <div class="abs" id="learned" style="${at(6, 101)}width:116px;text-align:center;font-size:9.6px;line-height:11.8px;transition:opacity .6s">${t(s.learned).join("<br>")}</div>
  ${photo(s)}`;

// --- The map, new ---
function mapWide() {
  const middle = [128, 58];
  const places = PLACES.map(([en, nl, x, y, kind]) => {
    const px = middle[0] + x, py = middle[1] + y, name = state.language ? nl : en;
    const dot = kind === 2 ? img("pin", at(px - 5.2, py - 10, "width:10.4px")) : `<span class="abs" style="${at(px - 2.9, py - 2.9)}width:5.8px;height:5.8px;border-radius:50%;border:.9px solid ${kind ? "#9c2418" : "#7d6a4c"};background:#efd9ab"></span>`;
    return dot + `<span class="abs" style="${at(px - 40, py + (kind === 2 ? 1.5 : 4))}width:80px;text-align:center;font-size:8.6px;font-weight:${kind ? 700 : 500};color:${["#6b5836", "#9c2418", "#1d2a29"][kind]}">${name}</span>`;
  }).join("");
  const circles = [[24, 24], [62, 40]].map(([a, b]) => `<ellipse cx="114" cy="44" rx="${a}" ry="${b}" fill="none" stroke="#a58d62" stroke-width=".5"/>`).join("");
  return `<div class="abs" style="${at(14, 14)}width:228px;height:92px;border:.5px solid #7d5a37;overflow:hidden">${img("hills", "inset:0;width:228px;height:172px;opacity:.36")}<svg viewBox="0 0 228 92" class="route">${circles}</svg></div>${places}
    <div class="abs" style="${at(14, 106)}width:228px;height:25px;border:.5px solid #7d5a37"></div>
    <span class="abs" style="${at(19, 110.5)}width:16px;height:16px;border:.7px solid #1d2a29;border-radius:50%">${img("map-arrow", "left:2px;top:2px;width:10.8px;rotate:62deg")}</span>
    ${words(t(SAY.next) + "Curiosity", 41, 108.4, 9.2, "font-weight:700;color:#9c2418")}${words(t(SAY.ahead), 41, 119, 8.4)}`;
}

// --- The pages as they are now, with the measures of StoryPage.cs and passport.uss ---
function storyNow() {
  const friends = STOPS.slice(1), left = 136.9 - 40.2, done = state.done - 1, isOver = state.done === 8;
  const rows = isOver ? [...friends.slice(0, 5).map(s => [s, "past"]), [friends[6], "last"], [STOPS[0], "next"]] : friends.map((s, i) => [s, i === done - 1 ? "last" : i < done ? "past" : i === done ? "next" : "later"]);
  const large = rows.filter(r => r[1] === "last" || r[1] === "next").length, small = Math.min(11.5, (left - large * 19.6) / Math.max(1, rows.length - large));
  let y = 40.2;
  return img("asker", at(6, 11, "width:23px;height:23px")) + t(SAY.question).map((line, i) => `<span class="abs title" style="${at(31.5, 14.6 + i * 10.4)}font-size:10.6px">${line}</span>`).join("") + rows.map(([s, kind]) => {
    const high = kind === "last" || kind === "next" ? 19.6 : small, m = y + high / 2 - 2;
    y += high;
    const r = kind === "last" ? 8.2 : 5.2, planetInk = img(s.id + "-ink", at(100.3, (kind === "last" ? m - 4.6 : m) - 4.2, "width:8.4px;height:8.4px"));
    const face = `<span class="abs" style="${at(16.5 - r, m - r)}width:${r * 2}px;height:${r * 2}px;border:.45px solid #1d2a29;border-radius:50%;background:#f8e9c7">${img(s.art, "inset:0;width:100%;height:100%")}</span>`;
    if (kind === "past") return face + words(t(s.name), 30, m - 5.4, 8.8, "font-weight:700") + planetInk;
    if (kind === "last") return face + words(t(s.name), 30, m - 10.4, 9.6, "font-weight:700") + words(t(s.answer), 30, m + .3, 8.6) + planetInk;
    if (kind === "next") return img(s.id + "-next", at(11.2, m - 5.3, "width:10.6px;height:10.6px")) + img("pencil", at(6.5, m - 8.6, "width:20px;height:18px")) + words(t(s.planet), 30, m - 10.4, 9.6, "font-weight:700;color:#9c2418") + words(t(isOver ? SAY.home : SAY.who), 30, m + .3, 8.6, "color:#9c2418");
    return img(s.id + "-later", at(12, m - 4.5, "width:9px;height:9px")) + words(t(s.planet), 30, m - 5.2, 8.8, "color:#625035");
  }).join("");
}

const tripNow = s => `<span class="abs" style="${at(5, 17)}width:106px;height:114px;border:.5px solid #7d5a37"></span><span class="abs title" style="${at(0, 16.5)}width:116px;text-align:center;font-size:16px">${t(s.planet).toUpperCase()}</span>
  ${img("stamp-" + s.stamp, at(31, 36, `width:54px;height:54px;rotate:${s.angle}deg`))}
  ${s.id === "mars" ? img("pencil-teal", at(24, 30, "width:68px;height:64px")) + t(SAY.learnTwo).map((line, i) => words(line, 81, 77 + i * 8.4, 8.4, "width:26px;text-align:right;font-weight:700;color:#17636a")).join("") + `<button type="button" data-lesson="mars" aria-label="${t(SAY.learn)}" style="${at(28, 32, "width:80px;height:62px")}"></button>` : ""}
  <div class="abs" style="${at(0, 94)}width:116px;text-align:center;font-size:10.6px;line-height:11.6px">${t(s.learned).join("<br>")}</div>`;

const mapNow = () => {
  const spots = [["Curiosity", "Curiosity", 71, 38, 1], ["Old rocks", "Oude rotsen", 73, 66, 0], ["High rock", "Hoge rots", 32, 45, 0], ["Shiny rock", "Glimsteen", 34, 78, 0]];
  return `<div class="abs" style="${at(5, 17)}width:106px;height:85px;border:.5px solid #7d5a37;overflow:hidden">${img("hills", "inset:0;width:106px;height:85px;opacity:.36")}</div>${img("pin", at(52, 46, "width:12px"))}${words(state.language ? "Basiskamp" : "Base camp", 36, 59, 9, "font-weight:700")}
  ${spots.map(([en, nl, x, y, next]) => `<span class="abs" style="${at(x - 3.4, y - 3.4)}width:6.8px;height:6.8px;border-radius:50%;border:.9px solid ${next ? "#9c2418" : "#7d6a4c"};background:#efd9ab"></span>` + words(state.language ? nl : en, x - 24, y + 4, 9, `width:48px;text-align:center;color:${next ? "#9c2418;font-weight:700" : "#6b5836"}`)).join("")}
  <div class="abs" style="${at(5, 101.5)}width:106px;height:29.5px;border:.5px solid #7d5a37"></div><span class="abs" style="${at(8, 106)}width:20px;height:20px;border:.7px solid #1d2a29;border-radius:50%">${img("map-arrow", "left:2.4px;top:2.4px;width:14px;rotate:62deg")}</span>
  ${words(t(SAY.next) + "Curiosity", 31, 102.4, 9.6, "font-weight:700;color:#9c2418")}${(state.language ? ["Kijk naar rechts", "en wijs ernaar."] : ["Look to your right", "and point at it."]).map((l, i) => words(l, 31, 112 + i * 8.8, 8.6)).join("")}`;
};

// --- The pad, the keys and the case ---
const order = () => ["story", ...(state.page === "map" ? ["map"] : []), ...STOPS.slice(0, 7).map(s => s.id)];
function pageOf(id) {
  const all = order(), i = all.indexOf(id), s = STOPS.find(s => s.id === id), wide = isNew(), width = wide ? 256 : 116;
  const body = id === "story" ? (wide ? storyWide() : storyNow()) : id === "map" ? (wide ? mapWide() : mapNow()) : wide ? tripWide(s) : tripNow(s);
  const foot = id === "story" ? t(SAY.story) : id === "map" ? "Mars" : `${STOPS.indexOf(s) + 1} ${t(SAY.of)} 7`;
  const corners = state.step >= 0 ? "" : (i > 0 ? `<button type="button" class="corner" data-go="${all[i - 1]}" aria-label="Page back" style="left:0;scale:-1 1">${img("arrow")}</button>` : "") + (i < all.length - 1 ? `<button type="button" class="corner" data-go="${all[i + 1]}" aria-label="Next page" style="left:${width - 40}px">${img("arrow")}</button>` : "");
  return `<div class="waves"></div>${wide ? `<div class="fold"></div>` : ""}${body}${wide && id === "story" ? "" : `<span class="foot">${state.step >= 0 ? "" : foot}</span>`}${corners}`;
}

function keys() {
  const onMars = state.page === "map" && state.step < 0, names = [...t(SAY.keys)], icons = ["icon-explore", onMars ? "icon-back" : "icon-sun", "icon-settings", "icon-kiosk"];
  if (onMars) names[1] = t(SAY.toSpace);
  const small = isNew() ? "-small" : "", first = isNew() ? 42.5 : 36, step = isNew() ? 35.3 : 36, size = isNew() ? [9, 9.7] : [10.4, 11.2];
  return img("case-keys" + small) + `<span class="plate">${t(onMars ? SAY.mars : SAY.space)}</span>` + names.map((name, i) => `<button type="button" style="top:${first + i * step}px">${img("key" + small + (i ? "" : "-main"))}${img(icons[i])}<span${name.length > 12 ? ` style="font-size:${name.length > 13 ? size[0] : size[1]}px"` : ""}>${name}</span></button>`).join("");
}

function lessonOf(id) {
  const slides = id === "earth" ? EARTH_SLIDES : MARS_SLIDES, i = state.slide, [title, text, caption] = slides[i][state.language ? "nl" : "en"], last = i === slides.length - 1;
  const picture = id === "earth" ? "earth-1" : `mars-${i + 1}${state.language && slides[i].pictureNl ? "-nl" : ""}`;
  const key = (name, x, main, action, off) => `<button type="button" data-lessonkey="${action}" style="left:${x}px" ${off ? "disabled" : ""}>${img(main ? "lesson-key-main" : "lesson-key")}<span>${name}</span></button>`;
  return `<div class="sheet">${img(picture, "", id === "earth" ? "framed" : "")}<h3>${title}</h3><div class="text">${text.map(p => `<p>${p}</p>`).join("")}</div><div class="caption">${caption}</div><div class="count">${id === "earth" ? (state.language ? "Voorbeeld" : "Example") : `${i + 1} ${t(SAY.of)} ${slides.length}`}</div></div>${img("lesson-rod", "", "rod")}
    <div class="low">${img("lesson-bar")}${img("lesson-rail")}${key("✓ " + t(SAY.done), 233, false, "done")}${key("← " + t(SAY.back), 472, false, "back", i === 0)}${key(t(SAY.forward) + " →", 711, true, "next", last)}</div>`;
}

function draw() {
  const inFlow = state.step >= 0, id = inFlow ? "earth" : state.page;
  world.innerHTML = `<div class="pass ${isNew() ? "" : "now"} ${inFlow ? "guided" : ""} ${state.lesson ? "away" : ""}" id="pass"><div class="keys ${inFlow && state.step < 4 ? "folded" : ""}" id="keys">${keys()}</div><div class="journal">${img(isNew() ? "case-journal" : "case-now")}<div class="pad" id="pad"><div class="page" id="page">${pageOf(id)}</div></div>${img("rings", isNew() ? "pointer-events:none" : "pointer-events:none;left:-138px;clip-path:inset(0 0 0 50%)")}</div></div>
    <div class="lesson ${state.lesson ? "" : "gone"} ${inFlow ? "guided" : ""}" id="lesson">${state.lesson ? lessonOf(state.lesson) : ""}</div>
    ${inFlow || state.lesson ? img(state.step === 0 || state.step === 3 ? "wubbo" : "wubbo-points", state.lesson ? "left:0;top:2px" : "", "wubbo") : ""}<div class="words" id="words" aria-live="polite"></div>`;
  $("pages").innerHTML = [["story", "Journey"], ["mars", "Trip page"], ["map", "Map on Mars"]].map(([p, name]) => `<button type="button" data-page="${p}" aria-pressed="${!inFlow && !state.lesson && (p === state.page || p === "mars" && !["story", "map"].includes(state.page))}">${name}</button>`).join("");
  document.querySelectorAll("[data-version]").forEach(b => b.setAttribute("aria-pressed", b.dataset.version === state.version));
  document.querySelectorAll("[data-language]").forEach(b => b.setAttribute("aria-pressed", (b.dataset.language === "nl") === !!state.language));
  $("count").textContent = `${state.done} of 8`;
  $("answers").value = state.done;
  $("steps").innerHTML = FLOW.map(([name, text], i) => `<li><button type="button" data-step="${i}" ${i === state.step ? 'aria-current="step"' : ""}><b>${name}</b>${text}</button></li>`).join("");
  $("play").textContent = isPlaying ? "Stop" : "Play the first time";
}

const wubboSays = text => { $("words").innerHTML = text ? `<b>WUBBO</b>${text}` : ""; };

// --- Turning a page: over the rings at the top ---
function turnTo(id) {
  const all = order(), from = all.indexOf(state.page), to = all.indexOf(id), page = $("page");
  if (isMoving || id === state.page) return;
  const forward = to > from, old = page.innerHTML;
  state.page = id;
  if (from < 0 || to < 0 || matchMedia("(prefers-reduced-motion: reduce)").matches) return draw();
  isMoving = true;
  draw();
  const sheet = document.createElement("div");
  sheet.className = "page turning";
  sheet.inert = true;
  sheet.innerHTML = forward ? old : $("page").innerHTML;
  if (!forward) $("page").innerHTML = old;
  $("pad").append(sheet);
  const flat = { transform: "rotateX(0)", opacity: 1 }, over = { transform: "rotateX(105deg)", opacity: .9 };
  const move = sheet.animate(forward ? [flat, over] : [over, flat], { duration: 520, easing: forward ? "cubic-bezier(.4,0,.8,.6)" : "cubic-bezier(.2,.5,.5,1)" });
  move.onfinish = () => { isMoving = false; draw(); };
}

// --- A lesson rolls down and up ---
function openLesson(id) {
  state.lesson = id;
  state.slide = 0;
  draw();
  const lesson = $("lesson");
  lesson.classList.add("rolled");
  setTimeout(() => lesson.classList.remove("rolled"), 300);
}

function closeLesson() {
  const id = state.lesson;
  $("lesson").classList.add("rolled");
  state.opened.add(id);
  setTimeout(() => {
    state.lesson = null;
    if (state.step >= 0) return goTo(4);
    draw();
    const pass = $("pass");
    pass.classList.add("away");
    requestAnimationFrame(() => requestAnimationFrame(() => pass.classList.remove("away")));
  }, 700);
}

// --- The first time ---
const later = (time, what) => timers.push(setTimeout(what, time));
const stopTimers = () => { timers.forEach(clearTimeout); timers = []; };

function goTo(step) {
  stopTimers();
  state.version = "new";
  state.step = step;
  state.lesson = null;
  if (step === 3) {
    openLesson("earth");
    later(1300, () => wubboSays(t(SAY.every)));
    if (isPlaying) later(7600, closeLesson);
    return;
  }
  draw();
  const photo = $("photo"), stamp = world.querySelector(".stamp"), wait = $("wait"), learned = $("learned");
  wait.hidden = step > 0;
  if (step === 0) {
    photo.style.visibility = "hidden";
    stamp.classList.add("up");
    learned.style.opacity = 0;
    later(900, () => { stamp.classList.add("down"); stamp.classList.remove("up"); });
    later(1080, () => { wait.hidden = true; $("pass").animate([{ transform: "none" }, { transform: "translateY(1.6px) rotateX(2deg)" }, { transform: "none" }], 320); });
    later(1500, () => { learned.style.opacity = 1; });
    if (isPlaying) later(3400, () => goTo(1));
  }
  if (step === 1) {
    photo.classList.add("held");
    wubboSays(t(SAY.gift));
    later(300, () => { photo.classList.add("lands"); photo.classList.remove("held"); });
    if (isPlaying) later(4200, () => goTo(2));
  }
  if (step === 2) {
    photo.classList.add("asks");
    wubboSays(t(SAY.ask));
    later(isPlaying ? 4200 : 8000, () => goTo(3));
  }
  if (step === 4) {
    const keys = $("keys");
    keys.classList.add("folded");
    wubboSays(t(SAY.keep));
    later(1900, () => keys.classList.remove("folded"));
    later(isPlaying ? 5600 : 9e6, () => { isPlaying = false; leaveFlow("earth"); });
  }
}

function leaveFlow(page) {
  stopTimers();
  isPlaying = false;
  state.step = -1;
  state.lesson = null;
  state.page = page;
  draw();
}

// --- Pressing things ---
document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const d = button.dataset;
  if (button.id === "play") {
    if (isPlaying) return leaveFlow("story");
    isPlaying = true;
    goTo(0);
    $("fit").scrollIntoView({ block: "nearest", behavior: "smooth" });
  } else if (d.step) { isPlaying = false; goTo(+d.step); }
  else if (d.version) { state.version = d.version; leaveFlow(state.page); }
  else if (d.language) { state.language = d.language === "nl" ? 1 : 0; state.step >= 0 ? goTo(state.step) : draw(); }
  else if (d.page) leaveFlow(d.page);
  else if (d.go) turnTo(d.go === "neptune" ? "uranus" : d.go);
  else if (d.lesson) {
    if (state.step >= 0) goTo(3);
    else if (d.lesson === "earth" || d.lesson === "mars") openLesson(d.lesson);
    else button.animate([{ transform: "none" }, { transform: "translateX(1.5px)" }, { transform: "translateX(-1.5px)" }, { transform: "none" }], 260) && ($("words").textContent = "There is no example lesson for this planet. Try Earth or Mars.");
  } else if (d.lessonkey === "done") { stopTimers(); closeLesson(); }
  else if (d.lessonkey) { state.slide += d.lessonkey === "next" ? 1 : -1; draw(); }
});
$("answers").addEventListener("input", event => { state.done = +event.target.value; openAllButLast(); leaveFlow("story"); });

const openAllButLast = () => { state.opened = new Set(STOPS.slice(0, state.done - 1).map(s => s.id)); };
const fit = () => { world.style.transform = `scale(${$("fit").clientWidth / 560})`; };
const watcher = new ResizeObserver(fit);
watcher.observe($("fit"));
openAllButLast();
fit();
draw();
}
