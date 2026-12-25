// Gale crater: ground, rocks, table mountains, sky, water and a dust devil. Metres, x = right, y = up, -z = ahead, seen from where you land.
// The land is painted in Blender (build_gale.py), so here it needs no light. Only rocks, stones and characters get light of their own.
import * as THREE from 'three';
import { V, DEG, bytes, picture, model, time, look } from './kit.js';

/** A shape of gale.py: how many points, how many numbers for each, how many corners, and then all of it. */
async function shape(path, tick) {
  const b = await (await bytes(path, tick)).arrayBuffer(), [points, columns, corners] = new Uint32Array(b, 0, 3), numbers = new THREE.InterleavedBuffer(new Float32Array(b, 12, points * columns), columns), g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.InterleavedBufferAttribute(numbers, 3, 0)); if (columns === 5) g.setAttribute('more', new THREE.InterleavedBufferAttribute(numbers, 2, 3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, 12 + points * columns * 4, corners), 1)); return g;
}

const NOISE = `
  float hash(vec2 p) { p = fract(p * vec2(.1031, .1030) + p.yx * .0973); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
  float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
  float layers(vec2 p) { return .52 * noise(p) + .27 * noise(p * 2.1 + 5.) + .14 * noise(p * 4.3 + 9.) + .07 * noise(p * 8.7 + 2.); }`;
const AIR = `
  uniform sampler2D day, night; uniform float evening, time; uniform vec3 eye; varying vec3 at; ${NOISE}
  vec3 skyAt(vec3 d, float blur) { vec2 uv = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / 3.14159265 + .5); return mix(textureLod(day, uv, blur).rgb, textureLod(night, uv, blur).rgb, evening); }
  vec3 dusk(vec3 c) { return c * mix(vec3(1.), vec3(.34, .47, .66), evening); } // At the end the Sun is low, and the light blue
  vec3 air(vec3 c) { vec3 d = at - eye; float far = length(d); d /= far; return mix(c, skyAt(normalize(vec3(d.x, max(d.y, .015), d.z)), 3.), 1. - exp(-far / 9000.)); }`;

