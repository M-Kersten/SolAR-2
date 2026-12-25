// Tools for the scene: loading with real progress, print on objects, keys, sound, Wubbo and his screen. From Docs/Trips/Venus/page/kit.js.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z), DEG = Math.PI / 180;
export const mix = (a, b, t) => a + (b - a) * t, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const look = (yaw, pitch, far = 1) => V(Math.sin(yaw * DEG) * Math.cos(pitch * DEG), Math.sin(pitch * DEG), -Math.cos(yaw * DEG) * Math.cos(pitch * DEG)).multiplyScalar(far);
export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const EASE = { out: t => 1 - (1 - t) ** 3, both: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, line: t => t, pop: t => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2 };
export const clock = { speed: 1 };
const running = new Set();
export const tween = (ms, step, ease = EASE.both) => new Promise(done => running.add({ age: 0, ms: calm ? 1 : ms, step, ease, done }));
export const delay = ms => new Promise(done => running.add({ age: 0, ms, step() {}, ease: EASE.line, done }));
export function runTweens(dt) { for (const i of [...running]) { i.age += dt * 1000 * clock.speed; const k = clamp(i.age / i.ms); i.step(i.ease(k)); if (k === 1) { running.delete(i); i.done(); } } }

// --- Loading -------------------------------------------------------------------------------------------------------------
export async function bytes(path, tick) {
  for (let turn = 0; ; turn++) { // A bad connection gets three chances
    let sum = 0;
    try {
      const r = await fetch(path); if (!r.ok) throw new Error('Could not load ' + path);
      if (!r.body) return await r.blob();
      const reader = r.body.getReader(), parts = [];
      for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); sum += value.length; tick?.(value.length); }
      return new Blob(parts);
    } catch (e) { tick?.(-sum); if (turn === 2) throw new Error('Could not load ' + path); await new Promise(r => setTimeout(r, 400 * (turn + 1))); }
  }
}
export const FLIPPED = new THREE.Vector2(1, -1); // For models without tangents: three.js then works out the green direction from the picture, and a glTF picture is upside down
const small = Math.min(screen.width, screen.height) < 500; // A phone gets smaller pictures, or it runs out of memory
export async function picture(path, tick, { colour = true, flip = false } = {}) {
  const url = URL.createObjectURL(await bytes(path, tick)); let img = new Image(); img.src = url; await img.decode();
  if (small && img.width > 1100) { const c = document.createElement('canvas'); c.width = img.width / 2; c.height = img.height / 2; c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); img = c; }
  const t = new THREE.Texture(img); t.flipY = flip; t.colorSpace = colour ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.needsUpdate = true; t.userData.url = url; return t;
}
const loader = new GLTFLoader();
export const model = async (path, tick) => (await loader.parseAsync(await (await bytes(path, tick)).arrayBuffer(), '')).scene;
export async function worn(name, glb, tick) {
  const [scene, map, normalMap, surface] = await Promise.all([model(glb, tick), picture(name + '-color.jpg', tick), picture(name + '-normal.jpg', tick, { colour: false }), picture(name + '-surface.jpg', tick, { colour: false })]);
  const material = new THREE.MeshStandardMaterial({ map, normalMap, normalScale: FLIPPED, roughnessMap: surface, metalnessMap: surface, aoMap: surface, roughness: 1, metalness: 1 });
  return { scene, material, get(part, own = false) { const m = scene.getObjectByName(part)?.clone(); if (!m) throw new Error('No part ' + part); m.material = own ? material.clone() : material; m.position.set(0, 0, 0); m.castShadow = m.receiveShadow = true; return m; } };
}

export const time = { value: 0 };

