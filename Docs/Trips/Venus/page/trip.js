// One complete trip to Venus. Metres, with the player's eyes at (0, 0, 0): x = right, y = up, -z = ahead.
import * as THREE from 'three';
import { V, DEG, EASE, mix, clamp, look, calm, clock, tween, delay, runTweens, picture, model, worn, painted, print, words, paragraph, machineKey, makeGuide, bytes, time, SOUND, sound, play, wake } from './kit.js';
import { Character, reach } from './character.js';
import { THINGS, ORDER, BUILT_FOR, LASTED, SAY, LEARNED, venus, mercury } from './rules.js';

const $ = id => document.getElementById(id), INK = '#1d2a29', CREAM = '#fbe9c3', RED = '#9c2418', FLOOR = -1.45;
const canvas = $('view'), renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.NeutralToneMapping; renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local');
const camera = new THREE.PerspectiveCamera(60, 1, .03, 8000); camera.rotation.order = 'YXZ';
const space = new THREE.Scene(), land = new THREE.Scene(); let scene = space, W = null, guess = null;
space.background = new THREE.Color('#05080f');

// --- What you can point at ---------------------------------------------------------------------------------------------------------
let targets = [], over = null, typing = false; // {id, name, hits: [objects], act, hover}
function offer(list) {
  if (over) { over.hover?.(false); over = null; } targets = list; canvas.classList.remove('press');
  const old = $('choices'), had = old.contains(document.activeElement) ? document.activeElement.id : null; if (had) typing = true; else if (document.activeElement !== document.body) typing = false; old.replaceChildren(...list.map(t => { const b = document.createElement('button'); b.id = 'do-' + t.id; b.textContent = t.name; b.addEventListener('click', () => { wake(); t.act(); }); b.addEventListener('focus', () => t.hover?.(true)); b.addEventListener('blur', () => t.hover?.(false)); return b; }));
  if (typing && list.length) ($(had) || old.firstChild).focus(); // Somebody who plays with the keyboard keeps their place
}
const ray = new THREE.Raycaster();
const shown = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
function find() {
  let best = null;
  for (const t of targets) for (const h of t.hits) { if (!shown(h)) continue; const at = ray.intersectObject(h, true)[0]; if (at && (!best || at.distance < best.distance)) best = { distance: at.distance, t }; }
  return best?.t || null;
}
function setOver(t) { if (t === over) return; over?.hover?.(false); over = t; t?.hover?.(true); canvas.classList.toggle('press', !!t); }

// --- The story: every moment can be stopped, because the buttons jump to another one ------------------------------------------------------
let run = 0, skip = null; const STOP = Symbol('stop');
function story() {
  const me = ++run, check = v => { if (me !== run) throw STOP; return v; };
  return {
    check, wait: ms => delay(ms).then(check), tween: (...a) => tween(...a).then(check),
    /** Time to read. A tap on nothing in particular goes on sooner. */
    read: ms => new Promise(r => { skip = r; delay(ms).then(r); }).then(v => { skip = null; return check(v); }),
    /** Waits until the player chooses one of these. */
    pick: list => new Promise(r => offer(list.map(t => ({ ...t, act: () => { if (me !== run) return; if (t.stay) return t.act(); offer([]); r(t.id); } })))).then(check),
  };
}
let saidAt = -9, saidBy = ''; // Two who speak at the same moment both stay in the caption
function caption(who, text) { const b = document.createElement('b'), line = document.createElement('span'); b.textContent = who + ': '; line.append(b, text + ' '); if (time.value - saidAt < .6 && saidBy !== who) $('say').append(line); else $('say').replaceChildren(line); saidAt = time.value; saidBy = who; }

// --- Building -----------------------------------------------------------------------------------------------------------------------------
let got = 0; const ALL = 16.9e6, tick = n => { got += n; $('bar').style.width = Math.min(99, got / ALL * 100) + '%'; };
const planetPicture = (w, h, make) => { const c = document.createElement('canvas'); c.width = w; c.height = h; make(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; return t; };
const holder = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };

