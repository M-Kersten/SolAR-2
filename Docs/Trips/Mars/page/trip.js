// One complete trip to Mars. Metres, with the player's eyes at (0, 0, 0): x = right, y = up, -z = ahead. The crater moves around the player.
import * as THREE from 'three';
import { V, DEG, FLIPPED, EASE, mix, clamp, look, calm, clock, tween, delay, runTweens, picture, model, worn, print, words, paragraph, machineKey, makeGuide, makeScreen, bytes, time, SOUND, sound, play, wake, speak, hush, murmur } from './kit.js';
import { Character } from './character.js';
import { makeCrater } from './crater.js';
import { STOPS, WAY, answer, SAY, STORY, LEARNED } from './rules.js';

const $ = id => document.getElementById(id), INK = '#1d2a29', CREAM = '#fbe9c3', RED = '#9c2418', EYES = 1.5;
// Bright parts bend softly to white, just like in the painted pictures of build_gale.py
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', 'vec3 CustomToneMapping( vec3 color ) { color = max(color * toneMappingExposure, 0.); return mix(color, .6 + .4 * (1. - exp(-(color - .6) / .4)), step(.6, color)); }');
const canvas = $('view'), renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.CustomToneMapping; renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local');
const camera = new THREE.PerspectiveCamera(60, 1, .03, 9000); camera.rotation.order = 'YXZ';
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
    check, wait: ms => delay(ms).then(check), tween: (ms, step, ease) => tween(ms, t => { if (me === run) step(t); }, ease).then(check), // An old story moves nothing any more
    /** Time to read. A tap on nothing in particular goes on sooner. */
    read: ms => new Promise(r => { skip = r; delay(ms).then(r); }).then(v => { skip = null; return check(v); }),
    /** Waits until the player chooses one of these. */
    pick: list => new Promise(r => offer(list.map(t => ({ ...t, act: () => { if (me !== run) return; offer([]); r(t.id); } })))).then(check),
  };
}
let saidAt = -9, saidBy = ''; // Two who speak at the same moment both stay in the caption
function caption(who, text) { const b = document.createElement('b'), line = document.createElement('span'); b.textContent = who + ': '; line.append(b, text + ' '); if (time.value - saidAt < .6 && saidBy !== who) $('say').append(line); else $('say').replaceChildren(line); saidAt = time.value; saidBy = who; }