export async function makeCrater(renderer, tick) {
  const STOPS = ['base', 'stream', 'downstream', 'lake'], land = p => 'land/' + p;
  const [place, day, night, mapPicture, farPicture, buttePicture, rockColour, rockNormal, stoneColour, stoneNormal, butteShapes, rockShapes, stoneShapes, rockList, ground, groundFar, river, lake, ...rest] = await Promise.all([
    bytes(land('place.json'), tick).then(b => b.text()).then(JSON.parse), picture(land('sky.webp'), tick, { flip: true }), picture(land('evening.webp'), tick, { flip: true }), picture(land('ground_map.webp'), tick, { flip: true }), picture(land('ground_far.webp'), tick, { flip: true }), picture(land('buttes.webp'), tick),
    picture(land('rocks_color.webp'), tick), picture(land('rocks_normal.webp'), tick, { colour: false }), picture(land('stones_color.webp'), tick), picture(land('stones_normal.webp'), tick, { colour: false }), model(land('buttes.glb'), tick), model(land('rocks.glb'), tick), model(land('stones.glb'), tick), bytes(land('rocks.bin'), tick).then(b => b.arrayBuffer()).then(b => new Float32Array(b)),
    shape(land('ground.bin'), tick), shape(land('ground_far.bin'), tick), shape(land('river.bin'), tick), shape(land('lake.bin'), tick), ...STOPS.flatMap(s => [shape(land(`ground_${s}.bin`), tick), picture(land(`ground_${s}.webp`), tick, { flip: true })])]);
  for (const t of [day, night]) t.wrapS = THREE.RepeatWrapping;
  const world = new THREE.Group(), shared = { day: { value: day }, night: { value: night }, evening: { value: 0 }, time, eye: { value: V(0, 0, 0) } }, sunLow = look(-62, 5.2), sunHigh = look(place.sun[0], place.sun[1]);
  const add = (geometry, material, order = 0) => { const m = new THREE.Mesh(geometry, material); m.frustumCulled = false; m.renderOrder = order; world.add(m); return m; };
  const PLAIN = 'varying vec3 at; void main() { at = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';

  // --- Sky. It is a ball that moves along with your eyes ---
  const sky = new THREE.ShaderMaterial({ side: THREE.BackSide, toneMapped: false, depthWrite: false, uniforms: shared, vertexShader: PLAIN, fragmentShader: `${AIR}
    void main() { vec3 d = normalize(at); vec2 uv = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / 3.14159265 + .5), dx = dFdx(uv), dy = dFdy(uv); dx.x -= floor(dx.x + .5); dy.x -= floor(dy.x + .5);
      gl_FragColor = vec4(mix(textureGrad(day, uv, dx, dy).rgb, textureGrad(night, uv, dx, dy).rgb, evening), 1.);
      #include <colorspace_fragment>
      gl_FragColor.rgb += (hash(gl_FragCoord.xy) - .5) / 128.; // No stripes in the glow around the Sun
    }` });
  const dome = add(new THREE.SphereGeometry(4000, 64, 32), sky, -10);

  // --- Ground: a sharp picture around every stop, a softer one around that, and one for the rest ---
  const { middle, half, patch, far } = place.map;
  const soil = near => new THREE.ShaderMaterial({ toneMapped: false, defines: near ? { NEAR: 1 } : {}, uniforms: { ...shared, map: { value: mapPicture }, far: { value: farPicture }, near: { value: near?.map }, corner: { value: near ? new THREE.Vector2(near.corner[0], -near.corner[1]) : null }, middle: { value: new THREE.Vector2(middle[0], -middle[1]) } }, vertexShader: PLAIN, fragmentShader: `${AIR}
    uniform sampler2D map, far, near; uniform vec2 corner, middle;
    float inside(vec2 q, float soft) { q = min(q, 1. - q); return smoothstep(0., soft, min(q.x, q.y)); }
    void main() {
      vec2 p = vec2(at.x, -at.z), m = (p - middle) / ${(half * 2).toFixed(1)} + .5; float away = distance(at, eye);
      vec3 c = mix(texture2D(far, (p - middle) / ${(far * 2).toFixed(1)} + .5).rgb * (.72 + .56 * layers(p * .9)), texture2D(map, m).rgb, inside(m, .05));
      c *= 1. + (.30 * (noise(p * 31.) - .5) + .22 * (noise(p * 9.) - .5)) * exp(-away / 26.);
      #ifdef NEAR
        vec2 n = (p - corner) / ${patch.toFixed(1)}; c = mix(c, texture2D(near, n).rgb, inside(n, .10));
      #endif
      gl_FragColor = vec4(air(dusk(c)), 1.);
      #include <colorspace_fragment>
    }` });
  add(ground, soil()); add(groundFar, soil());
  const shades = {};
  STOPS.forEach((s, i) => {
    const g = rest[i * 2]; g.computeVertexNormals(); add(g, soil({ map: rest[i * 2 + 1], corner: place.stops[s].corner })); // The shadow of whoever moves lies on top
    const shade = shades[s] = add(g, new THREE.ShadowMaterial({ opacity: .66, color: '#1a0c08', polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 1); shade.receiveShadow = true;
  });

  // --- Table mountains ---
  butteShapes.updateMatrixWorld(true); butteShapes.traverse(o => { if (o.isMesh) add(o.geometry.clone().applyMatrix4(o.matrixWorld), new THREE.ShaderMaterial({ toneMapped: false, uniforms: { ...shared, map: { value: buttePicture } }, vertexShader: 'varying vec3 at; varying vec2 skin; void main() { at = position; skin = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `${AIR} uniform sampler2D map; varying vec2 skin; void main() { gl_FragColor = vec4(air(dusk(texture2D(map, skin).rgb)), 1.);\n#include <colorspace_fragment>\n}` })); });

  // --- Rocks ---
  const rough = new THREE.MeshStandardMaterial({ map: rockColour, normalMap: rockNormal, roughness: .95 }), turn = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), byShape = {}; rockShapes.updateMatrixWorld(true);
  for (let i = 0; i < rockList.length; i += 8) (byShape[rockList[i + 6]] ??= []).push(rockList.subarray(i, i + 8));
  for (const [k, list] of Object.entries(byShape)) {
    const name = +k < 5 ? 'sharp_' + k : 'round_' + (k - 5), o = rockShapes.getObjectByName(name), many = new THREE.InstancedMesh(o.geometry.clone().applyMatrix4(o.matrixWorld), rough, list.length); many.frustumCulled = false;
    list.forEach(([x, y, z, s, way, tip, , light], i) => { many.setMatrixAt(i, turn.compose(V(x, y, z), q.setFromEuler(e.set(0, way, -tip)), V(s, s, s))); many.setColorAt(i, new THREE.Color(light, light, light)); }); world.add(many);
  }

  // --- The nine stones, under a layer of dust that the laser blows away from the point where it hits ---
  const stones = {}; stoneShapes.updateMatrixWorld(true);
  for (const s of STOPS.slice(1)) stones[s] = place.stops[s].stones.map((p, i) => {
    const dust = { hit: { value: V(0, .3, .3) }, clean: { value: 0 }, glow: { value: 0 } }, o = stoneShapes.getObjectByName(`${s}_${i}`), material = new THREE.MeshStandardMaterial({ map: stoneColour, normalMap: stoneNormal, roughness: .95 });
    material.onBeforeCompile = c => {
      Object.assign(c.uniforms, dust);
      const LEFT = 'float left(vec3 p) { float lump = noise(p.xy * 9. + p.z * 7.) * .16 + noise(p.zy * 31. + p.x * 23.) * .07; return smoothstep(-.05, .05, distance(p, hit) + lump - clean); }';
      c.vertexShader = c.vertexShader.replace('#include <common>', `#include <common>\nuniform vec3 hit; uniform float clean; varying vec3 vSpot; ${NOISE} ${LEFT}`).replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = position; transformed += normal * .014 * left(position);');
      c.fragmentShader = c.fragmentShader.replace('#include <common>', `#include <common>\nuniform vec3 hit; uniform float clean, glow; varying vec3 vSpot; ${NOISE} ${LEFT}`)
        .replace('#include <map_fragment>', '#include <map_fragment>\nfloat dusty = left(vSpot); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.300, .135, .072) * (.72 + .5 * layers(vSpot.xz * 14. + vSpot.y * 9.)), dusty * .965);')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(mix(normal, nonPerturbedNormal, dusty * .86));')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * glow;');
    };
    const mesh = new THREE.Mesh(o.geometry.clone().applyMatrix4(o.matrixWorld), material); mesh.position.set(...p); mesh.rotation.y = -(place.stops[s].way + [-21, 1, 22][i]) * DEG; mesh.castShadow = false; mesh.receiveShadow = true; world.add(mesh); return { mesh, dust };
  });

  // --- Water. Every point of it knows how high the ground is, so it knows how deep it is ---
  const water = { front: { value: -99 }, level: { value: -9 }, stones: { value: [V(0, -99, 0), V(0, -99, 0), V(0, -99, 0)] }, sunWay: { value: sunHigh.clone() } };
  const wet = lake => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, defines: lake ? { LAKE: 1 } : {}, uniforms: { ...shared, ...water }, vertexShader: `
    attribute vec2 more; varying vec3 at; varying vec2 vMore; uniform float front, level;
    void main() { at = position; vMore = more;
      #ifdef LAKE
        at.y = level - .012;
      #else
        at.y = mix(more.x - .06, position.y, smoothstep(front, front - 7., more.y)); // It gets deeper behind the front
      #endif
      gl_Position = projectionMatrix * modelViewMatrix * vec4(at, 1.); }`, fragmentShader: `${AIR}
    varying vec2 vMore; uniform vec3 stones[3], sunWay;
    float wave(vec2 p, float t) { return noise(p * 2.3 + vec2(t * .5, -t * .3)) + .55 * noise(p * 5.1 - vec2(t * .7, t * .4)) + .32 * noise(p * 11.7 + vec2(-t * .9, t * .8)); }
    void main() {
      float deep = at.y - vMore.x; if (deep < 0.) discard;
      vec2 p = vec2(at.x, -at.z); float away = distance(at, eye), t = time;
      #ifdef LAKE
        vec2 flow = p * .8; float rush = .30, high = .055 * exp(-away / 60.) + .012;
      #else
        vec2 way = vec2(-.5, .866); vec2 flow = vec2(dot(p, way) - t * 1.15, dot(p, way.yx * vec2(1, -1)) * 1.7); float rush = 1., high = .115 * exp(-away / 26.) + .02;
      #endif
      float s = .035 + away * .003, a = wave(flow, t), b = wave(flow + vec2(s, 0), t), c = wave(flow + vec2(0, s), t);
      vec3 n = normalize(vec3((a - b) * high / s * .5, 1., (c - a) * high / s * .5)), v = normalize(eye - at), r = reflect(-v, n); r.y = abs(r.y) + .01;
      float mirror = .03 + .97 * pow(1. - max(dot(n, v), 0.), 5.), glint = pow(max(dot(normalize(r), sunWay), 0.), 420.) * 5. + pow(max(dot(normalize(r), sunWay), 0.), 40.) * .25;
      vec3 body = dusk(mix(vec3(.16, .15, .10), vec3(.025, .085, .095), smoothstep(.0, .55, deep)));
      float bubbles = noise(flow * 9. + t * .6) * .6 + noise(flow * 23.) * .4, edge = smoothstep(.05, .0, deep) * smoothstep(.35, .62, bubbles);
      for (int i = 0; i < 3; i++) { float d = distance(at.xz, stones[i].xz); edge = max(edge, smoothstep(.62, .40, d) * smoothstep(.40, .75, bubbles) * rush); }
      #ifndef LAKE
        edge = max(edge, smoothstep(.10, .02, deep) * smoothstep(.30, .55, bubbles)); edge = max(edge, smoothstep(.60, .95, bubbles) * .16);
      #endif
      vec3 colour = mix(body, skyAt(normalize(r), 1.5), mirror) + glint * mix(vec3(1., .95, .9), vec3(.8, .92, 1.), evening); float alpha = max(mirror, smoothstep(0., .42, deep) * .84 + .12) * smoothstep(0., .02, deep);
      colour = mix(colour, dusk(vec3(.86, .84, .80)), clamp(edge, 0., 1.) * .8); gl_FragColor = vec4(air(colour), clamp(max(alpha, edge * .8) + glint, 0., 1.));
      #include <colorspace_fragment>
    }` });
  const lakeMesh = add(lake, wet(true), 3), riverMesh = add(river, wet(false), 4);

  // --- A dust devil, far away ---
  const twist = new THREE.CylinderGeometry(1, .28, 1, 40, 24, true).translate(0, .5, 0), devil = new THREE.Group();
  for (const [wide, high, speed, seed] of [[5.5, 46, 1.5, 0], [8.5, 52, 1.0, 4]]) {
    const m = new THREE.Mesh(twist, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, uniforms: { ...shared, speed: { value: speed }, seed: { value: seed } }, vertexShader: `varying vec2 skin; varying vec3 at, vSide, vEye; uniform float time;
      void main() { skin = uv; vec3 p = position; p.x += .35 * sin(p.y * 4. + time * .5); p.z += .3 * cos(p.y * 5. + time * .4); at = p; vec4 w = modelViewMatrix * vec4(p, 1.); vSide = normalize(normalMatrix * normal); vEye = normalize(-w.xyz); gl_Position = projectionMatrix * w; }`, fragmentShader: `${AIR.replace('varying vec3 at;', 'varying vec3 at, vSide, vEye; varying vec2 skin; uniform float speed, seed;')}
      void main() { float a = skin.x * 6.2831853, u = skin.y; vec2 q = vec2(cos(a - time * speed - u * 5.), sin(a - time * speed - u * 5.)) * 2.2; float n = layers(q + vec2(seed, u * 5. - time * .35));
        float soft = pow(abs(dot(normalize(vSide), normalize(vEye))), 1.6); gl_FragColor = vec4(dusk(vec3(.50, .27, .15)) * (.75 + .6 * n), smoothstep(.36, .72, n) * soft * smoothstep(1., .45, u) * .55);
        #include <colorspace_fragment>
      }` })); m.scale.set(wide, high, wide); m.renderOrder = 2; m.frustumCulled = false; devil.add(m); }
  devil.position.set(72, -1, -178); world.add(devil);

  // --- The light on things that are not painted. The same Sun as in build_gale.py ---
  const maker = new THREE.PMREMGenerator(renderer), box = new THREE.Scene(), ball = new THREE.Mesh(dome.geometry, sky); box.add(ball); const lit = v => { shared.evening.value = v; return maker.fromScene(box, .02, 1, 9000).texture; };
  const lights = [lit(0), lit(1)]; shared.evening.value = 0;
  const sun = new THREE.DirectionalLight('#fff', 4.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 3; sun.shadow.bias = -.0006; sun.shadow.normalBias = .012; { const c = sun.shadow.camera; c.left = -5.4; c.right = 5.4; c.bottom = -2.6; c.top = 3.6; c.near = 1; c.far = 40; }

  const crater = { world, place, stones, water, sun, shades, shared, lights, sunWay: V(0, 0, 0),
    /** 0 = the Sun as you came, 1 = the blue evening. */
    dusk(k, scene) { shared.evening.value = k; const from = sunHigh.clone().lerp(sunLow, k).normalize(); crater.sunWay.copy(from); water.sunWay.value.copy(from); sun.intensity = 4.4 + (2.6 - 4.4) * k; sun.color.setRGB(1 + (.72 - 1) * k, .90 + (.86 - .90) * k, .80 + (1 - .80) * k); scene.environment = lights[k > .5 ? 1 : 0]; scene.environmentIntensity = .62 * (1 - .25 * k); },
    /** Puts the player at a stop: the whole crater moves, and the player stays where they are. */
    stand(stop, eyes) { const s = place.stops[stop], turn = s.way * DEG; world.rotation.y = turn; world.position.set(s.at[0], s.at[1] + eyes, s.at[2]).applyAxisAngle(V(0, 1, 0), turn).negate(); world.updateMatrixWorld(true); for (const k in shades) shades[k].visible = k === stop; crater.stop = stop; (stones[stop] || []).forEach((o, i) => water.stones.value[i].copy(o.mesh.position)); },
    update(dt, eyes, still) { shared.eye.value.copy(world.worldToLocal(eyes.clone())); dome.position.copy(shared.eye.value); const way = crater.sunWay.clone().transformDirection(world.matrixWorld); sun.target.position.set(1, -1.3, -2.4); sun.position.copy(sun.target.position).addScaledVector(way, 16); riverMesh.visible = water.front.value > place.river[0]; lakeMesh.visible = water.level.value > -5; if (!still) { devil.position.x -= dt * .5; if (devil.position.x < 25) devil.position.x = 95; } } };
  return crater;
}