async function build() {
  const [props, bag, vm, vc, vn, vs, vg, file, far, near, shapes, guide, posterMap, stampMap] = await Promise.all([
    worn('props', 'props.glb', tick), worn('suitcase', 'suitcase.glb', tick), model('venera.glb', tick), picture('venera-color.jpg', tick), picture('venera-normal.jpg', tick, { colour: false }), picture('venera-surface.jpg', tick, { colour: false }), picture('venera-glow.jpg', tick),
    bytes('venera13.txt', tick).then(b => b.text()), picture('pano/venus_far.jpg', tick, { flip: true }), picture('pano/venus_near.jpg', tick, { flip: true }), model('shapes/venus.glb', tick), makeGuide(tick), picture('poster-venus.jpg', tick, { flip: true }), picture('stamp-venera13.png', tick, { flip: true }),
    document.fonts.load('400 40px Righteous').catch(() => {}), document.fonts.load('700 24px Poppins').catch(() => {}), document.fonts.load('500 24px Poppins').catch(() => {})]);
  performance.mark('loaded'); const maker = new THREE.PMREMGenerator(renderer);

  // --- The place ---
  const sky = painted(far, { side: THREE.BackSide, clouds: 1 }), dome = new THREE.Mesh(new THREE.SphereGeometry(5000, 96, 48), sky); dome.renderOrder = -10; dome.frustumCulled = false; land.add(dome);
  const stones = shapes.getObjectByName('Near'), ground = shapes.getObjectByName('GroundLow'); stones.material = painted(near); ground.material = painted(far); ground.geometry.computeVertexNormals(); land.add(shapes);
  const shade = new THREE.Mesh(ground.geometry, new THREE.ShadowMaterial({ opacity: .30, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); shade.receiveShadow = true; ground.parent.add(shade); shade.position.copy(ground.position); shade.quaternion.copy(ground.quaternion); shade.scale.copy(ground.scale);
  { const s = new THREE.Scene(); s.add(new THREE.Mesh(dome.geometry, sky)); land.environment = maker.fromScene(s, .02, 1, 9000).texture; land.environmentIntensity = 1.05; }
  const sun = (s, colour, power, from, reach_) => { const l = new THREE.DirectionalLight(colour, power); l.position.copy(from); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.radius = 4; l.shadow.bias = -.0004; l.shadow.normalBias = .003; const c = l.shadow.camera; c.left = c.bottom = -reach_; c.right = c.top = reach_; c.near = .1; c.far = 40; l.target.position.set(.3, -.8, -1.8); s.add(l, l.target); };
  sun(land, '#ffdcae', 3.0, look(-60, 62, 14), 2.6); { const l = new THREE.PointLight('#ffe9cc', 1.5, 3.4, 2); l.position.set(.05, .28, .15); land.add(l, new THREE.HemisphereLight('#e6c596', '#6b4a2c', 1.15)); }

  // --- Space ---
  { const s = new THREE.Scene(); s.background = new THREE.Color('#1a2130'); for (const [w, h, col, p, x, y, z] of [[6, 5, '#fff0dc', 5.5, -5, 6, 6], [3, 7, '#bcd2f5', 2.4, 8, 1, 3], [5, 4, '#ff9d45', 5, -3, -1, -8]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(p), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); } space.environment = maker.fromScene(s, .03).texture; space.environmentIntensity = .85; }
  sun(space, '#fff0de', 3.4, V(-4, 3.4, 3.2), 1.6);
  { const p = [], n = 1500; for (let i = 0; i < n; i++) p.push(...V(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize().multiplyScalar(900)); const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); space.add(new THREE.Points(b, new THREE.PointsMaterial({ color: '#cfdcf2', size: 1.7, sizeAttenuation: false, transparent: true, opacity: .75 }))); }
  const globe = (map, r, at) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 64, 40), new THREE.MeshStandardMaterial({ map, roughness: 1 })); m.position.copy(at); space.add(m); return m; };
  const venusGlobe = globe(planetPicture(1024, 512, g => { g.fillStyle = '#d9a75c'; g.fillRect(0, 0, 1024, 512); for (let i = 0; i < 900; i++) { const y = Math.random() * 512, x = Math.random() * 1024, w = 60 + Math.random() * 260, bend = (y - 256) * .12; g.strokeStyle = ['#f3d79a', '#b97f3a', '#e9bf77', '#a86c2e'][i % 4] + '2c'; g.lineWidth = 3 + Math.random() * 13; for (const k of [0, -1024]) { g.beginPath(); g.moveTo(x + k, y); g.quadraticCurveTo(x + k + w / 2, y + bend, x + k + w, y + bend * 1.6); g.stroke(); } } }), .36, look(-21, 5, 2.4));
  const mercuryGlobe = globe(planetPicture(512, 256, g => { g.fillStyle = '#8c8279'; g.fillRect(0, 0, 512, 256); for (let i = 0; i < 420; i++) { const x = Math.random() * 512, y = 20 + Math.random() * 216, r = 1 + Math.random() ** 4 * 17; g.fillStyle = i % 2 ? '#5f574f44' : '#c9beb033'; g.beginPath(); g.ellipse(x, y, r / Math.max(.3, Math.sin(y / 256 * Math.PI)), r, 0, 0, 7); g.fill(); } }), .145, look(-37, 13, 2.4));
  { const c = planetPicture(128, 128, g => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, '#fff'); r.addColorStop(.16, '#fff3cfdd'); r.addColorStop(.4, '#ffc46a44'); r.addColorStop(1, '#ff9d4500'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: c, transparent: true, depthWrite: false, toneMapped: false })); s.position.copy(look(-62, 20, 30)); s.scale.setScalar(16); space.add(s); }

  // --- The poster ---
  const poster = holder(space, .27, .235, -1.12); poster.rotation.y = -13 * DEG;
  const sheet = new THREE.Group(); poster.add(props.get('PosterRod'), sheet); const roll = props.get('PosterRoll'); roll.scale.set(1, .55, .55); poster.add(roll);
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(.48, .52), new THREE.MeshStandardMaterial({ map: posterMap, roughness: .92 })); paper.position.y = -.26; paper.receiveShadow = paper.castShadow = true;
  const posterWords = print(440, 150, { wear: .17 }); posterWords.position.set(0, -.44, .0015); const bar = props.get('PosterBar'); bar.position.y = -.52; sheet.add(paper, posterWords, bar);
  const rail = holder(poster, 0, -.655, 0); rail.add(props.get('KeyRail'));
  const pair = (parent, a, b) => { const l = machineKey(props, a, ''), r = machineKey(props, b, ''); l.group.position.set(-.1165, .003, .004); r.group.position.set(.1165, .003, .004); parent.add(l.group, r.group); return [l, r]; };
  const guessKeys = pair(rail, 'aside', 'aside'), landKeys = pair(rail, 'forward', 'aside');
  const slip = new THREE.Group(); slip.position.set(.13, -.62, -.012); { const m = bag.get('TripCard'); m.scale.set(.6, .24, 1); slip.add(m); } const slipWords = print(160, 72, { wear: .14 }); slipWords.position.z = .0018; slip.add(slipWords); poster.add(slip);

  // --- On Venus: sign, signpost, suitcase, Venera 13 ---
  const sign = holder(land), stick = holder(sign); stick.add(props.get('RobotSign')); const signWords = print(300, 120, { wear: .12 }); signWords.position.set(0, .24, .0036); stick.add(signWords);
  const signRail = holder(sign, .03, .222, .004); signRail.add(props.get('KeyRail')); signRail.scale.setScalar(.82); const signKeys = pair(signRail, 'forward', 'aside');
  const post = holder(land, .98, -.24, -.72); post.rotation.y = -Math.atan2(.98, .72) * .85; { const a = holder(post); a.add(props.get('SignpostArrow')); const t = print(300, 60).draw(g => words(g, 'Back to space', 150, 39, 26, INK)); t.position.set(.018, 0, .0445); a.add(t); const p = holder(post, 0, -.11, 0); p.add(props.get('SignpostPlate')); p.rotation.z = -.018; const l = print(220, 60).draw(g => words(g, 'VENUS', 110, 43, 40, INK, { font: 'Righteous', weight: 400 })); l.position.z = .0305; p.add(l); post.add(props.get('SignpostPole')); }

  const bagAt = holder(land, -.01, FLOOR + .605, -.98); bagAt.rotation.y = 0; bagAt.add(bag.get('SuitcaseStand'));
  const base = holder(bagAt); base.add(bag.get('SuitcaseBase')); const lid = holder(base, 0, .115, -.212); lid.add(bag.get('SuitcaseLid'));
  const card = holder(lid, .165, .198, -.040); card.add(bag.get('TripCard')); const cardWords = print(270, 310, { wear: .10 }); cardWords.position.z = .0018; card.add(cardWords);
  const dialAngle = m => (-150 + 300 * m / 130) * DEG;
  const face = print(256, 256, { wear: .08 }).draw(g => {
    g.translate(128, 128); const ring = (r, a, b, w, col) => { g.beginPath(); g.arc(0, 0, r, dialAngle(a) - Math.PI / 2, dialAngle(b) - Math.PI / 2); g.lineWidth = w; g.strokeStyle = col; g.stroke(); }; ring(112, 0, 130, 2.5, INK); ring(104, 0, BUILT_FOR, 9, '#17636a');
    for (let m = 0; m <= 130; m += 5) { const a = dialAngle(m), big = m % 30 === 0; g.beginPath(); g.moveTo(Math.sin(a) * 112, -Math.cos(a) * 112); g.lineTo(Math.sin(a) * (big ? 95 : 104), -Math.cos(a) * (big ? 95 : 104)); g.lineWidth = big ? 4 : 1.8; g.strokeStyle = INK; g.stroke(); if (big) words(g, String(m), Math.sin(a) * 78, -Math.cos(a) * 78 + 8, 22, INK, { font: 'Righteous', weight: 400 }); }
    for (const [m, col] of [[BUILT_FOR, RED], [LASTED, RED]]) { const a = dialAngle(m); g.beginPath(); g.moveTo(Math.sin(a) * 116, -Math.cos(a) * 116); g.lineTo(Math.sin(a) * 92, -Math.cos(a) * 92); g.lineWidth = 6; g.strokeStyle = col; g.stroke(); }
    words(g, 'minutes', 0, 98, 17, INK);
  }); face.position.set(-.163, .21, -.0364); lid.add(face); const hand = bag.get('DialHand'); hand.position.set(-.163, .21, -.0325); lid.add(hand);
  const go = machineKey(props, 'forward', 'Go!', .74, .74); const goAt = holder(base, 0, 0.1190, 0.1688); goAt.rotation.x = -70 * DEG; goAt.add(go.group);

  const lander = holder(land, 0, FLOOR + .03, 0); lander.position.add(look(20, 0, 3.05)); lander.rotation.y = -18 * DEG; lander.scale.setScalar(1.5); lander.add(vm);
  const skin = new THREE.MeshStandardMaterial({ map: vc, normalMap: vn, roughnessMap: vs, metalnessMap: vs, aoMap: vs, roughness: 1, metalness: 1, emissiveMap: vg, emissive: '#5fe0c0', emissiveIntensity: 1.7 });
  const venera = new Character(vm, file); venera.skin.material = skin; venera.skin.frustumCulled = false; venera.skin.castShadow = venera.skin.receiveShadow = true;
  const veneraHit = new THREE.Mesh(new THREE.CylinderGeometry(.42, .42, 1.2, 12).translate(0, .6, 0), new THREE.MeshBasicMaterial({ visible: false })); lander.add(veneraHit);

  // --- The six things: how they lie in the suitcase, and how Venera wears them ---
  const things = {}, bone = n => vm.getObjectByName(n); land.updateMatrixWorld(true);
  /** Puts something at its place on Venera while it stands straight, and lets it move along with a part of the body. */
  const wear = (part, x, y, z, turn, ...meshes) => { const g = new THREE.Group(), i = new THREE.Group(); g.add(i); i.add(...meshes); g.position.set(x, y, z); g.rotation.set(...turn); vm.add(g); g.updateWorldMatrix(true, true); bone(part).attach(g); g.visible = false; return { g, inner: i }; };
  const lying = (x, z, y, turn, size, ...meshes) => { const g = holder(base, x, y, z); g.add(...meshes); g.rotation.set(...turn); g.scale.setScalar(size); return g; };
  const X = .2125, BACK = -.115, FRONT = .046;
  const sl = bag.get('ShellLeft'), sr = bag.get('ShellRight');
  const blades = bag.get('FanBlades'), blades2 = bag.get('FanBlades');
  things.shell = { packed: lying(0, BACK, .080, [.25, .5, 0], .255, bag.get('ShellLeft'), bag.get('ShellRight')), worn: [wear('Body', 0, .525, 0, [0, 0, 0], sl, sr)], sound: SOUND.clang, appear: t => { sl.position.x = .34 * (1 - t); sr.position.x = -.34 * (1 - t); } };
  things.blanket = { packed: lying(0, FRONT, .044, [0, 0, 0], .92, bag.get('BlanketRoll')), worn: [wear('Body', 0, .525, 0, [0, 0, 0], bag.get('Blanket'))], sound: SOUND.cloth };
  things.ice = { packed: lying(X, FRONT, .064, [.38, .4, 0], .50, bag.get('IceBag')), worn: [wear('Hat', 0, 1.112, 0, [.05, 0, -.08], bag.get('IceBag'))], sound: SOUND.ice };
  things.foil = { packed: lying(X, BACK, .066, [.32, .06, 0], 1, bag.get('GoldFolded')), worn: [wear('Hat', 0, .525, 0, [0, 0, 0], bag.get('GoldHat'))], sound: SOUND.foil };
  things.fan = { packed: lying(-X, FRONT + .004, .102, [-1.25, 0, .35], .45, bag.get('Fan'), blades2), worn: [wear('Body', -.415, .700, .175, [-.42, 112 * DEG, 0, 'YXZ'], bag.get('Fan'), blades)], sound: SOUND.wood };
  things.parasol = { packed: lying(-X, BACK, .080, [.1, .2, .62], .98, bag.get('ParasolClosed')), sound: SOUND.cloth };
  { // Venera holds the parasol itself. The arm keeps this pose in every mood
    const goal = V(.50, .40, .25), arm = ['Arm', 'Forearm', 'Hand'], found = reach(venera, arm, V(0, -.055, .02), goal); venera.umbrella = found.pose; venera.missed = found.miss;
    const keep = arm.map(n => bone(n).quaternion.clone()); arm.forEach(n => venera.by[n].turn(found.pose[n].angles)); vm.updateMatrixWorld(true); const tip = vm.worldToLocal(bone('Hand').localToWorld(V(0, -.055, .02))); things.parasol.worn = [wear('Hand', tip.x, tip.y, tip.z, [-.10, 0, .26], bag.get('Parasol'))]; arm.forEach((n, i) => bone(n).quaternion.copy(keep[i])); }
  ORDER.forEach((id, i) => {
    const t = things[id], col = (i % 3 - 1) * X, backRow = i < 3; t.id = id; t.on = false; t.home = { p: t.packed.position.clone(), s: t.packed.scale.x, q: t.packed.quaternion.clone() };
    const l = holder(base, col, backRow ? .123 : .1415, backRow ? -.0275 : .1205); l.rotation.x = -40 * DEG; l.add(bag.get('ItemLabel', true)); const w = print(180, 28, { wear: .10, scale: 6 }); w.position.z = .0013; l.add(w); t.label = l; t.plate = l.children[0];
    t.write = (text, learned) => w.draw(g => paragraph(g, text, 90, 14, 176, 28, learned ? [14.5, 13.5, 12.5] : [18.5], learned ? RED : INK)); t.write(THINGS[id].name);
    const hit = new THREE.Mesh(new THREE.BoxGeometry(.2, .11, backRow ? .16 : .15), new THREE.MeshBasicMaterial({ visible: false })); hit.position.set(col, .07, backRow ? BACK : FRONT); base.add(hit); t.hits = [t.packed, l, hit, ...t.worn.map(o => o.g)];
    t.hover = on => { t.over = on; t.plate.material.color.setScalar(on ? 1.35 : 1); if (!t.busy) t.packed.position.y = t.home.p.y + (on ? .009 : 0); };
  });

  // --- The spoon with the piece of lead, and the page of the passport ---
  const spoon = holder(land); spoon.add(bag.get('LeadSpoon')); const rocket = bag.get('LeadRocket', true); rocket.position.set(0, -.0145, .190); spoon.add(rocket);
  const page = holder(land); { const m = bag.get('TripCard'); m.scale.set(1.02, 1.02, 1); page.add(m); } const pageWords = print(280, 330, { wear: .08 }); pageWords.position.z = .0018; page.add(pageWords);
  const mark = new THREE.Mesh(new THREE.PlaneGeometry(.155, .155), new THREE.MeshStandardMaterial({ color: RED, map: stampMap, transparent: true, roughness: .9, opacity: .92, polygonOffset: true, polygonOffsetFactor: -4 })); mark.position.set(-.045, .012, .0024); mark.rotation.z = .16; page.add(mark);
  const stamp = holder(land); { const m = props.get('Stamp'); m.scale.set(2.5, 2.5, 1.7); stamp.add(m); }

  return { guide, poster, sheet, roll, posterWords, guessKeys, landKeys, slip, slipWords, sign, stick, signWords, signRail, signKeys, post, bagAt, base, lid, card, cardWords, hand, dialAngle, go, lander, venera, veneraHit, things, blades, blades2, spoon, rocket, page, pageWords, mark, stamp, venusGlobe, mercuryGlobe };
}