// --- Print: letters lose small bits of ink ---------------------------------------------------------------------------------------
const grain = Float32Array.from({ length: 97 * 97 }, () => Math.random());
function wearOff(g, w, h, amount) {
  const d = g.getImageData(0, 0, w, h), n = 97;
  const at = (x, y) => { const i = x | 0, j = y | 0, u = x - i, v = y - j, q = (p, r) => grain[(r % n) * n + p % n]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; };
  for (let i = 3; i < d.data.length; i += 4) if (d.data[i]) { const p = (i - 3) / 4, x = p % w, y = p / w | 0; d.data[i] *= clamp((.55 * at(x / 2.6, y / 2.6) + .45 * at(x / 11, y / 11) - amount) / .07 + .5); }
  g.putImageData(d, 0, 0);
}
/** A sheet of print, in millimetres. draw(g) can be given again and again. */
export function print(w, h, { wear = .2, scale = 4, rough = .8 } = {}) {
  const c = document.createElement('canvas'); c.width = Math.round(w * scale); c.height = Math.round(h * scale);
  const g = c.getContext('2d', { willReadFrequently: true }), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w / 1000, h / 1000), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: rough, polygonOffset: true, polygonOffsetFactor: -2 })); m.receiveShadow = true;
  m.draw = draw => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.scale(scale, scale); draw?.(g); g.setTransform(1, 0, 0, 1, 0, 0); if (wear) wearOff(g, c.width, c.height, wear); t.needsUpdate = true; return m; };
  return m;
}
export function words(g, text, x, y, size, colour, { font = 'Poppins', weight = 700, align = 'center' } = {}) { g.font = `${weight} ${size}px ${font}`; g.fillStyle = colour; g.textAlign = align; g.fillText(text, x, y); }
/** Breaks a sentence into lines of about the same length that fit, and draws them in the middle of a box. */
export function paragraph(g, text, x, y, width, height, sizes, colour, opt = {}) {
  for (const size of sizes) {
    g.font = `${opt.weight || 700} ${size}px ${opt.font || 'Poppins'}`; const all = text.split(' ');
    for (let count = 1; count <= 6; count++) {
      let best = null; const total = g.measureText(text).width / count;
      for (const slack of [1, 1.08, 1.18, 1.3, 1.5]) { const lines = ['']; for (const w of all) { const t = (lines.at(-1) + ' ' + w).trim(); if (g.measureText(t).width > Math.min(width, total * slack) && lines.at(-1)) lines.push(w); else lines[lines.length - 1] = t; } if (lines.length <= count && lines.every(l => g.measureText(l).width <= width)) { best = lines; break; } }
      if (!best) continue; const step = size * 1.26; if (best.length * step > height) break;
      best.forEach((l, i) => words(g, l, x, y + (i - (best.length - 1) / 2) * step + size * .35, size, colour, opt)); return best.length;
    }
  }
}