// --- Building -----------------------------------------------------------------------------------------------------------------------------
let got = 0; const ALL = 24.6e6, tick = n => { got += n; $('bar').style.width = Math.min(99, got / ALL * 100) + '%'; };
const holder = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };
const drawn = (w, h, make) => { const c = document.createElement('canvas'); c.width = w; c.height = h; make(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };

async function build() {
  const [props, crater, vm, vc, vn, vmask, file, guide, posterMap, marsMap, stampMap, things, thingColour, thingNormal] = await Promise.all([
    worn('props', 'props.glb', tick), makeCrater(renderer, tick), model('curiosity.glb', tick), picture('curiosity-color.webp', tick), picture('curiosity-normal.webp', tick, { colour: false }), picture('curiosity-mask.webp', tick, { colour: false }), bytes('Curiosity.txt', tick).then(b => b.text()), makeGuide(tick),
    picture('poster-mars.webp', tick, { flip: true }), picture('mars.webp', tick, { flip: true }), picture('stamp-curiosity.png', tick, { flip: true }), model('things.glb', tick), picture('things_color.webp', tick), picture('things_normal.webp', tick, { colour: false }),
    document.fonts.load('400 40px Righteous').catch(() => {}), document.fonts.load('700 24px Poppins').catch(() => {}), document.fonts.load('500 24px Poppins').catch(() => {})]);
  const screen = await makeScreen(guide, tick), maker = new THREE.PMREMGenerator(renderer), hidden = new THREE.MeshBasicMaterial({ visible: false });
  land.add(crater.world, crater.sun, crater.sun.target);

  // --- Space, with the poster of the travel agency ---
  { const s = new THREE.Scene(); s.background = new THREE.Color('#1a2130'); for (const [w, h, col, p, x, y, z] of [[6, 5, '#fff0dc', 5.5, -5, 6, 6], [3, 7, '#bcd2f5', 2.4, 8, 1, 3], [5, 4, '#ff9d45', 5, -3, -1, -8]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(p), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); } space.environment = maker.fromScene(s, .03).texture; space.environmentIntensity = .85; }
  { const l = new THREE.DirectionalLight('#fff0de', 3.2); l.position.set(-4, 3.4, 3.2); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.radius = 4; l.shadow.bias = -.0004; l.shadow.normalBias = .003; const c = l.shadow.camera; c.left = c.bottom = -1.6; c.right = c.top = 1.6; c.near = .1; c.far = 40; l.target.position.set(.3, 0, -1.2); space.add(l, l.target); }
  { const p = [], n = 1500; for (let i = 0; i < n; i++) p.push(...V(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize().multiplyScalar(900)); const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); space.add(new THREE.Points(b, new THREE.PointsMaterial({ color: '#cfdcf2', size: 1.7, sizeAttenuation: false, transparent: true, opacity: .75, toneMapped: false }))); }
  const globe = new THREE.Mesh(new THREE.SphereGeometry(.42, 64, 40), new THREE.MeshStandardMaterial({ map: marsMap, roughness: 1 })); globe.position.copy(look(-27, 4, 2.4)); globe.rotation.set(.1, 2.2, .35); space.add(globe);
  const poster = holder(space, .27, .235, -1.12); poster.rotation.y = -13 * DEG;
  const sheet = new THREE.Group(); poster.add(props.get('PosterRod'), sheet); const roll = props.get('PosterRoll'); roll.scale.set(1, .55, .55); poster.add(roll);
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(.48, .52), new THREE.MeshStandardMaterial({ map: posterMap, roughness: .92 })); paper.position.y = -.26; paper.receiveShadow = paper.castShadow = true;
  const posterWords = print(440, 150, { wear: .17 }); posterWords.position.set(0, -.44, .0015); const bar = props.get('PosterBar'); bar.position.y = -.52; sheet.add(paper, posterWords, bar);
  const rail = holder(poster, 0, -.655, 0); rail.add(props.get('KeyRail'));
  const pair = (parent, a, b) => { const l = machineKey(props, a, ''), r = machineKey(props, b, ''); l.group.position.set(-.1165, .003, .004); r.group.position.set(.1165, .003, .004); parent.add(l.group, r.group); return [l, r]; };
  const guessKeys = pair(rail, 'aside', 'aside'), landKeys = pair(rail, 'forward', 'aside');

  // --- Things of the trip, all with one skin ---
  const thingSkin = new THREE.MeshStandardMaterial({ map: thingColour, normalMap: thingNormal, roughness: .55 }), paperSkin = thingSkin.clone(); paperSkin.roughness = .9; const glow = (m, k) => { m.emissive.set('#fff'); m.emissiveMap = m.map; m.emissiveIntensity = k; }; // Wubbo's screen gives light too
  const thing = (name, skin = thingSkin) => { const m = things.getObjectByName(name).clone(); m.material = skin; m.castShadow = m.receiveShadow = true; return m; };
  const slip = new THREE.Group(); slip.position.set(.13, -.62, -.012); { const m = thing('Page', paperSkin); m.scale.set(.6, .24, 1); slip.add(m); } const slipWords = print(160, 72, { wear: .14 }); slipWords.position.z = .0045; slip.add(slipWords); poster.add(slip);

  // --- Wubbo has a screen, and keys that hang under it ---
  land.add(screen.place); screen.place.position.set(-.45, -.10, -1.16); screen.place.rotation.y = .30;
  const signRail = holder(screen.hanger, 0, -.152, .010); signRail.add(props.get('KeyRail')); signRail.scale.setScalar(.88); const signKeys = pair(signRail, 'forward', 'aside'); signRail.visible = false;

  // --- The mug: cold water that boils and freezes ---
  const mug = holder(land); mug.add(thing('Mug')); const waterSkin = new THREE.MeshStandardMaterial({ color: '#8fb6bd', roughness: .06, transparent: true, opacity: .86 }), water = new THREE.Mesh(new THREE.CircleGeometry(.0366, 40).rotateX(-Math.PI / 2), waterSkin); mug.add(water);
  const bubbles = Array.from({ length: 46 }, (_, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 8, 0, 7, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#c3dade', roughness: .03, transparent: true, opacity: .34 })); m.userData = { at: i * .137 % 1, speed: 1.5 + (i * .37 % 1) * 2.2 }; mug.add(m); return m; });
  const soft = drawn(128, 128, g => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 62); r.addColorStop(0, 'rgba(255,255,255,.9)'); r.addColorStop(.5, 'rgba(255,255,255,.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
  const cloud = (count, colour, parent) => Array.from({ length: count }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: colour, transparent: true, depthWrite: false, opacity: 0, toneMapped: false })); s.visible = false; parent.add(s); return s; });
  const steam = cloud(12, '#e9e2da', mug), puffs = cloud(30, '#a9683f', land), smoke = { mug: 0 };

  // --- Curiosity. It is as large as the real one: 2.2 metres high ---
  const rover = holder(crater.world); rover.scale.setScalar(2); rover.add(vm);
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(vmask.image, 0, 0, 1024, 1024); const source = g.getImageData(0, 0, 1024, 1024);
  const channel = change => { const k = document.createElement('canvas'); k.width = k.height = 1024; const q = k.getContext('2d'), d = q.createImageData(1024, 1024); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = change(source.data[i], source.data[i + 1], source.data[i + 2]); d.data[i + 3] = 255; } q.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(k); t.flipY = false; return t; };
  const skin = new THREE.MeshStandardMaterial({ map: vc, normalMap: vn, normalScale: FLIPPED, roughnessMap: channel((r, g) => 255 - g), aoMap: channel(r => r), emissiveMap: channel((r, g, b) => b), emissive: '#ffd9a0', emissiveIntensity: .55, roughness: 1 });
  const curiosity = new Character(vm, file); curiosity.skin.material = skin; curiosity.skin.frustumCulled = false; curiosity.skin.castShadow = curiosity.skin.receiveShadow = true;
  const roverHit = new THREE.Mesh(new THREE.CylinderGeometry(.62, .62, 1.15, 12).translate(0, .6, 0), hidden); rover.add(roverHit);
  // It prints what it says on a strip of paper, that comes out next to its front wheel
  const strip = holder(land), stripPaper = print(1000, 460, { wear: 0, scale: 1.4, rough: .92 }); { const p = stripPaper.geometry; stripPaper.geometry = new THREE.PlaneGeometry(1, .46, 24, 12); p.dispose(); const a = stripPaper.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const y = a.getY(i) / .23; a.setZ(i, .035 * y * y * y - .012 * Math.cos(a.getX(i) * 3)); } stripPaper.geometry.computeVertexNormals(); stripPaper.material.side = THREE.DoubleSide; stripPaper.castShadow = true; } strip.add(stripPaper); glow(stripPaper.material, 0); const printed = props.get('KeyRail').material; glow(printed, 0);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(1.06, .05, .07), new THREE.MeshStandardMaterial({ color: '#6d6a66', metalness: .7, roughness: .5 })); slot.position.set(0, .25, .02); slot.castShadow = true; strip.add(slot);

  // --- The laser. The real one can't be seen; here you can, so that you see who does it ---
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 10, 1, true).translate(0, .5, 0), new THREE.MeshBasicMaterial({ color: '#ff5a2a', transparent: true, opacity: .75, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); beam.visible = false; land.add(beam);
  const spark = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: '#ffd0a0', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); spark.visible = false; land.add(spark);

  // --- A tag for every stone ---
  const tags = [0, 1, 2].map(() => { const t = holder(land), m = props.get('LuggageTag', true); t.add(m); const box = new THREE.Box3().setFromObject(m), size = box.getSize(V(0, 0, 0)); t.userData = { m, size, box }; t.visible = false; return t; });

  // --- The hole that Curiosity drills: red outside, grey inside ---
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(.15, .15), new THREE.MeshStandardMaterial({ map: drawn(256, 256, g => { g.translate(128, 128); for (let i = 0; i < 900; i++) { const a = Math.random() * 7, r = 26 + Math.abs(Math.random() + Math.random() - 1) * 92, s = 2 + Math.random() * 7; g.fillStyle = `rgba(${150 + Math.random() * 40 | 0},${152 + Math.random() * 36 | 0},${150 + Math.random() * 36 | 0},.55)`; g.beginPath(); g.arc(Math.cos(a) * r, Math.sin(a) * r, s, 0, 7); g.fill(); } g.fillStyle = '#26211f'; g.beginPath(); g.arc(0, 0, 25, 0, 7); g.fill(); g.strokeStyle = '#c9c8c4'; g.lineWidth = 6; g.stroke(); }), transparent: true, roughness: 1, polygonOffset: true, polygonOffsetFactor: -4 })); hole.visible = false; land.add(hole);

  // --- The page of the passport, and the wheel that is the stamp ---
  const pageSkin = paperSkin.clone(); glow(pageSkin, .42); const page = holder(land); page.add(thing('Page', pageSkin)); const pageWords = print(280, 340, { wear: .08 }); pageWords.position.z = .0045; page.add(pageWords);
  const mark = new THREE.Mesh(new THREE.PlaneGeometry(.26, .058), new THREE.MeshStandardMaterial({ color: RED, map: stampMap, transparent: true, roughness: .9, emissive: RED, emissiveIntensity: .30, polygonOffset: true, polygonOffsetFactor: -4 })); mark.position.set(0, .024, .0052); page.add(mark); { const cut = { value: 0 }; mark.userData.cut = cut; mark.material.onBeforeCompile = s => { s.uniforms.cut = cut; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float cut;').replace('#include <map_fragment>', '#include <map_fragment>\nif (vMapUv.x > cut) discard;'); }; }
  const stampSkin = thingSkin.clone(); glow(stampSkin, .22); const stamp = holder(page), wheel = thing('Wheel', stampSkin); stamp.add(wheel, thing('Grip', stampSkin)); stamp.scale.setScalar(.7); stamp.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))); // Axle up, handle to the player

  // --- The signpost ---
  const post = holder(land); { const a = holder(post); a.add(props.get('SignpostArrow')); const t = print(300, 60).draw(g => words(g, 'Back to space', 150, 39, 26, INK)); t.position.set(.018, 0, .0445); a.add(t); const p = holder(post, 0, -.11, 0); p.add(props.get('SignpostPlate')); p.rotation.z = -.018; const l = print(220, 60).draw(g => words(g, 'MARS', 110, 43, 40, INK, { font: 'Righteous', weight: 400 })); l.position.z = .0305; p.add(l); post.add(props.get('SignpostPole')); }

  return { crater, guide, screen, poster, posterWords, guessKeys, landKeys, slip, slipWords, signRail, signKeys, mug, water, waterSkin, bubbles, steam, puffs, smoke, rover, curiosity, roverHit, strip, stripPaper, slot, beam, spark, tags, hole, page, pageWords, mark, stamp, wheel, post, globe, look: null, evening(k) { stripPaper.material.emissiveIntensity = .34 * k; printed.emissiveIntensity = scene === land ? .08 + .20 * k : 0; } };
}