// --- What they say --------------------------------------------------------------------------------------------------------------------------
function guideSays(text) { W.signWords.draw(g => paragraph(g, text, 150, 60, 292, 116, [27, 24.5, 22, 20, 18.5], CREAM, { weight: 500 })); caption('Guide', text); SOUND.beep(); }
function veneraSays(text) { W.cardWords.draw(g => { words(g, 'VENERA 13', 135, 36, 27, RED, { font: 'Righteous', weight: 400 }); g.fillStyle = RED; g.fillRect(48, 48, 174, 2.5); paragraph(g, text, 135, 178, 252, 236, [29, 27, 25, 23], INK, { weight: 700 }); }); caption('Venera 13', text); SOUND.venera(); }
const press = (key, name = key.text, id = name) => ({ id: id.toLowerCase().replace(/[^a-z0-9]+/g, '-'), name, hits: [key.hit], hover: on => key.hover(on), key });

// --- The camera looks at what matters now. In a headset the player does that -----------------------------------------------------------------------
let yaw = 0, pitch = 0, span = 62, high = 48, turn = 0, tilt = 0, drag = null, moved = 0;
function focus([y, p, s, h], ms = 900) { const from = [yaw, pitch, span, turn, tilt, high]; return tween(ms, t => { yaw = mix(from[0], y, t); pitch = mix(from[1], p, t); span = mix(from[2], s, t); high = mix(from[5], h, t); if (!drag) { turn = mix(from[3], 0, t); tilt = mix(from[4], 0, t); } }); }
const VIEW = { space: [-10, -8, 84, 48], arrive: [-9, -13, 74, 50], hold: [-6, -17, 70, 52], meet: [-2, -13, 76, 54], pack: [-2, -14, 76, 60], page: [0, -12, 66, 50], end: [12, -10, 104, 48] };
const NARROW = { space: [12, -11, 46, 20], arrive: [-14, -8, 52, 20], hold: [2, -20, 54, 20], meet: [9, -16, 52, 20], ask: [-24, 2, 46, 20], pack: [6, -20, 52, 20], page: [0, -14, 46, 20], end: [40, -8, 56, 20] }; // On a phone: only what you need now, but large enough to tap
const narrow = () => canvas.clientWidth < canvas.clientHeight * .9, view = id => (narrow() ? NARROW : VIEW)[id];
const fade = to => { const from = +$('fade').style.opacity; return tween(320, t => { $('fade').style.opacity = mix(from, to, t); }); };