// --- Sound: recordings of the game, and noise and tones for the rest --------------------------------------------------------------
let audio = null; export const sound = { on: true }; const records = {}, VOICES = ['visitor', 'girl', 'name', 'birthday', 'thanks', 'good', 'beeps', 'sputnik', 'russian', 'venera'];
export function wake() {
  if (!audio) { audio = new (window.AudioContext || window.webkitAudioContext)(); for (const [n, path] of [...['Key', 'Wood', 'Unroll', 'Roll_Up', 'Ticket', 'Tag', 'Lamp'].map(n => [n, `sounds/${n}.wav`]), ...VOICES.map(n => [n, `voices/${n}.mp3`])]) fetch(path).then(r => r.arrayBuffer()).then(b => audio.decodeAudioData(b)).then(b => { records[n] = b; }).catch(() => {}); }
  if (audio.state === 'suspended') audio.resume();
}
let voice = null; export function hush() { try { voice?.stop(); } catch {} voice = null; }
/** One of the recorded sentences. Gives back how long it takes, in milliseconds, or 0 when it can't be heard. */
export function speak(name) { hush(); if (!audio || !sound.on || !records[name]) return 0; const s = audio.createBufferSource(), g = audio.createGain(); s.buffer = records[name]; g.gain.value = .95; s.connect(g).connect(audio.destination); s.start(); voice = s; return s.buffer.duration * 1000; }
/** Running water: noise that goes on, softer or louder. */
let brook = null; export function murmur(volume, seconds = 2) {
  if (!audio) return; if (!brook) { if (!volume) return; const rate = audio.sampleRate, b = audio.createBuffer(1, rate * 4, rate), d = b.getChannelData(0); let low = 0; for (let i = 0; i < d.length; i++) { low += ((Math.random() * 2 - 1) - low) * .11; d[i] = low * (2.2 + 1.1 * Math.sin(i / rate * 9.4) * Math.sin(i / rate * 23.6)); } const s = audio.createBufferSource(), f = audio.createBiquadFilter(), g = audio.createGain(); s.buffer = b; s.loop = true; f.type = 'highpass'; f.frequency.value = 260; g.gain.value = 0; s.connect(f).connect(g).connect(audio.destination); s.start(); brook = g; }
  brook.gain.cancelScheduledValues(audio.currentTime); brook.gain.setTargetAtTime(sound.on ? volume : 0, audio.currentTime, seconds / 3);
}
export function play(name, volume = .6, rate = 1) { if (!audio || !sound.on || !records[name]) return; const s = audio.createBufferSource(), g = audio.createGain(); s.buffer = records[name]; s.playbackRate.value = rate; g.gain.value = volume; s.connect(g).connect(audio.destination); s.start(); }
export function noise(seconds, from, to, volume, delay = 0) {
  if (!audio || !sound.on) return; const rate = audio.sampleRate, b = audio.createBuffer(1, rate * seconds, rate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / d.length) ** .6;
  const s = audio.createBufferSource(), f = audio.createBiquadFilter(), g = audio.createGain(), at = audio.currentTime + delay; s.buffer = b; f.type = 'bandpass'; f.Q.value = .8; g.gain.value = volume; f.frequency.setValueAtTime(from, at); f.frequency.exponentialRampToValueAtTime(to, at + seconds); s.connect(f).connect(g).connect(audio.destination); s.start(at);
}
export function tone(pitch, volume, length = .14, delay = 0, bend = .5, type = 'triangle') { if (!audio || !sound.on) return; const o = audio.createOscillator(), g = audio.createGain(), at = audio.currentTime + delay; o.type = type; o.frequency.setValueAtTime(pitch, at); o.frequency.exponentialRampToValueAtTime(pitch * bend, at + length); g.gain.setValueAtTime(volume, at); g.gain.exponentialRampToValueAtTime(.0008, at + length); o.connect(g).connect(audio.destination); o.start(at); o.stop(at + length + .02); }
export const SOUND = {
  key: () => play('Key', .7), wood: () => play('Wood', .5), fly: () => noise(.45, 500, 1500, .12), off: () => noise(.35, 1300, 500, .10),
  roll: on => play(on ? 'Unroll' : 'Roll_Up', .45), paper: () => play('Ticket', .5), fail: () => { tone(300, .14, .24, 0, .62); tone(215, .12, .34, .18, .6); }, bubble: () => tone(380 + 500 * Math.random(), .07, .07, 0, 1.8, 'sine'), hiss: () => noise(1.4, 5200, 3800, .05), ice: () => { for (let i = 0; i < 5; i++) tone(1500 + 700 * Math.random(), .07, .08, i * .07, .8); },
  laser: () => { tone(190, .10, 1.25, 0, 1.5, 'sawtooth'); tone(1240, .035, 1.25, 0, 1.12, 'sine'); }, puff: () => noise(.8, 1900, 260, .5), drill: () => { for (let i = 0; i < 9; i++) noise(.16, 420, 700, .32, i * .17); tone(92, .3, 1.6, 0, 1.12, 'sawtooth'); }, rush: () => noise(3.4, 260, 1700, .34),
  stamp: () => { noise(1.1, 300, 520, .3); for (let i = 0; i < 9; i++) tone(120, .22, .05, i * .115); }, beep: () => { tone(620, .06, .07, 0, 1.2, 'square'); tone(880, .05, .08, .08, 1.1, 'square'); }, rover: () => { tone(520, .05, .10, 0, 1.4, 'triangle'); tone(760, .05, .09, .11, .8, 'triangle'); tone(640, .05, .13, .21, 1.3, 'triangle'); },
  morse: () => { let at = 0; for (const c of '.--- .--. .-..') { if (c === ' ') { at += .16; continue; } const l = c === '-' ? .19 : .07; tone(740, .10, l, at, 1, 'sine'); at += l + .06; } }, win: () => [523, 659, 784, 1047].forEach((p, i) => tone(p, .16, .5, i * .11, 1, 'sine')),
};