// --- What they say --------------------------------------------------------------------------------------------------------------------------
function wubbo(text) { W.screen.say(text); caption('Wubbo', text); SOUND.beep(); }
/** A recorded sentence when there is one, and its own beeps for the rest. Gives back how long to wait. */
function curiositySays(text, voice) {
  W.stripPaper.draw(g => { g.fillStyle = '#efe0bf'; g.fillRect(0, 0, 1000, 460); g.fillStyle = 'rgba(150,112,60,.22)'; for (let i = 0; i < 26; i++) g.fillRect(0, i * 18 + (i * 7 % 5), 1000, 1); for (const x of [26, 974]) for (let y = 26; y < 460; y += 51) { g.fillStyle = '#5b3a26'; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); } paragraph(g, text, 500, 234, 880, 400, [112, 102, 92, 82, 74], INK, { weight: 700 }); });
  caption('Curiosity', text); const ms = voice ? speak(voice) : 0; if (!ms) SOUND.rover(); W.strip.visible = true; if (!voice) hush(); SOUND.paper(); const me = W.strip.userData.id = (W.strip.userData.id || 0) + 1;
  tween(520, t => { if (me !== W.strip.userData.id) return; W.stripPaper.scale.y = Math.max(.001, t); W.stripPaper.position.y = .23 * (1 - t); }, EASE.line); return Math.max(ms + 350, 1500 + text.split(' ').length * 260);
}
const quiet = () => { W.strip.visible = false; };
const press = (key, name = key.text, id = name) => ({ id: id.toLowerCase().replace(/[^a-z0-9]+/g, '-'), name, hits: [key.hit], hover: on => key.hover(on), key });