// --- Everything at its place, for the start of a moment ------------------------------------------------------------------------------------------------
const state = { set: [], tries: 0, best: 0, learned: new Set(), round: 1 };
const GUIDE = V(-.455, -.30, -1.13);
function place(where) {
  offer([]); skip = null; scene = where === 'space' ? space : land; const { guide } = W; scene.add(guide.robot); guide.mood = 'neutral'; guide.arm.L.quaternion.copy(guide.POSE.down.L); guide.arm.R.quaternion.copy(guide.POSE.down.R); W.slip.visible = W.spoon.visible = W.page.visible = W.stamp.visible = false;
  if (scene === space) { guide.arm.L.quaternion.copy(guide.POSE.hold); guide.robot.position.set(0, 0, -1.1); guide.robot.rotation.y = .1; W.poster.updateWorldMatrix(true, true); const end = W.poster.localToWorld(V(-.315, 0, .01)); guide.robot.position.add(end.sub(guide.hand('L'))); for (const k of [...W.guessKeys, ...W.landKeys]) { k.over = false; k.rest(); } return; }
  guide.robot.position.copy(GUIDE); guide.robot.rotation.y = Math.atan2(-GUIDE.x, -GUIDE.z) * .8; guide.arm.R.quaternion.copy(guide.POSE.sign); guide.robot.updateWorldMatrix(true, true); W.sign.position.copy(guide.arm.R.localToWorld(V(-.02, .27, .012))); W.sign.rotation.y = guide.robot.rotation.y * .7; signUp(false, 1);
  for (const t of Object.values(W.things)) undress(t); state.set = []; state.tries = 0; state.learned.clear(); state.round = 1; W.hand.rotation.z = 0; dial(0); W.lander.scale.setScalar(1.5); W.go.ready = false; W.go.over = false; W.go.rest(); W.lid.rotation.x = 88 * DEG; W.cardWords.draw(); W.venera.tell(null, 'Act'); W.venera.jump();
}
function undress(t) { t.busy = false; t.on = false; t.packed.visible = true; t.packed.position.copy(t.home.p); t.packed.scale.setScalar(t.home.s); t.packed.quaternion.copy(t.home.q); t.worn.forEach(w => { w.g.visible = false; }); t.write(THINGS[t.id].name); if (t.id === 'parasol') W.venera.fix({}); }
const dial = m => { W.hand.rotation.z = -W.dialAngle(m); W.hand.userData.minutes = m; };
function signUp(on, ms = 380) { const from = W.stick.position.y, to = on ? .140 : 0; if (on) for (const k of W.signKeys) { k.over = false; k.rest(); } W.signRail.visible = true; return tween(ms, t => { W.stick.position.y = mix(from, to, t); W.signRail.scale.setScalar(Math.max(.001, .82 * (on ? t : Math.min(1, from / .140) * (1 - t)))); if (t === 1) W.signRail.visible = on; }); }
const lidTo = (deg, ms = 620) => { const from = W.lid.rotation.x / DEG; return tween(ms, t => { W.lid.rotation.x = mix(from, deg, t) * DEG; }, EASE.pop); };
const LID_OPEN = -14;
async function askOnSign(T, a, b) { const [x, y] = W.signKeys; x.set(a); y.set(b); const from = [yaw, pitch, span, high]; if (narrow()) T.wait(1500).then(() => focus(NARROW.ask)).catch(() => {}); await signUp(true); T.check(); SOUND.wood(); const chosen = await T.pick([press(x, a, 'yes'), press(y, b, 'no'), { ...press(x, 'Venera 13', 'yes'), id: 'yes', hits: [W.veneraHit], hover: null }].slice(0, 2)); await (chosen === 'yes' ? x : y).press(); T.check(); if (narrow()) focus(from); signUp(false); return chosen === 'yes'; }

