// Makes a spacecraft move from its own text file: the same file and the same springs as in the game
// (CharacterScript, CharacterJoint and CharacterView in Assets/Scripts/Features/Character).
import * as THREE from 'three';

const DEG = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), between = ([a, b]) => a + Math.random() * (b - a);
const range = t => { const e = t.split('-').map(Number); return [e[0], e.at(-1)]; };

export function readScript(text) {
  const s = { neck: [], eyes: {}, blinks: [], springs: {}, stories: {}, moods: {} }; let chapter = '';
  for (const line of text.split('\n').map(l => l.trim())) {
    if (!line || line[0] === '#') continue;
    if (line[0] === '[') { chapter = line.slice(1, -1); continue; }
    const colon = line.indexOf(':'), name = line.slice(0, colon), items = line.slice(colon + 1).split(',').map(i => i.trim().split(/\s+/));
    if (chapter === 'Body') for (const i of items) { if (name === 'Neck') s.neck.push([i[0], +i[1], +i[2]]); else if (name === 'Eyes') s.eyes[i[0]] = +i[1]; else if (name === 'Blinks') s.blinks.push(i); else if (name === 'Springs') s.springs[i[0]] = [+i[1], +i[2]]; }
    else if (chapter === 'Stories') (s.stories[name] ??= []).push(items.map(i => [i[0], range(i[1])]));
    else {
      const mood = s.moods[name] = { looks: false, pupil: 0, swing: 0, parts: {} };
      for (const i of items) {
        const [word, value] = i[0].split('=');
        if (i.length === 1) { if (word === 'Looks') mood.looks = true; if (word === 'PupilWide') mood.pupil = +value; if (word === 'PupilSmall') mood.pupil = -value; if (word === 'Swing') mood.swing = +value; continue; }
        const part = word.replace(/^[~+]+/, ''), p = mood.parts[part] ??= {}, v = i.slice(1, 4).map(Number), sway = word[0] === '~', moves = word.includes('+');
        p[sway ? (moves ? 'swayMove' : 'sway') : (moves ? 'move' : 'angles')] = v;
      }
    }
  }
  return s;
}

const ZERO = [0, 0, 0];
/** X nods down, Y turns to its own left, Z leans to its own left. */
const turnOf = (a, q = new THREE.Quaternion()) => q.setFromEuler(new THREE.Euler(a[0] * DEG, a[1] * DEG, -a[2] * DEG, 'YXZ'));

class Joint {
  constructor(root, bone, [speed, damp]) {
    damp = Math.min(damp, .999); this.damping = speed * damp; this.frequency = speed * Math.sqrt(1 - damp * damp);
    const back = root.getWorldQuaternion(new THREE.Quaternion()).invert();
    this.bone = bone; this.name = bone.name; this.root = root; this.goal = {};
    this.parentAtRest = back.clone().multiply(bone.parent.getWorldQuaternion(new THREE.Quaternion())); this.undo = this.parentAtRest.clone().invert();
    this.atRest = back.clone().multiply(bone.getWorldQuaternion(new THREE.Quaternion())); this.place = bone.position.clone();
    for (const k of ['a', 'av', 'm', 'mv', 's', 'sm']) this[k] = [0, 0, 0];
  }
  spring(value, speed, goal, step) {
    const fade = Math.exp(-this.damping * step), sine = Math.sin(this.frequency * step) / this.frequency, cosine = Math.cos(this.frequency * step);
    for (let i = 0; i < 3; i++) { const o = value[i] - goal[i], push = speed[i] + o * this.damping; value[i] = goal[i] + fade * (o * cosine + push * sine); speed[i] = fade * (speed[i] * cosine - (push * this.damping + o * this.frequency ** 2) * sine); }
  }
  move(angles, phase, step) {
    this.spring(this.a, this.av, angles, step); this.spring(this.m, this.mv, this.goal.move || ZERO, step);
    const k = 1 - Math.exp(-5 * step), swing = Math.sin(phase);
    for (let i = 0; i < 3; i++) { this.s[i] += ((this.goal.sway || ZERO)[i] - this.s[i]) * k; this.sm[i] += ((this.goal.swayMove || ZERO)[i] - this.sm[i]) * k; }
    this.put(this.a.map((v, i) => v + this.s[i] * swing), this.m.map((v, i) => v + this.sm[i] * swing));
  }
  turn(angles) { this.bone.quaternion.copy(this.undo).multiply(turnOf(angles)).multiply(this.atRest); }
  put(angles, move) { this.turn(angles); this.bone.position.copy(new THREE.Vector3(...move).applyQuaternion(this.undo)).add(this.place); }
}