// --- The camera looks at what matters now. In a headset the player does that -----------------------------------------------------------------------
let yaw = 0, pitch = 0, span = 62, high = 48, turn = 0, tilt = 0, drag = null, moved = 0;
let looks = 0;
function focus([y, p, s, h], ms = 900) { const from = [yaw, pitch, span, turn, tilt, high], me = ++looks; return tween(ms, t => { if (me !== looks) return; yaw = mix(from[0], y, t); pitch = mix(from[1], p, t); span = mix(from[2], s, t); high = mix(from[5], h, t); if (!drag) { turn = mix(from[3], 0, t); tilt = mix(from[4], 0, t); } }); }
const VIEW = { space: [-10, -8, 84, 48], arrive: [-8, -7, 88, 52], hold: [-4, -15, 76, 50], stop: [11, -11.5, 104, 56], stones: [2, -20, 70, 46], coming: [40, -12, 90, 54], water: [10, -9, 104, 58], sunset: [-14, -3, 104, 58], page: [9, -9, 92, 50], end: [14, -8, 108, 56] };
const NARROW = { space: [12, -11, 46, 20], arrive: [-20, -7, 54, 20], hold: [-4, -18, 60, 20], ask: [-20, -9, 40, 20], stop: [0, -20, 67, 20], stones: [0, -20, 67, 20], rover: [42, -10, 50, 20], coming: [40, -12, 60, 20], water: [0, -14, 67, 20], sunset: [-24, -6, 62, 20], page: [15.5, -14, 40, 20], end: [42, -10, 68, 20] }; // On a phone: only what you need now, but large enough to tap
const narrow = () => canvas.clientWidth < canvas.clientHeight * .9, view = id => (narrow() ? NARROW : VIEW)[id];
const fade = to => { const from = +$('fade').style.opacity; return tween(320, t => { $('fade').style.opacity = mix(from, to, t); }); };

// --- Everything at its place, for the start of a moment ------------------------------------------------------------------------------------------------
const state = { clean: [], tries: 0, right: 0, heard: 0 };
const flat = v => V(v.x, 0, v.z);
function place(where) {
  offer([]); skip = null; hush(); murmur(0, .6); scene = where === 'space' ? space : land; renderer.toneMappingExposure = where === 'space' ? 1 : 1.7; const { guide, crater, screen, rover, curiosity } = W; scene.add(guide.robot); guide.mood = 'neutral'; guide.arm.L.quaternion.copy(guide.POSE.down.L); guide.arm.R.quaternion.copy(guide.POSE.down.R);
  W.slip.visible = W.mug.visible = W.page.visible = W.post.visible = W.beam.visible = W.spark.visible = W.hole.visible = W.strip.visible = W.signRail.visible = false; W.look = null; for (const t of W.tags) t.visible = false; for (const p of W.puffs) p.visible = false; screen.away();
  if (scene === space) { guide.arm.L.quaternion.copy(guide.POSE.hold); guide.robot.position.set(0, 0, -1.1); guide.robot.rotation.y = .1; W.poster.updateWorldMatrix(true, true); const end = W.poster.localToWorld(V(-.315, 0, .01)); guide.robot.position.add(end.sub(guide.hand('L'))); for (const k of [...W.guessKeys, ...W.landKeys]) { k.over = false; k.rest(); } return; }
  crater.stand(where, EYES); crater.dusk(0, land); crater.water.front.value = -99; crater.water.level.value = -9; land.environmentRotation.y = crater.world.rotation.y; state.clean = [];
  for (const list of Object.values(crater.stones)) for (const s of list) { s.dust.clean.value = 0; s.dust.glow.value = 0; }
  screen.place.updateWorldMatrix(true, true); guide.robot.position.copy(screen.place.localToWorld(screen.robot.clone())); guide.robot.rotation.y = Math.atan2(-guide.robot.position.x, -guide.robot.position.z) * .8;
  // Curiosity looks at you, with its side a bit towards the stones
  const stop = where === 'base' ? 'stream' : where, at = crater.place.stops[stop].rover; rover.position.set(...at); const me = crater.world.worldToLocal(V(0, 0, 0)), way = Math.atan2(me.x - at[0], me.z - at[2]); rover.rotation.y = way + (where === 'base' ? 0 : -.42); rover.updateWorldMatrix(true, true); curiosity.tell(null, 'Stay'); curiosity.jump();
  if (where !== 'base') {
    const p = crater.world.localToWorld(V(...at)), out = flat(p).normalize(); W.strip.position.copy(p).addScaledVector(out, -1.45).add(V(-out.z * -.62, .60, out.x * -.62)); W.strip.rotation.set(-.10, Math.atan2(-W.strip.position.x, -W.strip.position.z), 0, 'YXZ');
    crater.stones[where].forEach((s, i) => { const p = s.mesh.getWorldPosition(V(0, 0, 0)), way = flat(p).normalize().negate(), t = W.tags[i]; t.position.copy(p).addScaledVector(way, .68); t.position.y += .165; t.rotation.set(-.60, Math.atan2(way.x, way.z), [.05, -.04, .06][i], 'YXZ'); });
  }
}
/** Two keys under the screen of Wubbo. */
async function ask(T, a, b) {
  const [x, y] = W.signKeys; x.set(a); y.set(b); for (const k of W.signKeys) { k.over = false; k.rest(); } const from = [yaw, pitch, span, high]; await T.wait(W.screen.open < 1 ? 850 : 250); if (narrow()) { await T.wait(1300); await focus(NARROW.ask); T.check(); }
  W.signRail.visible = true; SOUND.wood(); await T.tween(260, t => W.signRail.scale.setScalar(Math.max(.001, .88 * t)), EASE.pop); const chosen = await T.pick([press(x, a, 'yes'), press(y, b, 'no')]); await (chosen === 'yes' ? x : y).press(); T.check(); tween(200, t => W.signRail.scale.setScalar(Math.max(.001, .88 * (1 - t)))).then(() => { W.signRail.visible = false; }); if (narrow()) focus(from); return chosen === 'yes';
}
const roverTarget = () => ({ id: 'curiosity', name: 'Curiosity', hits: [W.roverHit], hover: on => { if (on) W.curiosity.act('Curious'); } });
/** Yes, or later: then the player points at Curiosity when they are ready. */
async function willing(T, a, back) { if (await ask(T, a, 'Not now')) return; curiositySays(SAY.later); if (narrow()) focus(NARROW.rover); await T.pick([roverTarget()]); SOUND.key(); if (narrow()) focus(view(back)); }

