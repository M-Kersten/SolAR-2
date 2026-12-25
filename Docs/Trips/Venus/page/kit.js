// Tools for the scene: loading with real progress, the painted place, print on objects, keys, sound and the guide.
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
  const r = await fetch(path); if (!r.ok) throw new Error('Could not load ' + path);
  if (!r.body) return r.blob();
  const reader = r.body.getReader(), parts = [];
  for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); tick?.(value.length); }
  return new Blob(parts);
}
export async function picture(path, tick, { colour = true, flip = false } = {}) {
  const url = URL.createObjectURL(await bytes(path, tick)), img = new Image(); img.src = url; await img.decode();
  const t = new THREE.Texture(img); t.flipY = flip; t.colorSpace = colour ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.needsUpdate = true; t.userData.url = url; return t;
}
const loader = new GLTFLoader();
export const model = async (path, tick) => (await loader.parseAsync(await (await bytes(path, tick)).arrayBuffer(), '')).scene;
export async function worn(name, glb, tick) {
  const [scene, map, normalMap, surface] = await Promise.all([model(glb, tick), picture(name + '-color.jpg', tick), picture(name + '-normal.jpg', tick, { colour: false }), picture(name + '-surface.jpg', tick, { colour: false })]);
  const material = new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap: surface, metalnessMap: surface, aoMap: surface, roughness: 1, metalness: 1 });
  return { scene, material, get(part, own = false) { const m = scene.getObjectByName(part)?.clone(); if (!m) throw new Error('No part ' + part); m.material = own ? material.clone() : material; m.position.set(0, 0, 0); m.castShadow = m.receiveShadow = true; return m; } };
}