export class Character {
  constructor(root, text) {
    this.root = root; this.script = readScript(text); root.updateWorldMatrix(true, true);
    root.traverse(o => { if (o.isSkinnedMesh) this.skin = o; });
    const s = this.script, parts = new Set([...Object.values(s.moods).flatMap(m => Object.keys(m.parts)), ...s.neck.map(n => n[0]), ...Object.keys(s.eyes), ...s.blinks.flat(), 'Root']);
    this.joints = [...parts].map(name => { const bone = root.getObjectByName(name); if (!bone) throw new Error('No part ' + name); return new Joint(root, bone, s.springs[name] || (/^(Eye|Lid)/.test(name) ? [30, .9] : [4.5, .85])); });
    const depth = b => { let n = 0; while (b = b.parent) n++; return n; }; this.joints.sort((a, b) => depth(a.bone) - depth(b.bone));
    this.by = Object.fromEntries(this.joints.map(j => [j.name, j])); this.eye = this.by[Object.keys(s.eyes)[0]];
    this.phase = 0; this.pupil = 0; this.aim = [0, 0]; this.glance = [0, 0]; this.next = 2; this.end = 0; this.blink = 1.5; this.fixed = {}; this.time = 0; this.story = 0; this.show('Curious');
  }
  show(mood) { this.moodName = mood; this.mood = this.script.moods[mood]; for (const j of this.joints) j.goal = this.fixed[j.name] || this.mood.parts[j.name] || {}; }
  /** Parts that keep one pose in every mood, such as an arm that holds something. */
  fix(parts) { this.fixed = parts; this.show(this.moodName); }
  jump() { for (const j of this.joints) { j.a = [...(j.goal.angles || ZERO)]; j.m = [...(j.goal.move || ZERO)]; j.put(j.a, j.m); } }
  /** Plays a story from the file, and after that goes on with `then`, again and again. */
  tell(name, then) {
    const id = ++this.story, one = versions => versions[Math.random() * versions.length | 0];
    const play = async list => { for (const [mood, time] of list) { if (id !== this.story) return false; this.show(mood); await new Promise(r => setTimeout(r, between(time) * 1000)); } return id === this.story; };
    (async () => { if (name && !await play(one(this.script.stories[name]))) return; while (then && await play(one(this.script.stories[then]))); })();
  }
  act(mood) { this.story++; this.show(mood); }
  anglesTo(d) { const flat = Math.hypot(d.x, d.z); return [-Math.atan2(d.y, flat) / DEG, Math.atan2(d.x, d.z) / DEG]; }
  update(step, player) {
    step = Math.min(step, .1); this.time += step; this.phase += this.mood.swing * step;
    const back = this.root.getWorldQuaternion(new THREE.Quaternion()).invert(), eyeAt = this.eye.bone.getWorldPosition(new THREE.Vector3()), to = player.clone().sub(eyeAt).applyQuaternion(back), at = this.anglesTo(to);
    if (Math.max(Math.abs(at[0] - this.aim[0]), Math.abs(at[1] - this.aim[1])) > 7) this.aim = at;
    if (this.time > this.next) { const a = Math.random() * 7, r = Math.sqrt(Math.random()); this.glance = [Math.cos(a) * r * 7, Math.sin(a) * r * 13]; this.end = this.time + .4 + Math.random() * .7; this.next = this.end + 3 + Math.random() * 4; } else if (this.time > this.end) this.glance = [0, 0];
    for (const j of this.joints) j.move(this.angles(j, player, back), this.phase, step);
    for (const lids of this.script.blinks) { const t = this.time - this.blink; if (t > .2) this.blink = this.time + 2 + Math.random() * 4; if (t > 0 && t < .2) { const k = Math.sin(t / .2 * Math.PI); for (const lid of lids) { const j = this.by[lid], shut = lid.startsWith('LidTop') ? 60 : -36; j.turn([j.a[0] + (shut - j.a[0]) * k, 0, 0]); } } }
    this.pupil += (this.mood.pupil - this.pupil) * (1 - Math.exp(-9 * step));
    const m = this.skin.morphTargetInfluences, d = this.skin.morphTargetDictionary; m[d.PupilWide] = Math.max(this.pupil, 0) / 100; m[d.PupilSmall] = Math.max(-this.pupil, 0) / 100;
  }
  angles(j, player, back) {
    const a = j.goal.angles || ZERO; if (!this.mood.looks) return a;
    const reach = this.script.eyes[j.name];
    if (reach) {
      const parent = back.clone().multiply(j.bone.parent.getWorldQuaternion(new THREE.Quaternion())).multiply(j.undo), d = player.clone().sub(j.bone.getWorldPosition(new THREE.Vector3())).applyQuaternion(back).applyQuaternion(parent.invert()), aim = this.anglesTo(d);
      const x = aim[0] + this.glance[0], y = aim[1] + this.glance[1], k = Math.min(1, reach / Math.max(1e-3, Math.hypot(x, y))); return [x * k, y * k, 0];
    }
    let left = [...this.aim];
    for (const [part, turn, nod] of this.script.neck) { const share = [clamp(left[0], -nod, nod), clamp(left[1], -turn, turn)]; if (part === j.name) return [a[0] + share[0], a[1] + share[1], a[2]]; left = [left[0] - share[0], left[1] - share[1]]; }
    return a;
  }
}

/** Finds how to bend an arm so that its hand comes to a point: small random steps, only those that bring it closer. */
export function reach(character, parts, tip, goal, tries = 5000) {
  const joints = parts.map(p => character.by[p]), root = character.root, hand = joints.at(-1).bone, at = new THREE.Vector3();
  const keep = joints.map(j => j.bone.quaternion.clone());
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - .5;
  const miss = pose => { joints.forEach((j, i) => j.turn(pose[i])); joints[0].bone.parent.updateWorldMatrix(true, true); at.copy(tip); hand.localToWorld(at); root.worldToLocal(at); return at.distanceTo(goal) + 1e-5 * pose.flat().reduce((s, v) => s + v * v / 40, 0); };
  let best = parts.map(() => [0, 0, 0]), cost = miss(best);
  for (let i = 0; i < tries; i++) { const size = 70 * (1 - i / tries) + 1, next = best.map(p => p.map(v => clamp(v + rnd() * size, -130, 130))), c = miss(next); if (c < cost) { cost = c; best = next; } }
  joints.forEach((j, i) => j.bone.quaternion.copy(keep[i])); return { pose: Object.fromEntries(parts.map((p, i) => [p, { angles: best[i].map(v => Math.round(v * 10) / 10) }])), miss: cost };
}