// --- A thing flies to Venera, or back ----------------------------------------------------------------------------------------------------------------------
async function wearIt(t, on) {
  if (t.busy || t.on === on) return; t.busy = true; t.on = on; state.set = on ? [...state.set, t.id] : state.set.filter(i => i !== t.id); layers(); goState();
  const fit = t.worn[0].g, high = t.id === 'ice' ? 1.17 : t.id === 'foil' ? .9 : t.id === 'parasol' ? .9 : .525, target = () => W.base.worldToLocal(W.lander.localToWorld(V(t.id === 'parasol' ? .45 : t.id === 'fan' ? -.4 : 0, high, .1)));
  const show = k => { t.appear ? t.appear(k) : fit.children[0].scale.setScalar(mix(.35, 1, k)); };
  if (on) {
    SOUND.fly(); if (t.id === 'parasol') W.venera.fix(W.venera.umbrella); t.hover?.(false); t.packed.visible = true; const from = t.home.p, to = target();
    await tween(620, k => { t.packed.position.lerpVectors(from, to, k); t.packed.position.y += .34 * Math.sin(Math.PI * k); t.packed.scale.setScalar(t.home.s * mix(1, 3.2, k)); t.packed.rotation.y = 4 * k; });
    if (!t.on) return; t.packed.visible = false; fit.visible = true; t.sound(); await tween(260, show, EASE.pop); W.venera.moodName === 'Curious' && W.venera.act('Happy');
  } else {
    SOUND.off(); await tween(150, k => show(1 - k)); fit.visible = false; if (t.id === 'parasol') W.venera.fix({}); t.packed.visible = true; t.packed.quaternion.copy(t.home.q); const from = target();
    await tween(520, k => { t.packed.position.lerpVectors(from, t.home.p, k); t.packed.position.y += .30 * Math.sin(Math.PI * k); t.packed.scale.setScalar(t.home.s * mix(3.2, 1, k)); }); SOUND.wood();
  }
  t.busy = false;
}
/** Clothes over clothes: whoever wears a thick coat needs a wider fan. */
function layers() { const has = i => state.set.includes(i), fan = W.things.fan.worn[0].inner, ice = W.things.ice.worn[0].inner; fan.position.z = -(has('blanket') ? .075 : has('shell') ? .052 : 0); ice.position.y = has('foil') ? .046 : 0; }
const places = () => state.round === 1 ? 3 : 2;
function goState() { W.go.ready = state.set.length === places(); W.go.rest(); }
function thingTargets(T) {
  return ORDER.map(id => { const t = W.things[id]; return { id, name: (t.on ? 'Take off: ' : 'Put on: ') + THINGS[id].name, hits: t.hits, hover: t.hover, stay: true, act: async () => {
    if (t.busy) return; if (!t.on && state.set.length >= places()) { SOUND.fail(); veneraSays(state.round === 1 ? 'Three is all I can carry! Give one back first.' : 'Two is all it can carry! Give one back first.'); return; }
    const going = wearIt(t, !t.on); state.renew?.(); await going; } }; });
}