// --- A machine key: the only thing that you press ------------------------------------------------------------------------------------
export function machineKey(props, kind, text, scale = 1, shade = 1) {
  const g = new THREE.Group(), cap = new THREE.Group(), m = props.get(kind === 'forward' ? 'KeyLand' : 'KeyBack', true), p = print(200, 60, { wear: .16 }), hit = new THREE.Mesh(new THREE.BoxGeometry(.225, .085, .05), new THREE.MeshBasicMaterial({ visible: false }));
  p.position.z = .0216; cap.add(m, p); g.add(cap, hit); g.scale.setScalar(scale); hit.position.z = .012;
  const key = { group: g, hit, text, ready: true, set(t) { key.text = t; p.draw(c => paragraph(c, t, 100, 30, 176, 54, [27, 24, 21], '#1d2a29')); }, hover(on) { key.over = on; key.rest(); }, rest() { cap.position.z = key.ready ? 0 : -.010; m.material.color.setScalar(shade * (!key.ready ? .42 : key.over ? 1.28 : 1)); m.material.emissive.set(key.over && key.ready ? '#2a1408' : '#000'); p.material.opacity = key.ready ? 1 : .55; },
    async press() { SOUND.key(); await tween(70, t => { cap.position.z = -.013 * t; }, EASE.out); await tween(130, t => { cap.position.z = -.013 * (1 - t); }, EASE.out); } };
  key.set(text); return key;
}