// --- A stone gets clean -----------------------------------------------------------------------------------------------------------------------
function puff(at, count, size, colour = '#a9683f') { let n = 0; for (const s of W.puffs) { if (s.visible || n >= count) continue; n++; const a = Math.random() * 7, up = .2 + Math.random() * .5, out = V(Math.cos(a) * (.25 + Math.random() * .5), up, Math.sin(a) * (.25 + Math.random() * .5)).multiplyScalar(size), wide = (.22 + Math.random() * .3) * size, from = at.clone().add(V((Math.random() - .5) * .3 * size, (Math.random() - .3) * .2 * size, (Math.random() - .5) * .3 * size)); s.visible = true; s.material.color.set(colour); tween(1300 + Math.random() * 1100, t => { s.position.copy(from).addScaledVector(out, 1 - (1 - t) ** 2.4); s.scale.setScalar(wide * (.4 + 1.3 * t)); s.material.opacity = .62 * Math.min(1, t * 8) * (1 - t) ** 1.4; }, EASE.line).then(() => { s.visible = false; }); } }
function label(stop, i, text, colour = INK) {
  const t = W.tags[i], { m, size, box } = t.userData; if (!t.userData.w) { m.scale.set(.58 / size.x, .29 / size.y, 1.6); const mid = box.getCenter(V(0, 0, 0)); m.position.set(-mid.x * .58 / size.x, -mid.y * .29 / size.y, 0); t.userData.w = print(470, 160, { wear: .10, scale: 1.6 }); t.userData.w.position.set(0, -.058, box.max.z * 1.6 + .0015); t.add(t.userData.w); }
  t.userData.w.draw(g => paragraph(g, text, 235, 80, 400, 150, [58, 54, 50, 44], colour, { weight: 700 })); t.visible = true; play('Tag', .5); tween(260, k => t.scale.setScalar(Math.max(.001, k)), EASE.pop);
}
async function zap(T, stop, i) {
  const s = W.crater.stones[stop][i], info = STOPS[stop].stones[i], { curiosity } = W, mid = s.mesh.localToWorld(V(0, .24, 0)), eye = V(0, 0, 0); s.dust.glow.value = 0; W.look = mid; quiet(); curiosity.act('Curious'); await T.wait(650);
  curiosity.eye.bone.getWorldPosition(eye); const from = eye.clone().multiplyScalar(.5).add(V(0, .15, 0)); ray.set(from, mid.clone().sub(from).normalize()); const hit = ray.intersectObject(s.mesh)[0]?.point || mid; s.dust.hit.value.copy(s.mesh.worldToLocal(hit.clone()));
  W.beam.position.copy(eye); W.beam.quaternion.setFromUnitVectors(V(0, 1, 0), hit.clone().sub(eye).normalize()); W.beam.visible = W.spark.visible = true; W.spark.position.copy(hit).multiplyScalar(.985); SOUND.laser(); const long = eye.distanceTo(hit); let blown = false;
  await T.tween(1250, t => { const w = .007 * Math.min(1, t * 9) * Math.min(1, (1 - t) * 7); W.beam.scale.set(w, long, w); W.spark.scale.setScalar(.10 + .16 * Math.min(1, t * 3)); W.spark.material.opacity = Math.min(1, (1 - t) * 6); s.dust.clean.value = 1.3 * clamp((t - .18) / .82) ** 1.5; if (t > .2 && !blown) { blown = true; SOUND.puff(); puff(hit, 16, 1); } }, EASE.line);
  W.beam.visible = W.spark.visible = false; s.dust.clean.value = 1.4; state.clean.push(i); label(stop, i, info.see); W.look = null; curiosity.act('Happy'); return curiositySays(info.say);
}
const stoneTarget = (stop, i) => { const s = W.crater.stones[stop][i]; return { id: 'stone-' + i, name: STOPS[stop].stones[i].name + (state.clean.includes(i) ? ': ' + STOPS[stop].stones[i].see.toLowerCase() : ''), hits: [s.mesh, W.tags[i]], hover: on => { s.dust.glow.value = on ? .32 : 0; } }; };

// --- Water comes back, as it was ------------------------------------------------------------------------------------------------------------------
async function riverComes(T, stop, ms = 7000) {
  const at = W.crater.place.along[stop], front = W.crater.water.front, from = Math.max(W.crater.place.river[0] + 1, at - 34); for (const t of W.tags) t.visible = false; quiet(); murmur(.5, 3); SOUND.rush(); focus(view('coming'), 1200);
  T.wait(ms * .34).then(() => focus(view('water'), 2200)).catch(() => {}); await T.tween(ms, t => { front.value = mix(from, at + 46, t); }, EASE.line); front.value = 999;
}