// --- The moments of the trip ------------------------------------------------------------------------------------------------------------------------------------
async function guessing(T) {
  place('space'); focus(view('space'), 1); const [a, b] = W.guessKeys, show = (k, on) => k.forEach(i => { i.group.visible = on; });
  W.posterWords.draw(g => { words(g, 'VENUS', 220, 58, 62, CREAM, { font: 'Righteous', weight: 400 }); words(g, 'Which planet is hotter?', 220, 100, 25, CREAM); words(g, 'Take a guess!', 220, 130, 21, CREAM, { weight: 500 }); });
  a.set('Mercury'); b.set('Venus'); show(W.guessKeys, true); show(W.landKeys, false); W.landKeys[0].set('Land here'); W.landKeys[1].set('Guess again'); await fade(0); caption('Guide', SAY.guess);
  const id = await T.pick([{ ...press(a), id: 'mercury', hits: [a.hit, W.mercuryGlobe] }, { ...press(b), id: 'venus', hits: [b.hit, W.venusGlobe] }]); guess = id; await (id === 'venus' ? b : a).press(); T.check();
  W.guide.feel('happy'); play('Ticket', .5); const name = id === 'venus' ? 'Venus' : 'Mercury'; W.slipWords.draw(g => { words(g, 'My guess', 80, 28, 16, INK, { weight: 500 }); words(g, name.toUpperCase(), 80, 57, 27, INK, { font: 'Righteous', weight: 400 }); });
  W.slip.visible = true; await T.tween(700, t => { W.slip.position.y = mix(-.655, -.738, Math.floor(t * 5) / 5 + .2 * (t * 5 % 1)); }, EASE.line); show(W.guessKeys, false); show(W.landKeys, true); SOUND.wood();
  W.posterWords.draw(g => { words(g, 'VENUS', 220, 58, 62, CREAM, { font: 'Righteous', weight: 400 }); words(g, 'Let\'s find out!', 220, 106, 27, CREAM); }); caption('Guide', 'Let\'s find out! Press “Land here”.');
  const next = await T.pick(W.landKeys.map(k => press(k))); await W.landKeys[next === 'land-here' ? 0 : 1].press(); T.check(); go(next === 'land-here' ? 'land' : 'guess');
}
async function landing(T) {
  const { guide, spoon, rocket } = W; place('land'); focus(view('arrive'), 1); const melt = v => { rocket.morphTargetInfluences[0] = v; rocket.material.emissive.setRGB(.10 * v, .035 * v, 0); rocket.material.roughness = mix(1, .34, v); }; melt(0);
  spoon.visible = true; guide.arm.L.quaternion.copy(guide.POSE.offer); const at = guide.hand('L'); spoon.position.copy(at).add(V(.03, .012, .02)); spoon.rotation.set(0, 62 * DEG, 0); SOUND.hiss(); guideSays(SAY.lead); await fade(0);
  await T.pick([{ id: 'take', name: 'Take the lead rocket', hits: [spoon], hover: on => spoon.scale.setScalar(on ? 1.12 : 1) }]); spoon.scale.setScalar(1); guide.turn('L', guide.POSE.down.L); SOUND.fly();
  const from = spoon.position.clone(), q = spoon.quaternion.clone(), to = V(.125, -.275, -.35), end = new THREE.Quaternion().setFromEuler(new THREE.Euler(-.12, 200 * DEG, 0, 'YXZ')); focus(view('hold'));
  await T.tween(700, t => { spoon.position.lerpVectors(from, to, t); spoon.quaternion.slerpQuaternions(q, end, t); }); SOUND.hiss(); for (let i = 0; i < 4; i++) T.wait(2400 + i * 900).then(SOUND.drip).catch(() => {});
  await new Promise(done => { const start = time.value; W.melting = () => { const k = clamp((time.value - start) * clock.speed / 6); melt(k * k * (3 - 2 * k)); if (k === 1) { W.melting = null; done(); } }; }); T.check();
  guide.feel('surprised'); if (narrow()) focus([-8, -14, 60, 20]); guideSays(SAY.melted); await T.read(4600); guide.feel('happy'); guideSays(SAY.guessed[guess || 'mercury']); await T.read(4200); T.tween(500, t => { spoon.position.lerpVectors(to, V(.1, -.9, -.2), t); }).then(() => { spoon.visible = false; }).catch(() => {}); go('meet', true);
}
async function meeting(T, on) {
  const { guide, venera, veneraHit } = W; if (!on) { place('land'); focus(view('meet'), 1); await fade(0); } else focus(view('meet')); guide.turn('L', guide.POSE.point); guideSays(SAY.why); venera.tell(null, 'Act');
  await T.pick([{ id: 'venera', name: 'Venera 13', hits: [veneraHit], hover: on => { if (on) venera.act('Curious'); } }]); venera.tell('Meet', 'Stay'); guide.turn('L', guide.POSE.down.L); SOUND.wood(); await lidTo(LID_OPEN); T.check();
  veneraSays(SAY.hello); await T.read(3600); venera.act('Happy'); veneraSays(SAY.built); await T.read(4200); venera.tell(null, 'Stay'); guideSays(SAY.help); veneraSays(SAY.ask);
  if (!await askOnSign(T, 'Let\'s play!', 'Not now')) { veneraSays(SAY.later); await T.pick([{ id: 'venera', name: 'Venera 13', hits: [veneraHit] }]); } go('pack', true);
}
async function packing(T, on) {
  const { venera, things } = W; if (!on) { place('land'); W.lid.rotation.x = LID_OPEN * DEG; focus(view('pack'), 1); await fade(0); } else focus(view('pack')); venera.act('Curious'); guideSays(SAY.hint); veneraSays(SAY.choose); goState();
  for (;;) {
    await choosing(T); state.tries++; await W.go.press(); T.check(); const r = venus(state.set); veneraSays(SAY.go); venera.act('Happy'); await T.read(1100); await runClock(T, r);
    if (r.won) { state.best = r.minutes; SOUND.win(); venera.act('Happy'); veneraSays(r.say); guideSays(r.tip); W.guide.feel('happy', 5000); await T.read(5600); guideSays(SAY.air); await T.read(4800); return go('mercury', true); }
    if (r.crushed) { SOUND.crush(); venera.act('Surprised'); tween(160, t => W.lander.scale.set(1.5 + .12 * t, 1.5 - .20 * t, 1.5 + .12 * t), EASE.out); } else { SOUND.fail(); venera.act('Surprised'); }
    veneraSays(r.say); await T.read(1400); venera.act('Grumpy'); await T.read(3000); if (r.crushed) tween(600, t => W.lander.scale.set(1.62 - .12 * t, 1.3 + .2 * t, 1.62 - .12 * t), EASE.pop); guideSays(r.tip); if (r.back) await wearIt(things[r.back], false); T.check(); if (r.learned) things[r.learned].write(THINGS[r.learned].learned, true);
    { const from = W.hand.userData.minutes; tween(500, t => dial(from * (1 - t))); } venera.act('Curious');
  }
}
async function choosing(T) { const list = () => [...thingTargets(T), { ...press(W.go, 'Go!', 'go'), stay: !W.go.ready, act: () => { SOUND.fail(); veneraSays(state.round === 1 ? SAY.choose : SAY.mercury); } }]; for (;;) { let again = false; const done = await Promise.race([T.pick(list()), new Promise(r => { state.renew = () => { again = true; r(null); }; })]); state.renew = null; T.check(); if (!again) return done; } }
async function runClock(T, r) {
  let last = 0; const to = (a, b, ms) => T.tween(ms, t => { const m = mix(a, b, t); dial(m); if (Math.floor(m / 4) !== last) { last = Math.floor(m / 4); SOUND.tick(); } }, EASE.line);
  if (r.minutes < BUILT_FOR) return to(0, r.minutes, 500 + r.minutes * 110);
  await to(0, BUILT_FOR, 3600); SOUND.bell(); W.venera.act('Surprised'); veneraSays(SAY.bell); await T.read(1500); W.venera.act('Happy'); await to(BUILT_FOR, r.minutes, 4200); SOUND.bell();
}
async function secondRound(T, on) {
  const { venera, things } = W; if (!on) { place('land'); W.lid.rotation.x = LID_OPEN * DEG; focus(view('pack'), 1); await fade(0); }
  veneraSays(SAY.more); if (on && !await askOnSign(T, 'Yes, please!', 'Not now')) return go('stamp', true);
  await Promise.all(Object.values(things).filter(t => t.on).map(t => wearIt(t, false))); T.check(); state.round = 2; for (const t of Object.values(things)) t.write(THINGS[t.id].name); { const from = W.hand.userData.minutes || 0; tween(500, t => dial(from * (1 - t))); } guideSays(SAY.there); veneraSays(SAY.mercury); venera.act('Curious'); goState();
  for (;;) {
    await choosing(T); await W.go.press(); T.check(); const r = mercury(state.set); if (r.won) { SOUND.win(); venera.act('Happy'); veneraSays(r.say); guideSays(r.tip); W.guide.feel('happy', 5000); await T.read(6000); return go('stamp', true); }
    SOUND.fail(); venera.act('Grumpy'); veneraSays(r.say); await T.read(3600); guideSays(r.tip); await wearIt(things[r.back], false); T.check(); venera.act('Curious');
  }
}
async function stamping(T, on) {
  const { page, stamp, mark, venera } = W; if (!on) { place('land'); W.lid.rotation.x = LID_OPEN * DEG; focus(view('page'), 1); await fade(0); } else focus(view('page')); venera.act('Hello'); veneraSays(SAY.stamp);
  W.pageWords.draw(g => { words(g, 'VENUS', 140, 48, 40, INK, { font: 'Righteous', weight: 400 }); g.fillStyle = INK; g.fillRect(40, 60, 200, 2); LEARNED.forEach((l, i) => words(g, l, 140, 262 + i * 24, 19.5, INK)); if (guess) { words(g, 'My guess:', 222, 118, 14, '#17636a', { weight: 500 }); words(g, guess === 'venus' ? 'Venus' : 'Mercury', 222, 137, 17, '#17636a'); } if (state.best) { words(g, 'We made it', 222, 174, 14, '#17636a', { weight: 500 }); words(g, '2 h 7 min', 222, 193, 17, '#17636a'); } });
  mark.visible = false; page.visible = true; const from = V(.1, -.95, -.55), to = V(-.02, -.135, -.60); page.rotation.set(-.22, .03, 0); await T.tween(620, t => page.position.lerpVectors(from, to, t), EASE.out); await T.read(1500);
  page.updateWorldMatrix(true, true); const spot = page.localToWorld(V(-.045, .012, .004)), out = V(0, 0, 1).applyQuaternion(page.quaternion), start = W.lander.localToWorld(V(.45, .5, .4)); stamp.visible = true; stamp.quaternion.copy(page.quaternion); SOUND.fly();
  await T.tween(650, t => { stamp.position.lerpVectors(start, spot.clone().addScaledVector(out, .13), t); }); await T.wait(180); await T.tween(130, t => stamp.position.copy(spot).addScaledVector(out, .13 * (1 - t * t)), EASE.line); SOUND.stamp(); mark.visible = true; W.guide.feel('happy', 4000);
  await T.wait(260); await T.tween(420, t => { stamp.position.copy(spot).addScaledVector(out, .16 * t); stamp.position.x += .5 * t * t; }); stamp.visible = false; venera.tell('Act', 'Stay'); await T.read(2600); guideSays(SAY.end); focus(view('end'), 1600);
  await T.pick([{ id: 'post', name: 'Back to space', hits: [W.post, page] }]); SOUND.wood(); go('guess');
}