// --- The guide -----------------------------------------------------------------------------------------------------------------------
const MOODS = { neutral: [[10.4, 0, 5.8, 7.8], [20, 0, -20, 0], [-10.4, 0, 5.8, 7.8], [20, 0, -20, 0]], happy: [[10.4, .5, 7, 7], [20, 0, -9.5, 11], [-10.4, .5, 7, 7], [20, 0, -9.5, 11]], surprised: [[10.8, .6, 7, 9.2], [20, 0, -20, 0], [-10.8, .6, 7, 9.2], [20, 0, -20, 0]] };
export async function makeGuide(tick) {
  const [bot, map, mask, normalMap] = await Promise.all([model('mascot.glb', tick), picture('mascot-color.webp', tick), picture('mascot-mask.webp', tick, { colour: false }), picture('mascot-normal.webp', tick, { colour: false })]);
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(mask.image, 0, 0, 1024, 1024); const source = g.getImageData(0, 0, 1024, 1024);
  const channel = change => { const k = document.createElement('canvas'); k.width = k.height = 1024; const q = k.getContext('2d'), d = q.createImageData(1024, 1024); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = change(source.data[i], source.data[i + 1], source.data[i + 2]); d.data[i + 3] = 255; } q.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(k); t.flipY = false; return t; };
  const glow = new THREE.Color(.35, .85, 1), eyes = { voice: { value: 0 }, glow: { value: glow } }; for (const k of ['eyeL', 'lidL', 'eyeR', 'lidR']) eyes[k] = { value: new THREE.Vector4() };
  const shell = new THREE.MeshStandardMaterial({ map, normalMap, normalScale: FLIPPED, roughnessMap: channel((r, g) => 255 - g), aoMap: channel(r => r), emissiveMap: channel((r, g, b) => b), emissive: glow, roughness: 1 });
  shell.onBeforeCompile = s => {
    Object.assign(s.uniforms, eyes);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1;\nvarying vec2 vFace;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvFace = vec2(uv1.x, 1. - uv1.y);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 vFace; uniform vec4 eyeL, lidL, eyeR, lidR; uniform float voice; uniform vec3 glow;
      vec2 eyeEdge(vec2 p, vec4 eye, vec4 lid) { p -= eye.xy; vec2 s = p / eye.zw; float size = length(s), whole = size * (size - 1.) / max(length(s / eye.zw), 1e-3); return vec2(max(whole, max(p.y - lid.x - lid.y * p.x, lid.z + lid.w * (1. - s.x * s.x) - p.y)), whole); }
      vec2 eyesEdge(vec2 p) { return min(eyeEdge(p, eyeL, lidL), eyeEdge(p, eyeR, lidR)); }`).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if (vFace.x > -500.) {
        vec2 size = fwidth(vFace); float pixel = max(max(size.x, size.y), 1e-4), detail = 1. - smoothstep(.32, .58, pixel);
        vec2 middle = floor(vFace) + .5, corner = abs(vFace - middle) - .22; float side = length(max(corner, 0.)) + min(max(corner.x, corner.y), 0.) - .19;
        float led = mix(.64, clamp(.5 - side / pixel, 0., 1.), detail); vec2 here = eyesEdge(vFace);
        float edge = mix(here.x, eyesEdge(middle).x, detail), lit = clamp(.5 - edge / max(pixel, 1.), 0., 1.), core = clamp(-edge * .16, 0., 1.);
        totalEmissiveRadiance += mix(glow, vec3(1.), .10 + core * .38) * lit * (led * .85 + .22) + glow * exp(-max(here.y, 0.) * .42 - max(here.x, 0.) * .16) * .08;
      }`);
  };
  const robot = new THREE.Group(), body = new THREE.Group(), inner = new THREE.Group(); robot.add(body); body.add(inner); inner.add(bot); body.scale.setScalar(.2); inner.position.set(.02, -.538, -.255);
  let face; bot.traverse(o => { if (o.isSkinnedMesh) { face = o; o.material = shell; o.frustumCulled = false; o.castShadow = o.receiveShadow = true; } }); const icon = bot.getObjectByName('Mascot_Icon'); if (icon) icon.visible = false;
  const arm = { L: bot.getObjectByName('Arm_L'), R: bot.getObjectByName('Arm_R') }, head = bot.getObjectByName('Head'), rest = { L: arm.L.quaternion.clone(), R: arm.R.quaternion.clone(), head: head.quaternion.clone() };
  const pose = (side, x, y, z) => new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0).applyQuaternion(rest[side]), V(x, y, z).normalize()).multiply(rest[side]);
  const feel = (name, v) => { const i = face.morphTargetDictionary[name]; if (i !== undefined) face.morphTargetInfluences[i] = v; };
  const guide = { robot, body, arm, mood: 'neutral', POSE: { down: { L: pose('L', .32, -.95, .1), R: pose('R', -.32, -.95, .1) }, hold: pose('L', .93, .42, .12), offer: pose('L', .82, .05, .62), sign: pose('R', -.93, .3, .3), wave: pose('L', .55, .85, .2), point: pose('L', .97, .1, -.2), give: pose('R', -.62, .02, .78), show: pose('R', .55, .15, .82) },
    hand(side) { robot.updateWorldMatrix(true, true); return arm[side].localToWorld(V(side === 'L' ? .03 : -.03, .245, .055)); },
    turn(side, to, ms = 300) { const from = arm[side].quaternion.clone(); return tween(ms, t => arm[side].quaternion.slerpQuaternions(from, to, t)); },
    feel(mood, ms = 2500) { guide.mood = mood; clearTimeout(guide.later); guide.later = setTimeout(() => { guide.mood = 'neutral'; }, ms); },
    update(s) { const blink = s % 3.7 < .13 ? .12 : 1; ['eyeL', 'lidL', 'eyeR', 'lidR'].forEach((k, i) => { const v = MOODS[guide.mood][i]; eyes[k].value.set(v[0], v[1], v[2], i % 2 ? v[3] : v[3] * blink); }); if (!calm) { body.position.y = .005 * Math.sin(s * 1.7); head.quaternion.copy(rest.head).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(.04 * Math.sin(s * .9), 0, .05 * Math.sin(s * .7)))); feel('ScarfSway', .5 + .5 * Math.sin(s * 1.3)); } } };
  return guide;
}