// --- The moments of the trip ------------------------------------------------------------------------------------------------------------------------------------
async function guessing(T) {
  place('space'); focus(view('space'), 1); const [a, b] = W.guessKeys, show = (k, on) => k.forEach(i => { i.group.visible = on; });
  W.posterWords.draw(g => { words(g, 'MARS', 220, 58, 62, CREAM, { font: 'Righteous', weight: 400 }); words(g, 'Did Mars ever have rivers?', 220, 100, 25, CREAM); words(g, 'Take a guess!', 220, 130, 21, CREAM, { weight: 500 }); });
  a.set('Yes'); b.set('No'); show(W.guessKeys, true); show(W.landKeys, false); W.landKeys[0].set('Land here'); W.landKeys[1].set('Guess again'); await fade(0); caption('Wubbo', SAY.guess);
  const id = await T.pick([press(a), press(b)]); guess = id; await (id === 'no' ? b : a).press(); T.check();
  W.guide.feel('happy'); play('Ticket', .5); W.slipWords.draw(g => { words(g, 'My guess', 80, 28, 16, INK, { weight: 500 }); words(g, id.toUpperCase(), 80, 58, 30, INK, { font: 'Righteous', weight: 400 }); });
  W.slip.visible = true; await T.tween(700, t => { W.slip.position.y = mix(-.655, -.756, Math.floor(t * 5) / 5 + .2 * (t * 5 % 1)); }, EASE.line); show(W.guessKeys, false); show(W.landKeys, true); SOUND.wood();
  W.posterWords.draw(g => { words(g, 'MARS', 220, 58, 62, CREAM, { font: 'Righteous', weight: 400 }); words(g, 'Let\'s find out!', 220, 106, 27, CREAM); }); caption('Wubbo', 'Let\'s find out! Press “Land here”.');
  const next = await T.pick(W.landKeys.map(k => press(k))); await W.landKeys[next === 'land-here' ? 0 : 1].press(); T.check(); go(next === 'land-here' ? 'land' : 'guess');
}
/** 0 = cold water, .5 = it boils hard, .8 = ice, 1 = gone. */
function boil(k) {
  const ice = clamp((k - .52) / .12), left = 1 - clamp((k - .70) / .28), level = mix(.074, .060, clamp(k / .6)); W.water.position.y = mix(.012, level, left); W.water.visible = k < .985; W.water.scale.setScalar(mix(.9, 1, left)); W.waterSkin.color.set('#8fb6bd').lerp(new THREE.Color('#eef4f4'), ice); W.waterSkin.roughness = mix(.06, .55, ice); W.waterSkin.opacity = mix(.86, .97, ice);
  const hard = clamp(k / .12) * (1 - ice); W.smoke.mug = Math.max(hard, k > .6 && k < .97 ? .3 : 0); W.bubbles.forEach((b, i) => { const t = (time.value * b.userData.speed + b.userData.at) % 1, a = i * 2.4 + Math.floor(time.value * b.userData.speed + b.userData.at) * 1.7, r = .030 * Math.sqrt((i * .618) % 1), s = .0052 * hard * Math.sin(Math.PI * t) * (.6 + (i * .31 % 1) * .8); b.visible = s > .0004; b.scale.setScalar(Math.max(s, 1e-5)); b.position.set(Math.cos(a) * r, W.water.position.y, Math.sin(a) * r); });
}
async function landing(T) {
  const { guide, mug } = W; place('base'); focus(view('arrive'), 1); boil(0); mug.visible = true; guide.arm.R.quaternion.copy(guide.POSE.give); const at = guide.hand('R'); mug.scale.setScalar(.72); mug.position.copy(at).add(V(-.036, -.030, .012)); mug.rotation.set(0, .5, 0); wubbo(SAY.mug); await fade(0);
  await T.pick([{ id: 'take', name: 'Take the mug', hits: [mug], hover: on => mug.scale.setScalar(on ? .8 : .72) }]); guide.turn('R', guide.POSE.down.R); SOUND.off();
  const from = mug.position.clone(), to = V(.07, -.30, -.42); focus(view('hold')); await T.tween(700, t => { mug.position.lerpVectors(from, to, t); mug.rotation.set(.16 * t, mix(.5, .25, t), 0); mug.scale.setScalar(mix(.72, 1, t)); });
  let k = 0, popped = 0; const start = time.value; W.melting = () => { k = clamp((time.value - start) * clock.speed / 9.5); boil(k); if (k > .05 && k < .55 && time.value - popped > .11) { popped = time.value; SOUND.bubble(); } if (k === 1) W.melting = null; };
  SOUND.hiss(); await T.wait(1500); guide.feel('surprised'); wubbo(SAY.boils); await T.wait(3600); SOUND.ice(); await T.wait(4500); wubbo(SAY.gone); await T.read(5200); tween(500, t => { if (mug.visible) mug.position.lerpVectors(to, V(.07, -1, -.25), t); }).then(() => { if (W.moment !== 'land') mug.visible = false; }); go('meet', true);
}
async function meeting(T, on) {
  const { guide, curiosity } = W; if (!on) { place('base'); focus(view('arrive'), 1); await fade(0); } else focus(view('arrive')); guide.feel('happy'); guide.turn('L', guide.POSE.point); curiosity.act('Greeting'); wubbo(SAY.why); await T.read(4200); wubbo(SAY.visit); if (narrow()) await T.wait(400);
  // You can also point at Curiosity itself, far away in the dry river
  const yes = await Promise.race([ask(T, 'Let\'s go!', 'Not now')]); if (!yes) { wubbo('No hurry. Look around, and point at Curiosity to go.'); await T.pick([roverTarget()]); } SOUND.fly(); await fade(1); T.check();
  place('stream'); focus(view('stop'), 1); await fade(0); curiosity.act('Greeting'); if (narrow()) focus(NARROW.rover); await T.read(curiositySays(SAY.hello, 'visitor') + 600); curiosity.act('Curious'); await T.read(curiositySays(SAY.lost) + 500); curiosity.tell(null, 'Stay'); wubbo(SAY.help); await willing(T, 'Let\'s play!', 'stop'); go('stream', true);
}
async function searching(T, on, stop) {
  const { guide, curiosity } = W, info = STOPS[stop]; if (!on || W.crater.stop !== stop) { place(stop); focus(view('stop'), 1); await fade(0); } else focus(view('stop')); state.clean = []; curiosity.act('Curious'); let ready = curiositySays(info.arrive); await T.wait(300);
  while (state.clean.length < 3) { const id = await T.pick([0, 1, 2].filter(i => !state.clean.includes(i)).map(i => stoneTarget(stop, i))); SOUND.key(); if (state.clean.length === 0) focus(view(narrow() ? 'stones' : 'stop')); ready = await zap(T, stop, +id.at(-1)); }
  await T.read(ready); curiosity.act('Curious'); quiet(); wubbo(info.ask); let left = [0, 1, 2]; state.tries = 0;
  for (;;) {
    const i = +(await T.pick(left.map(i => stoneTarget(stop, i)))).at(-1), r = answer(stop, i); state.tries++; SOUND.key(); label(stop, i, r.label, r.won ? '#17636a' : RED);
    if (r.won) { SOUND.win(); curiosity.act('Happy'); guide.feel('happy', 5000); if (state.tries === 1) state.right++; await T.read(curiositySays(r.say) + 700); break; }
    SOUND.fail(); curiosity.act('Surprised'); left = left.filter(k => k !== i); const ms = curiositySays(r.say); await T.wait(900); curiosity.act('Curious'); T.wait(ms).then(() => { if (W.moment === stop && left.length < 3 && targets.length) wubbo(info.ask); }).catch(() => {});
  }
  if (stop === 'lake') return lakeComes(T);
  wubbo(info.fact); await T.read(4600); wubbo(info.vision); await riverComes(T, stop); await T.read(2600);
  if (stop === 'stream') { guide.feel('happy'); wubbo(guess ? SAY.guessed[guess] : 'Mars did have rivers, long ago.'); await T.read(4200); }
  curiosity.tell(null, 'Stay'); wubbo(SAY.follow); await willing(T, 'Follow it!', 'water'); SOUND.fly(); await fade(1); T.check(); go(WAY[WAY.indexOf(stop) + 1], true);
}
async function drill(T) {
  const { curiosity, hole } = W, s = W.crater.stones.lake[1].mesh, from = V(0, 0, 0); curiosity.act('Working'); W.look = s.localToWorld(V(0, .3, 0)); curiositySays(STOPS.lake.fact); ray.set(from, s.localToWorld(V(.02, .20, 0)).normalize()); const hit = ray.intersectObject(s)[0]; SOUND.drill();
  if (hit) { const n = hit.face.normal.clone().transformDirection(s.matrixWorld).addScaledVector(flat(hit.point).normalize(), -1).normalize(); hole.position.copy(hit.point).addScaledVector(n, .022); hole.quaternion.setFromUnitVectors(V(0, 0, 1), n); await T.tween(1500, t => { hole.visible = true; hole.scale.setScalar(Math.max(.001, t)); if (Math.random() < .25) puff(hit.point, 1, .32, '#a9a7a2'); }, EASE.line); } W.look = null; await T.read(3600);
}
async function lakeComes(T) {
  const { guide, curiosity, crater } = W, front = crater.water.front, level = crater.water.level; await drill(T); curiosity.act('Happy'); quiet(); wubbo(STOPS.lake.vision); for (const t of W.tags) t.visible = false; murmur(.42, 4); SOUND.rush(); focus(view('sunset'), 2600); front.value = crater.place.along.lake - 30;
  await T.tween(9500, t => { level.value = mix(-3.7, crater.place.lake, 1 - (1 - t) ** 1.8); front.value = mix(crater.place.along.lake - 30, crater.place.along.lake + 9, clamp(t * 1.6)); crater.dusk(EASE.both(clamp((t - .15) / .85)), land); }, EASE.line); front.value = 999;
  await T.read(1500); guide.feel('happy'); wubbo(SAY.blue); await T.read(5200); go('stamp', true);
}
async function stamping(T, on) {
  const { page, stamp, wheel, mark, curiosity, guide } = W; if (!on) { place('lake'); W.crater.water.level.value = W.crater.place.lake; W.crater.water.front.value = 999; W.crater.dusk(1, land); murmur(.3, 2); W.crater.stones.lake.forEach(s => { s.dust.clean.value = 1.4; }); focus(view('page'), 1); await fade(0); } else focus(view('page'));
  curiosity.act('Greeting'); curiositySays(SAY.stamp); W.pageWords.draw(g => { words(g, 'MARS', 140, 52, 42, INK, { font: 'Righteous', weight: 400 }); g.fillStyle = INK; g.fillRect(40, 64, 200, 2); if (guess) { words(g, 'My guess: ' + (guess === 'yes' ? 'Yes' : 'No'), 140, 92, 17, '#17636a', { weight: 500 }); } LEARNED.forEach((l, i) => words(g, l, 140, 232 + i * 27, 22, INK)); if (state.right) words(g, `Right at once: ${state.right} of 3`, 140, 322, 15, '#17636a', { weight: 500 }); });
  mark.userData.cut.value = 0; stamp.visible = false; page.visible = true; const from = V(.1, -.95, -.55), to = V(.150, -.095, -.54); page.rotation.set(-.17, -.24, 0); await T.tween(620, t => page.position.lerpVectors(from, to, t), EASE.out); await T.read(1700);
  // The wheel rolls over the page, as fast as its track gets longer
  const R = .0385, at = (x, up) => { stamp.position.set(x, .024, R + .0045 + up); wheel.rotation.x = x / R; }; stamp.visible = true; SOUND.fly(); await T.tween(560, t => at(mix(-.42, -.13, t), .16 * (1 - t))); SOUND.stamp();
  await T.tween(1500, t => { at(mix(-.13, .13, t), 0); mark.userData.cut.value = t; }, EASE.line); mark.userData.cut.value = 1; await T.tween(420, t => at(mix(.13, .45, t), .14 * t)); stamp.visible = false; guide.feel('happy', 4000);
  wubbo(SAY.code); SOUND.morse(); await T.read(4200); curiosity.act('Working'); await T.read(curiositySays(SAY.beeps, 'beeps') + 500); wubbo(SAY.morse); await T.read(5000); wubbo(SAY.end); focus(view('end'), 1600); curiosity.tell(null, 'Stay');
  { const p = V(.46, -.33, -1.02); W.post.position.copy(p); W.post.rotation.y = -Math.atan2(p.x, -p.z) * .85; W.post.visible = true; SOUND.wood(); } T.tween(700, t => { page.position.lerpVectors(to, V(.02, -.36, -.62), t); page.rotation.x = -.22 - .55 * t; });
  for (;;) { const id = await T.pick([roverTarget(), { id: 'post', name: 'Back to space', hits: [W.post] }]); if (id === 'post') break; const [voice, text, mood] = STORY[state.heard++ % STORY.length]; curiosity.act(mood); if (narrow()) focus(NARROW.rover); const ms = curiositySays(text, voice); T.wait(ms).then(() => { if (narrow()) focus(NARROW.end); }).catch(() => {}); await T.wait(700); }
  SOUND.wood(); go('guess');
}