const MOMENTS = { guess: guessing, land: landing, meet: meeting, pack: packing, mercury: secondRound, stamp: stamping };
async function go(id, on = false) { // on = the same place goes on, without a dark moment in between
  for (const k of Object.keys(MOMENTS)) $('go-' + k).toggleAttribute('aria-current', k === id); $('go-' + id).setAttribute('aria-current', 'step'); W.melting = null; const T = story(); W.moment = id;
  try { if (!on) { offer([]); await fade(1); T.check(); } await MOMENTS[id](T, on); } catch (e) { if (e !== STOP) { console.error(e); throw e; } }
}

// --- Pointing, looking around and drawing ---------------------------------------------------------------------------------------------------------------------------
const aim = e => { const r = canvas.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camera); };
canvas.addEventListener('pointerdown', e => { wake(); drag = { x: e.clientX, y: e.clientY, turn, tilt }; moved = 0; try { canvas.setPointerCapture(e.pointerId); } catch {} });
canvas.addEventListener('pointermove', e => { if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; moved = Math.max(moved, Math.hypot(dx, dy)); if (moved > 7) { canvas.classList.add('drag'); const k = camera.fov / canvas.clientHeight; turn = drag.turn - dx * k; tilt = clamp(drag.tilt + dy * k, -70, 70); } } else if (e.pointerType === 'mouse') { aim(e); setOver(find()); } });
canvas.addEventListener('pointerup', e => { drag = null; canvas.classList.remove('drag'); if (moved > 7) return; aim(e); const t = find(); if (t) t.act(); else skip?.(); });
canvas.addEventListener('pointercancel', () => { drag = null; canvas.classList.remove('drag'); });
canvas.addEventListener('keydown', e => { const k = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key]; if (k) { turn += k[0]; tilt = clamp(tilt + k[1], -70, 70); e.preventDefault(); } });
for (const k of Object.keys(MOMENTS)) $('go-' + k).addEventListener('click', () => { wake(); go(k); });
$('sound').addEventListener('click', () => { sound.on = !sound.on; $('sound').setAttribute('aria-pressed', sound.on); if (sound.on) { wake(); SOUND.beep(); } });