// --- The painted place: a picture of 360 degrees, laid over simple shapes from the place of the eyes -----------------------------
export const time = { value: 0 };
export function painted(map, { side = THREE.FrontSide, clouds = 0 } = {}) {
  map.wrapS = THREE.RepeatWrapping;
  return new THREE.ShaderMaterial({
    side, toneMapped: false, depthWrite: side !== THREE.BackSide, uniforms: { time, map: { value: map }, clouds: { value: clouds } },
    vertexShader: 'varying vec3 at; void main() { vec4 w = modelMatrix * vec4(position, 1.); at = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform sampler2D map; uniform float time, clouds; varying vec3 at;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
      float layers(vec2 p) { return .5 * noise(p) + .25 * noise(p * 2.1 + 5.) + .15 * noise(p * 4.3 + 9.) + .1 * noise(p * 8.7 + 2.); }
      void main() {
        vec3 d = normalize(at); vec2 uv = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / 3.14159265 + .5), dx = dFdx(uv), dy = dFdy(uv);
        dx.x -= floor(dx.x + .5); dy.x -= floor(dy.x + .5);
        vec3 c = textureGrad(map, uv, dx, dy).rgb;
        if (clouds > 0. && d.y > 0.) c *= 1. + clouds * smoothstep(.02, .35, d.y) * (.62 * layers(d.xz / (d.y + .24) * 1.5 + vec2(time * .022, time * .010)) - .31);
        gl_FragColor = vec4(c, 1.);
        #include <colorspace_fragment>
      }`,
  });
}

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
let audio = null; export const sound = { on: true }; const records = {};
export function wake() {
  if (!audio) { audio = new (window.AudioContext || window.webkitAudioContext)(); for (const n of ['Key', 'Wood', 'Unroll', 'Ticket', 'Tag', 'Lamp']) fetch(`sounds/${n}.wav`).then(r => r.arrayBuffer()).then(b => audio.decodeAudioData(b)).then(b => { records[n] = b; }).catch(() => {}); }
  if (audio.state === 'suspended') audio.resume();
}
export function play(name, volume = .6, rate = 1) { if (!audio || !sound.on || !records[name]) return; const s = audio.createBufferSource(), g = audio.createGain(); s.buffer = records[name]; s.playbackRate.value = rate; g.gain.value = volume; s.connect(g).connect(audio.destination); s.start(); }
export function noise(seconds, from, to, volume, delay = 0) {
  if (!audio || !sound.on) return; const rate = audio.sampleRate, b = audio.createBuffer(1, rate * seconds, rate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / d.length) ** .6;
  const s = audio.createBufferSource(), f = audio.createBiquadFilter(), g = audio.createGain(), at = audio.currentTime + delay; s.buffer = b; f.type = 'bandpass'; f.Q.value = .8; g.gain.value = volume; f.frequency.setValueAtTime(from, at); f.frequency.exponentialRampToValueAtTime(to, at + seconds); s.connect(f).connect(g).connect(audio.destination); s.start(at);
}
export function tone(pitch, volume, length = .14, delay = 0, bend = .5, type = 'triangle') { if (!audio || !sound.on) return; const o = audio.createOscillator(), g = audio.createGain(), at = audio.currentTime + delay; o.type = type; o.frequency.setValueAtTime(pitch, at); o.frequency.exponentialRampToValueAtTime(pitch * bend, at + length); g.gain.setValueAtTime(volume, at); g.gain.exponentialRampToValueAtTime(.0008, at + length); o.connect(g).connect(audio.destination); o.start(at); o.stop(at + length + .02); }
export const SOUND = {
  key: () => play('Key', .7), wood: () => play('Wood', .5), fly: () => noise(.45, 500, 1500, .12), off: () => noise(.35, 1300, 500, .10),
  clang: () => { for (const [p, v, l] of [[420, .25, .5], [1130, .12, .4], [2650, .06, .3]]) tone(p, v, l, 0, .98, 'sine'); noise(.04, 3000, 1500, .4); }, cloth: () => noise(.28, 700, 1500, .22), foil: () => { for (let i = 0; i < 5; i++) noise(.05, 4000 + 900 * i, 6000, .14, i * .055); }, ice: () => { for (let i = 0; i < 4; i++) tone(1500 + 500 * Math.random(), .09, .07, i * .06, .8); },
  tick: () => tone(1700, .05, .025), bell: () => { for (const [p, v, l] of [[2093, .28, 1.5], [4210, .12, .9], [6320, .05, .5]]) tone(p, v, l, 0, 1, 'sine'); },
  crush: () => { noise(.5, 700, 140, .7); tone(95, .7, .5, 0, .5); tone(230, .3, .22, .08, .4, 'square'); }, fail: () => { tone(300, .18, .28, 0, .55); tone(215, .16, .4, .2, .5); }, drip: () => tone(700, .12, .09, 0, 1.7, 'sine'), hiss: () => noise(1.6, 5200, 3800, .06),
  stamp: () => { tone(120, .9, .14); noise(.05, 900, 400, .8); tone(74, .6, .22); }, beep: () => { tone(620, .06, .07, 0, 1.2, 'square'); tone(880, .05, .08, .08, 1.1, 'square'); }, venera: () => { tone(300, .08, .09, 0, 1.3, 'square'); tone(410, .07, .12, .1, .8, 'square'); }, win: () => [523, 659, 784, 1047].forEach((p, i) => tone(p, .16, .5, i * .11, 1, 'sine')),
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
  const [bot, map, mask, normalMap] = await Promise.all([model('mascot.glb', tick), picture('Mascot_BaseColor.png', tick), picture('Mascot_Mask.png', tick, { colour: false }), picture('Mascot_Normal.jpg', tick, { colour: false })]);
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(mask.image, 0, 0, 1024, 1024); const source = g.getImageData(0, 0, 1024, 1024);
  const channel = change => { const k = document.createElement('canvas'); k.width = k.height = 1024; const q = k.getContext('2d'), d = q.createImageData(1024, 1024); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = change(source.data[i], source.data[i + 1], source.data[i + 2]); d.data[i + 3] = 255; } q.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(k); t.flipY = false; return t; };
  const glow = new THREE.Color(.35, .85, 1), eyes = { voice: { value: 0 }, glow: { value: glow } }; for (const k of ['eyeL', 'lidL', 'eyeR', 'lidR']) eyes[k] = { value: new THREE.Vector4() };
  const shell = new THREE.MeshStandardMaterial({ map, normalMap, roughnessMap: channel((r, g) => 255 - g), aoMap: channel(r => r), emissiveMap: channel((r, g, b) => b), emissive: glow, roughness: 1 });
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
  let face; bot.traverse(o => { if (o.isSkinnedMesh) { face = o; o.material = shell; o.frustumCulled = false; o.castShadow = o.receiveShadow = true; } }); bot.getObjectByName('Mascot_Icon').visible = false;
  const arm = { L: bot.getObjectByName('Arm_L'), R: bot.getObjectByName('Arm_R') }, head = bot.getObjectByName('Head'), rest = { L: arm.L.quaternion.clone(), R: arm.R.quaternion.clone(), head: head.quaternion.clone() };
  const pose = (side, x, y, z) => new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0).applyQuaternion(rest[side]), V(x, y, z).normalize()).multiply(rest[side]);
  const feel = (name, v) => { const i = face.morphTargetDictionary[name]; if (i !== undefined) face.morphTargetInfluences[i] = v; };
  const guide = { robot, body, arm, mood: 'neutral', POSE: { down: { L: pose('L', .32, -.95, .1), R: pose('R', -.32, -.95, .1) }, hold: pose('L', .93, .42, .12), offer: pose('L', .82, .05, .62), sign: pose('R', -.93, .3, .3), wave: pose('L', .55, .85, .2), point: pose('L', .97, .1, -.2) },
    hand(side) { robot.updateWorldMatrix(true, true); return arm[side].localToWorld(V(side === 'L' ? .03 : -.03, .245, .055)); },
    turn(side, to, ms = 300) { const from = arm[side].quaternion.clone(); return tween(ms, t => arm[side].quaternion.slerpQuaternions(from, to, t)); },
    feel(mood, ms = 2500) { guide.mood = mood; clearTimeout(guide.later); guide.later = setTimeout(() => { guide.mood = 'neutral'; }, ms); },
    update(s) { const blink = s % 3.7 < .13 ? .12 : 1; ['eyeL', 'lidL', 'eyeR', 'lidR'].forEach((k, i) => { const v = MOODS[guide.mood][i]; eyes[k].value.set(v[0], v[1], v[2], i % 2 ? v[3] : v[3] * blink); }); if (!calm) { body.position.y = .005 * Math.sin(s * 1.7); head.quaternion.copy(rest.head).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(.04 * Math.sin(s * .9), 0, .05 * Math.sin(s * .7)))); feel('ScarfSway', .5 + .5 * Math.sin(s * 1.3)); } } };
  return guide;
}