const MOMENTS = { guess: guessing, land: landing, meet: meeting, stream: (T, on) => searching(T, on, 'stream'), downstream: (T, on) => searching(T, on, 'downstream'), lake: (T, on) => searching(T, on, 'lake'), stamp: stamping };
async function go(id, on = false) { // on = the same place goes on, without a dark moment in between
  for (const k of Object.keys(MOMENTS)) $('go-' + k).toggleAttribute('aria-current', k === id); $('go-' + id).setAttribute('aria-current', 'step'); if (id !== 'meet' || !on) W.melting = null; const T = story(); W.moment = id;
  try { if (!on) { offer([]); await fade(1); T.check(); if (id === 'guess') { state.right = 0; state.heard = 0; } } await MOMENTS[id](T, on); } catch (e) { if (e !== STOP) { console.error(e); throw e; } }
}

// --- Pointing, looking around and drawing ---------------------------------------------------------------------------------------------------------------------------
const aim = e => { const r = canvas.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camera); };
canvas.addEventListener('pointerdown', e => { wake(); drag = { x: e.clientX, y: e.clientY, turn, tilt }; moved = 0; try { canvas.setPointerCapture(e.pointerId); } catch {} });
canvas.addEventListener('pointermove', e => { if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; moved = Math.max(moved, Math.hypot(dx, dy)); if (moved > 7) { canvas.classList.add('drag'); const k = camera.fov / canvas.clientHeight; turn = drag.turn - dx * k; tilt = clamp(drag.tilt + dy * k, -70, 70); } } else if (e.pointerType === 'mouse') { aim(e); setOver(find()); } });
canvas.addEventListener('pointerup', e => { drag = null; canvas.classList.remove('drag'); if (moved > 7) return; aim(e); const t = find(); if (t) t.act(); else skip?.(); });
canvas.addEventListener('pointercancel', () => { drag = null; canvas.classList.remove('drag'); });
canvas.addEventListener('keydown', e => { const k = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key]; if (k) { turn += k[0]; tilt = clamp(tilt + k[1], -70, 70); e.preventDefault(); } else if (e.key === ' ' || e.key === 'Enter') { skip?.(); e.preventDefault(); } });
for (const k of Object.keys(MOMENTS)) $('go-' + k).addEventListener('click', () => { wake(); go(k); });
$('sound').addEventListener('click', () => { sound.on = !sound.on; $('sound').setAttribute('aria-pressed', sound.on); if (sound.on) { wake(); SOUND.beep(); } else { hush(); murmur(0, .2); } });