let last = 0; const zero = V(0, 0, 0), eyes = V(0, 0, 0);
function step(t) {
  const dt = Math.min(.1, (t - last) / 1000); last = t; time.value += dt; runTweens(dt);
  if (W) { W.guide.update(time.value); W.melting?.(); W.venusGlobe.rotation.y += calm ? 0 : dt * .03; W.mercuryGlobe.rotation.y += calm ? 0 : dt * .02; if (scene === land) { W.venera.update(dt, renderer.xr.isPresenting ? camera.getWorldPosition(eyes) : zero); if (!calm) { W.blades.rotation.z -= dt * 26; W.blades2.rotation.z -= dt * 1.2; } } }
  if (renderer.xr.isPresenting) { renderer.render(scene, camera); return; }
  const w = canvas.clientWidth, h = canvas.clientHeight, dpr = Math.min(2, devicePixelRatio); if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) { renderer.setPixelRatio(dpr); renderer.setSize(w, h, false); }
  camera.aspect = w / h; camera.fov = clamp(Math.max(high, 2 * Math.atan(Math.tan(span / 2 * DEG) / camera.aspect) / DEG), 20, 96); camera.rotation.set((pitch + tilt) * DEG, -(yaw + turn) * DEG, 0); camera.updateProjectionMatrix(); renderer.render(scene, camera);
}

// --- In the headset: point with a controller or with a hand, and pinch ---------------------------------------------------------------------------------------------------
navigator.xr?.isSessionSupported?.('immersive-vr').then(ok => {
  if (!ok) return; $('vr').hidden = false;
  $('vr').addEventListener('click', async () => {
    try {
      wake(); const session = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local', 'hand-tracking'] }); await renderer.xr.setSession(session);
      for (const i of [0, 1]) { const c = renderer.xr.getController(i); if (c.userData.on) continue; c.userData.on = true; const beam = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(0, 0, -.05), V(0, 0, -3)]), new THREE.LineBasicMaterial({ color: '#f6ddb0', transparent: true, opacity: .5 })); c.add(beam); for (const s of [space, land]) s.add(new THREE.Group()); scene.add(c); c.userData.follow = setInterval(() => { if (c.parent !== scene) scene.add(c); }, 200); c.addEventListener('select', () => { c.updateWorldMatrix(true, false); ray.set(c.getWorldPosition(V(0, 0, 0)), V(0, 0, -1).transformDirection(c.matrixWorld)); const t = find(); if (t) t.act(); else skip?.(); }); }
    } catch (e) { caption('Headset', 'It could not start: ' + e.message); }
  });
}).catch(() => {});

build().then(w => { W = w; performance.mark('built'); window.trip = { W, go, clock, state, targets: () => targets, act: id => targets.find(t => t.id === id)?.act(), look: (y, p, s, h = 20) => { yaw = y; pitch = p; span = s; high = h; turn = tilt = 0; }, renderer, step, camera, got: () => got, tween }; renderer.setAnimationLoop(step); $('bar').style.width = '100%'; $('load').remove(); for (const k of Object.keys(MOMENTS)) $('go-' + k).disabled = false; const id = location.hash.slice(1); go(MOMENTS[id] ? id : 'guess'); }).catch(e => { console.error(e); $('wait').textContent = e.message + '. Check your connection and load the page again.'; });