// --- The LED screen that rolls out of his backpack: sizes, places and light as in RollOutScreen.cs and RobotScreen.shader ------------------------
const SHEET = [.42, .194, .168], LEDS = [160, 64], ARM = .072;
export async function makeScreen(guide, tick) {
  const [parts, map, surface] = await Promise.all([model('screen.glb', tick), picture('screen-color.webp', tick), picture('screen-surface.webp', tick, { colour: false })]), metal = new THREE.MeshStandardMaterial({ map, roughnessMap: surface, metalnessMap: surface, aoMap: surface, roughness: 1, metalness: 1 });
  const part = name => { const m = parts.getObjectByName(name).clone(); m.material = metal; m.castShadow = true; m.position.set(0, 0, 0); return m; }, page = () => { const c = document.createElement('canvas'); c.width = LEDS[0] * 4; c.height = LEDS[1] * 4; const t = new THREE.CanvasTexture(c); t.flipY = true; return { g: c.getContext('2d'), t }; };
  let now = page(), old = page(); const u = { words: { value: now.t }, before: { value: old.t }, wipe: { value: 1 }, open: { value: 0 } };
  const sheet = parts.getObjectByName('ScreenSheet').clone(); sheet.position.set(0, 0, 0); sheet.castShadow = true;
  sheet.material = new THREE.ShaderMaterial({ side: THREE.DoubleSide, toneMapped: false, uniforms: u, vertexShader: 'varying vec2 at; uniform float open; void main() { at = vec2(1. - (1. - position.x / .42) * open, -position.z / .194 + .5); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `
    varying vec2 at; uniform sampler2D words, before; uniform float wipe;
    void main() {
      vec2 metres = at * vec2(${SHEET[0]}, ${SHEET[1]}); float edge = ${((SHEET[1] - SHEET[2]) / 2).toFixed(4)}; vec2 p = vec2(at.x, (metres.y - edge) / ${SHEET[2]}) * vec2(${LEDS[0]}., ${LEDS[1]}.); vec3 c;
      if (!gl_FrontFacing) c = vec3(.40, .22, .08) * .4;
      else if (p.y < 0. || p.y > ${LEDS[1]}.) { float x = fract(metres.x / .014); c = mix(vec3(.026, .046, .150), vec3(.50, .42, .30) * .6, step(min(x, 1. - x), .04)); }
      else {
        vec2 size = fwidth(p), led = floor(p) + .5, off = abs(p - led); float pixel = max(size.x, size.y), sharp = 1. - smoothstep(.35, .75, pixel), dot_ = mix(.62, smoothstep(.47, .47 - max(pixel, .08), length(max(off - .16, 0.)) + .16), sharp);
        vec2 here = mix(p, led, sharp) / vec2(${LEDS[0]}., ${LEDS[1]}.); float front = wipe * ${LEDS[0] + 12}., isNew = clamp(front - p.x, 0., 1.), ink = mix(texture2D(before, here).r, texture2D(words, here).r, isNew), column = clamp(1. - abs(front - 1.5 - p.x) / 2., 0., 1.) * step(wipe, .999) * .55, on = max(smoothstep(.2, .7, ink), column);
        c = vec3(.016, .026, .028) * (1. + dot_ * .9) + mix(vec3(1., .80, .50), vec3(1., .97, .90), .25) * on * (dot_ * .92 + .10);
      }
      gl_FragColor = vec4(c, 1.);
      #include <colorspace_fragment>
    }` });
  const place = new THREE.Group(), drum = new THREE.Group(), booms = part('ScreenBooms'), bar = part('ScreenBar'), upper = part('ScreenArm'), lower = part('ScreenArm'), hanger = new THREE.Group(); drum.add(part('ScreenDrum'), sheet, booms, bar, hanger); hanger.position.set(SHEET[0] / 2, 0, 0); hanger.add(part('ScreenHooks')); place.add(drum, upper, lower);
  let rolling = 0; const screen = { place, drum, hanger, hit: sheet, on: false, text: '', open: 0, robot: V(-.236, -.042, .03),
    /** The sheet rolls out, or back. */
    roll(on, ms = on ? 800 : 420) { if (screen.on === on) return Promise.resolve(); screen.on = on; if (ms > 1) SOUND.roll(on); if (on) { u.wipe.value = 0; old.g.fillStyle = '#000'; old.g.fillRect(0, 0, 640, 256); old.t.needsUpdate = true; } const from = screen.open, me = ++rolling; return tween(ms, t => { if (me === rolling) screen.open = mix(from, on ? 1 : 0, t); }, EASE.line); },
    /** Away at once, for the start of a moment. */
    away() { rolling++; screen.on = false; screen.open = 0; },
    say(text) { const later = !screen.on; if (later) screen.roll(true); else { [now, old] = [old, now]; u.words.value = now.t; u.before.value = old.t; } const { g } = now; g.fillStyle = '#000'; g.fillRect(0, 0, 640, 256); paragraph(g, text, 320, 128, 616, 252, [76, 70, 64, 58, 52, 46], '#fff', { weight: 700 }); now.t.needsUpdate = true; u.wipe.value = 0; tween(later ? 1100 : 450, t => { u.wipe.value = later ? clamp((t - .6) / .4) : t; }, EASE.line); },
    update() {
      const smooth = t => t * t * (3 - 2 * t), swing = smooth(clamp(screen.open / .34)), open = smooth(clamp((screen.open - .34) / .66)), s = Math.max(open, .001); u.open.value = s; sheet.scale.set(s, s, 1); booms.scale.set(s, s, 1); bar.position.x = mix(.017, SHEET[0], open); hanger.visible = open > .98;
      const back = guide.body.localToWorld(V(0, .10, -.30)); place.updateWorldMatrix(true, false); const rest = place.worldToLocal(back.clone()), size = mix(.55, 1, swing); drum.position.lerpVectors(rest, V(-.124, 0, 0), swing); drum.rotation.set(0, 0, mix(-42 * DEG, 0, swing)); drum.scale.setScalar(size); drum.visible = upper.visible = lower.visible = true;
      const shoulder = rest.clone().add(V(.024, .01, .004)), wrist = drum.position.clone().add(V(0, 0, -.02)), half = wrist.clone().sub(shoulder).multiplyScalar(.5), length = Math.max(ARM, half.length()), down = V(0, -1, 0).projectOnPlane(half.clone().normalize()).normalize(), elbow = shoulder.clone().add(half).addScaledVector(down, Math.sqrt(Math.max(0, length * length - half.lengthSq())));
      for (const [m, a, b] of [[upper, shoulder, elbow], [lower, elbow, wrist]]) { m.position.copy(a); m.quaternion.setFromUnitVectors(V(1, 0, 0), b.clone().sub(a).normalize()); m.scale.set(length / ARM, 1, 1); }
    } };
  return screen;
}