let last = 0; const zero = V(0, 0, 0), eyes = V(0, 0, 0);
function step(t) {
  const dt = Math.min(.1, (t - last) / 1000); last = t; time.value += dt; runTweens(dt);
  if (W) {
    W.guide.update(time.value); W.melting?.(); W.evening(W.crater.shared.evening.value); if (!calm) W.globe.rotation.y += dt * .03;
    if (scene === land) {
      const from = renderer.xr.isPresenting ? camera.getWorldPosition(eyes) : zero; W.crater.update(dt, from, calm); W.curiosity.update(dt, W.look || from); W.guide.robot.updateWorldMatrix(true, true); W.screen.update();
      W.steam.forEach((s, i) => { const t = (time.value * .45 + i / 12) % 1, on = W.mug.visible ? W.smoke.mug : 0; s.visible = on > .02; s.position.set(.012 * Math.sin(i * 5 + t * 3), .075 + .16 * t, .012 * Math.cos(i * 3 + t * 2)); s.scale.setScalar(.03 + .10 * t); s.material.opacity = .30 * on * Math.min(1, t * 5) * (1 - t); });
    }
  }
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
      for (const i of [0, 1]) { const c = renderer.xr.getController(i); if (c.userData.on) continue; c.userData.on = true; const beam = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(0, 0, -.05), V(0, 0, -3)]), new THREE.LineBasicMaterial({ color: '#f6ddb0', transparent: true, opacity: .5 })); c.add(beam); scene.add(c); c.userData.follow = setInterval(() => { if (c.parent !== scene) scene.add(c); }, 200); c.addEventListener('select', () => { c.updateWorldMatrix(true, false); ray.set(c.getWorldPosition(V(0, 0, 0)), V(0, 0, -1).transformDirection(c.matrixWorld)); const t = find(); if (t) t.act(); else skip?.(); }); }
    } catch (e) { caption('Headset', 'It could not start: ' + e.message); }
  });
}).catch(() => {});

build().then(w => { W = w; window.trip = { W, go, clock, state, targets: () => targets, act: id => targets.find(t => t.id === id)?.act(), look: (y, p, s, h = 20) => { yaw = y; pitch = p; span = s; high = h; turn = tilt = 0; }, renderer, step, camera, got: () => got, tween, THREE, land, find: (x, y) => { ray.setFromCamera(new THREE.Vector2(x, y), camera); return find()?.id; } }; renderer.setAnimationLoop(step); $('bar').style.width = '100%'; $('load').remove(); for (const k of Object.keys(MOMENTS)) $('go-' + k).disabled = false; const id = location.hash.slice(1); go(MOMENTS[id] ? id : 'guess'); }).catch(e => { console.error(e); $('wait').textContent = e.message + '. Check your connection and load the page again.'; });
