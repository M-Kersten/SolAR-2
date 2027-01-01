// Paints the clouds of Uranus and Neptune in layers, for shapes that lie at different distances: from its middle the view stays the same, and
// the layers slide over each other when the player leans. Uses the sky, the noise and the clouds of paint_space.cpp.
//   clang++ -O3 -ffast-math -std=c++17 paint_layers.cpp -o paint_layers && ./paint_layers neptune 8192 out/
// neptune, neptune_spot, uranus_clouds: NAME_Haze.ppm (the lowest layer with the shadows on it, and the sky) and NAME_High.ppm + .pgm (the
//   white clouds above it, half as wide, and how thick they are). neptune_bank, neptune_spot_bank, uranus_bank: the clouds beside the deck, with NAME_bank.f32
//   (their distance). uranus: only the stars, because there the planet, its rings and its moons are real shapes.
// uranus_map, miranda, ariel, umbriel: what is on a ball, from its south pole (bottom) to its north pole, 0 degrees in the middle.
#define main paint_main
#include "paint_space.cpp"
#undef main
struct Pictures { int W, H; vector<uint8_t> rgb, alpha; Pictures(int W, int H) : W(W), H(H), rgb((size_t)W * H * 3), alpha((size_t)W * H) {}
  void put(int x, int y, V c, float a = 1) { size_t i = (size_t)y * W + x; c = film(c); float grain = 1 + ((hash(x, y, 3) & 255) / 255.f - .5f) / 255; rgb[i * 3] = code(c.x * grain); rgb[i * 3 + 1] = code(c.y * grain); rgb[i * 3 + 2] = code(c.z * grain); alpha[i] = 255 * clamp(a) + .5f; }
  void write(const string &name, bool cover) { auto w = [&](string f, int m, vector<uint8_t> &v) { FILE *q = fopen((name + f).c_str(), "wb"); fprintf(q, "P%d\n%d %d\n255\n", m, W, H); fwrite(v.data(), 1, v.size(), q); fclose(q); }; w(".ppm", 6, rgb); if (cover) w(".pgm", 5, alpha); } };
static V towards(float x, float y, int W, int H) { float a = (x / W - .5f) * 2 * PI, b = (.5f - y / H) * PI; return {sinf(a) * cosf(b), sinf(b), -cosf(a) * cosf(b)}; }
// Four looks in every pixel. LOWER gives the color of the haze and the sky, UPPER the clouds above it (color times cover) and how much of the look they stop
template <class A, class B> static void layers(const string &name, int W, const string &out, A lower, B upper) {
  { Pictures p(W, W / 2); rows(W / 2, [&](int y) { for (int x = 0; x < W; x++) { V c; for (int s = 0; s < 4; s++) c = c + lower(towards(x + (s % 2 + .5f) / 2, y + (s / 2 + .5f) / 2, W, W / 2)) * .25f; p.put(x, y, c); } }); p.write(out + name + "_Haze", false); }
  W /= 2; Pictures p(W, W / 2); rows(W / 2, [&](int y) { for (int x = 0; x < W; x++) { V c; float a = 0; for (int s = 0; s < 4; s++) { float stop = 0; c = c + upper(towards(x + (s % 2 + .5f) / 2, y + (s / 2 + .5f) / 2, W, W / 2), stop) * .25f; a += stop * .25f; } p.put(x, y, a > .002f ? c * (1 / a) : V{.8f, .85f, .9f}, a); } }); p.write(out + name + "_High", true);
}

// --- Neptune: ribbons of methane ice 68 km above the blue haze, with their shadows on it. The planet comes up in front of the player ---
static void neptuneLayers(int W, const string &out, bool spotted) {
  const float R = 24622, H = spotted ? 430 : 270, TOP = 68, X0 = spotted ? 5200 : 0, Y0 = spotted ? 3100 : 0, TILT = setting("TILT", spotted ? 20 : 12) * DEG; const V sun = unit({-.62f, .36f, -.70f}), o = {0, R + H, 0}; const float ANG = 24 * DEG;
  auto turned = [&](V d) { return V{d.x, d.y * cosf(TILT) + d.z * sinf(TILT), d.z * cosf(TILT) - d.y * sinf(TILT)}; };
  auto flat = [&](V p, float &x, float &y) { V n = unit(p); float a = atan2f(n.x, n.y) * R, b = atan2f(-n.z, n.y) * R; x = a * cosf(ANG) - b * sinf(ANG); y = a * sinf(ANG) + b * cosf(ANG); x += X0; y += Y0; };
  // The dark storm of 1989, longer with the wind than across it. DX and DY from its middle, 1 = its edge
  const float SX = X0 + setting("SPOTX", -300), SY = Y0 + setting("SPOTY", 1180), SA = setting("SPOTA", 640), SB = setting("SPOTB", 720);
  auto away = [&](float x, float y, float &dx, float &dy) { dx = (x - SX) / SA; dy = (y - SY) / SB; float a = atan2f(dy, dx); return sqrtf(dx * dx + dy * dy) + .07f * noise({x / 260, y / 260, 41}) + .035f * noise({3 * cosf(a), 3 * sinf(a), 47}); };
  auto cover = [&](float x, float y, float *relief = nullptr) { float dx = 9, dy = 9, q = 9, u0 = x; if (spotted) { q = away(x, y, dx, dy); float k = std::max(q, 1.f); u0 = SX + (x - SX) * (1 - .92f / (k * k)); } // The wind goes around the storm, so the ribbons do too
    float bend = 70 * noise({x / 900, y / 1700, 3}) + 16 * noise({x / 160, y / 520, 5}), u = u0 + bend; float lanes = fbm({u / 210, y / 2600, 8}, 3), rib = fbm({u / 46, y / 420, 12}, 5, .62f), comb = fbm({u / 9 + .4f * rib, y / 60, 19}, 6, .64f), lump = fbm({u / 3.2f + comb, y / 14, 27}, 5, .62f), c = lanes * 1.15f + .50f * rib + .32f * comb + .15f * lump + .03f;
    if (spotted) { // White clouds along its edge, where the air has to climb over the storm: most of them on the side of the pole, and they hang over the edge
      float a = atan2f(dy, dx), side = .42f + .58f * cosf(a - setting("RIMAT", 200) * DEG), arc = q + .05f * noise({a * 5, q * 3, 61}), hair = fbm({a * 16 + 5 * q, q * 26, 63}, 5, .62f), tuft = fbm({a * 60 + 9 * q, q * 60, 67}, 4, .6f);
      float rim = step(.86f, 1.00f, arc) * step(1.30f, 1.05f, arc); c = mix(c, c - .55f, step(1.6f, 1.1f, q)) - 1.3f * step(1.04f, .84f, q) + rim * step(.12f, .75f, side + .5f * noise({a * 2.2f, 3, 71})) * (.72f + 1.0f * hair + .40f * tuft); }
    if (relief) *relief = c; return step(.06f, .50f, c); };
  auto deck = [&](float x, float y) { float w = fbm({x / 620 + .3f * noise({y / 900, x / 500, 2}), y / 2300, 31}, 5), s = fbm({x / 60, y / 1100, 37}, 5, .55f); V c = mix(rgb(0x3f86ad), rgb(0x86bfd4), clamp(.45f + 1.25f * w + .45f * s));
    if (!spotted) { float dx = (x + 560) / 520, dy = (y - 1500) / 760; return c * (1 - .42f * expf(-powf(dx * dx + dy * dy, 1.6f))); }
    float dx, dy, q = away(x, y, dx, dy), a = atan2f(dy, dx), in = mix(step(1.08f, .74f, q), step(1.03f, .93f, q), step(-.4f, .5f, dy)); if (in <= 0) return c; // You look down into it: walls that turn, and the deeper the darker
    float arms = fbm({2.2f * cosf(a + 3.2f * q), 2.2f * sinf(a + 3.2f * q), q * 6 + 51}, 6, .58f), wall = step(1.02f, .72f, q); V deep = mix(V{.33f, .49f, .70f}, V{.085f, .165f, .33f}, wall * (.55f + .45f * step(.95f, .1f, sqrtf((dx + .12f) * (dx + .12f) + (dy - .30f) * (dy - .30f)))));
    // The light comes in low, from the left and far away: it falls on the wall at the other side
    float light = 1 + .50f * step(.25f, .84f, q) * (dx * .62f - dy * .70f); return c * mix(V{1, 1, 1}, deep * (light * (1 + .55f * arms)), in); };
  auto air = [&](V d, float t, V p, float &fog) { float x, y, dx, dy; flat(p, x, y); float s1 = std::max(0.f, dot(d, sun)); fog = (1 - expf(-powf(t / 1750, 2))) * .86f; if (spotted) fog *= 1 - .6f * step(1.1f, .6f, away(x, y, dx, dy)); return mix(V{.30f, .55f, .70f}, V{.62f, .80f, .88f}, powf(s1, 5) * .9f); };
  layers(spotted ? "Neptune_Spot" : "Neptune", W, out, [&](V v) { V d = turned(v); V c = sky(v, .9f) + sunAt(v, sun, .018f, 1.f); // The stars stay where they are at every planet. The sun shines on the tilted planet from the same side as on the deck
      { V at = look(32, 21), e = v - at; float r = .62f / 2 * DEG, q = len(e) / r; if (q < 1.1f) { V x = unit(cross({0, 1, 0}, at)), y = cross(at, x); V n = x * (dot(e, x) / r) + y * (dot(e, y) / r) - at * sqrtf(std::max(0.f, 1 - q * q)); c = mix(c, mix(rgb(0xe6d3cb), rgb(0xb9aaa8), clamp(.5f + noise(n * 3.f))) * (1.2f * std::max(0.f, dot(n, sun)) + .004f), 1 - step(.92f, 1.08f, q)); } }
      float b = dot(o, d), t = hit(o, d, R), s1 = dot(d, sun);
      if (t < 0) { float h = sqrtf(std::max(0.f, dot(o, o) - b * b)) - R; if (b > 9000) return c; float g = expf(-h / 26) * .5f * erfcf(b / 1131) + .10f * expf(-h / 95) * erfcf(b / 2175); V glow = mix(V{.36f, .66f, .84f}, V{.72f, .86f, .92f}, clamp(expf(-h / 14) * .5f * erfcf(b / 830))); return c * expf(-3 * g) + glow * (g * (.55f + .9f * powf(std::max(0.f, s1), 6))) * .8f; }
      V p = o + d * t; float x, y; flat(p, x, y); V n = unit(p); float l = std::max(0.f, dot(n, sun)), reach = TOP / std::max(.12f, dot(n, sun)), shade = 0; // The haze is deep, so the shadow in it has no sharp edge
      for (int i = 0; i < 6; i++) { static const float ASIDE[] = {-9, 5, -3, 9, 1, -6}; float sx, sy; flat(p + sun * (reach * (.88f + .06f * i)), sx, sy); shade += cover(sx + ASIDE[i], sy + 3 * ASIDE[5 - i]) / 6; }
      // In the shadow there is still the light of the blue sky
      V r = deck(x, y) * (V{1, 1, 1} * (.15f + 1.32f * l * (1 - shade)) + V{.10f, .24f, .40f} * (.9f * l * shade)); float fog; V a = air(d, t, p, fog); return mix(r, a, fog); },
    [&](V v, float &stop) { V d = turned(v), white; float t = hit(o, d, R + TOP); if (t < 0) return white; V p = o + d * t, n = unit(p); float mu = std::max(.02f, dot(n, d * -1)), l = std::max(0.f, dot(n, sun)), see = 1, shift = (hash((int)(d.x * 1e6f), (int)(d.y * 1e6f), (int)(d.z * 1e6f)) & 1023) / 1024.f; // The ribbons are some 20 km thick: walk through them from top to bottom
      for (int i = 0; i < 9; i++) { float h = TOP + 9 - 2.6f * (i + .5f * shift - .25f), q = hit(o, d, R + h); if (q < 0) continue; V e = o + d * q; float ex, ey, relief; flat(e, ex, ey); float a = cover(ex, ey, &relief), thick = a * step(9, -2, fabsf(h - TOP) - 9 * a) * .34f; if (thick < .004f) continue; thick = clamp(thick * (.7f + .5f / std::max(.18f, mu))); float fx, fy; flat(e + sun * 24, fx, fy); float before, close; cover(fx, fy, &before); flat(e + sun * 7, fx, fy); cover(fx, fy, &close); float side = clamp(.50f + .80f * (relief - before) + 1.1f * (relief - close)) * (1 - .22f * step(-3, -14, h - TOP)); V k = mix(V{.38f, .56f, .76f}, V{.98f, 1.f, 1.02f} * 1.16f, side) * (.86f + .32f * l); white = white + k * (see * thick); see *= 1 - thick; }
      { float thin = step(.008f, .050f, mu); white = white * thin; see = 1 - (1 - see) * thin; } // At the horizon they are lost in the haze
      stop = 1 - see; float fog; V a = air(d, t, p, fog); return white * (1 - fog) + a * (fog * stop); });
}

// --- Uranus, just above its clouds: calm haze, and high above it white clouds of methane -------------------------------
// How much of the high cloud there is (0 to 1), at a longitude and a place across the wind, both in degrees. PIXEL = the size of a pixel there. A slow swirl pushes it aside, and then it is cut into feathers that get finer with every step
static float highCloud(float lon, float wave, float pixel, float width, float least, int seed) {
  float w1 = noise({lon / 2.6f, wave * .8f, 71.f + seed}), w2 = noise({lon / 2.6f, wave * .8f, 83.f + seed}), x = lon + 1.5f * w1, y = wave + .55f * w2, c = 0, a = .62f, fx = 1 / width, fy = 2.1f;
  for (int i = 0; i < 9 && 1 / fx > pixel * 5; i++) { float q = noise({x * fx, y * fy, 33.f + 7 * i + seed}); c += a * (i < 2 ? q : 1.15f * (.32f - fabsf(q))); a *= .66f; x += .22f * q / fx; fx *= 1.95f; fy *= 1.72f; }
  float lanes = noise({lon / 28, wave * .40f, 51.f + seed}) + .4f * noise({lon / 9, wave * 1.f, 57.f + seed}); return step(0, .71f, c + .85f * lanes - least);
}
static const V POLE = unit(V{-.93f, .13f, .34f}), FROM_POLE = unit(cross(POLE, {0, 0, 1})), BESIDE = cross(POLE, FROM_POLE), URANUS_SUN = unit(POLE + V{.02f, .22f, .06f}); // The north pole points left and a little to you, almost straight at the Sun
static V uranusHaze(float lat, float lon) { V a = mix(rgb(0x93c6cc), rgb(0xa9d5d8), step(20, 48, lat)); a = mix(a, rgb(0xdcefee), .62f * step(43, 74, lat)); return a * (1 + .016f * sinf(lat * .33f) + .012f * fbm({lon / 60, lat / 5, 3}, 4)); }
static void uranusLayers(int W, const string &out) {
  const V centre = look(6, -50) * 1.07f, sun = URANUS_SUN; const float TOP = .0040f; // The white clouds are drawn 100 km above the haze, so that you can see that they float
  auto at = [&](V n, float &lat, float &lon) { lat = asinf(clamp(dot(n, POLE), -1, 1)) / DEG; lon = atan2f(dot(n, FROM_POLE), dot(n, BESIDE)) / DEG; };
  auto high = [&](V p, float pixel) { float lat, lon; at(unit(p), lat, lon); return highCloud(lon, lat + .8f * noise({lon / 9, lat / 2, 6}), pixel, 3.4f, setting("LEAST", .17f), 100); };
  auto litAt = [&](float l, float mu) { return powf(std::max(0.f, l), .85f) * 1.12f * (.36f + .64f * powf(mu, .55f)); };
  layers("Uranus_Clouds", W, out, [&](V d) { V c = sky(d, .75f) + sunAt(d, sun, .028f, .6f); float b = dot(centre, d), dd = dot(centre, centre), miss = sqrtf(std::max(0.f, dd - b * b)), far = 1e9f; V r = c;
      if (b > 0 && miss < 1) { far = b - sqrtf(1 - miss * miss); V p = d * far - centre, n = unit(p); float lat, lon; at(n, lat, lon); float l = dot(n, sun), mu = std::max(0.f, dot(n, d * -1)), wind = lat + .8f * noise({lon / 9, lat / 2, 6}), pixel = far / std::max(.12f, mu) * 360.f / W; V a = uranusHaze(lat, lon);
        a = a * (1 + .17f * fbm({lon / 22, wind * .9f, 11}, 5, .6f) + .13f * fbm({lon / 3, wind * 3.2f, 13}, 6, .6f)); a = mix(a, rgb(0x5fa6b4), .42f * step(-.1f, .5f, noise({lon / 40, wind * .22f, 171})));
        float reach = TOP / std::max(.18f, l), shade = .4f * high(p + sun * reach, pixel) + .3f * high(p + sun * (reach * 1.18f), pixel) + .3f * high(p + sun * (reach * .82f), pixel); r = a * litAt(l, mu) * mix(V{1, 1, 1}, V{.36f, .50f, .56f}, shade); r = mix(r, V{.55f, .74f, .78f} * std::max(0.f, l + .1f), .4f * powf(1 - mu, 4)); }
      else if (b > 0) { V n = unit(d * b - centre); r = r + V{.40f, .60f, .64f} * (step(-.1f, .4f, dot(n, sun)) * (.45f * expf(-(miss - 1) * 300) + .05f * expf(-(miss - 1) * 50))); }
      struct Ring { float r, w, a; }; static const vector<Ring> rings{{41837, 60, .30f}, {42234, 60, .30f}, {42571, 60, .32f}, {44718, 110, .42f}, {45661, 120, .42f}, {47176, 60, .34f}, {47627, 90, .44f}, {48300, 120, .46f}, {50024, 60, .3f}, {51149, 420, .85f}}; // The same as in paint_space.cpp
      float t = dot(centre, POLE) / dot(d, POLE); if (t > 0 && t < far) { V p = d * t - centre; float q = len(p) * 25559, lit = 1; { float s = dot(p, sun); V e = p - sun * s; if (s < 0 && dot(e, e) < 1) lit = .02f; } float cover = 0; for (auto &g : rings) { float w = g.w * .42f, soft = 22 * t; cover = std::max(cover, g.a * step(g.r - w - soft, g.r - w + soft, q) * (1 - step(g.r + w - soft, g.r + w + soft, q))); }
        float dust = q > 38000 && q < 52500 ? .022f * (1 + .6f * noise({q / 700, 1, 1})) * step(38000, 41000, q) * (1 - step(51400, 52500, q)) : 0; r = mix(r, V{.215f, .205f, .195f} * (lit * (1 + .25f * noise(p * 60.f))), cover) + V{.5f, .5f, .5f} * (dust * lit * .35f); }
      return r; },
    [&](V d, float &stop) { const float TR = 1 + TOP; float b = dot(centre, d), miss = sqrtf(std::max(0.f, dot(centre, centre) - b * b)); if (b < 0 || miss >= TR) return V{}; float far = b - sqrtf(TR * TR - miss * miss); V p = d * far - centre, n = unit(p); float l = dot(n, sun), mu = std::max(0.f, dot(n, d * -1)), pixel = far / std::max(.12f, mu) * 180.f / W;
      const float c = high(p, pixel), rise = clamp(.52f + 1.5f * (c - high(p + sun * .0016f, pixel)) + .35f * (c - high(p + unit(V{0, 1, 0}) * .0010f, pixel))); stop = clamp(1.25f * c * (.62f + .38f * c)) * step(.02f, .22f, mu); return mix(V{.46f, .70f, .77f}, V{1.55f, 1.70f, 1.72f}, rise) * (litAt(l, std::max(mu, .3f)) * stop); });
}

// --- The clouds beside the deck, made as those of Jupiter ----------------------------------------------------------------
static void bank(int W, const string &out, bool nep, bool spotted) {
  const int H = W / 2; const float SEA = -5.6f; const V sun = nep ? unit({-.62f, .36f, -.70f}) : URANUS_SUN;
  const vector<std::pair<float, float>> edge = nep ? vector<std::pair<float, float>>{{-180, 10}, {-155, 15}, {-130, 9}, {-108, -3}, {-88, -13}, {-68, -24}, {-48, -32}, {-28, -35}, {-10, -39}, {8, -41}, {24, -38}, {40, -31}, {56, -25}, {72, -17}, {90, -8}, {108, 3}, {128, 13}, {150, 10}, {180, 10}}
                                                  : vector<std::pair<float, float>>{{-180, 6}, {-150, 11}, {-125, 4}, {-100, -8}, {-80, -18}, {-60, -27}, {-38, -35}, {-16, -38}, {4, -41}, {26, -37}, {48, -30}, {72, -20}, {95, -9}, {118, 5}, {140, 12}, {160, 8}, {180, 6}};
  const vector<std::pair<float, float>> spotEdge{{-180, 12}, {-160, 7}, {-138, 16}, {-115, 12}, {-98, 2}, {-80, -10}, {-62, -20}, {-44, -29}, {-24, -37}, {-6, -42}, {12, -40}, {30, -34}, {50, -30}, {70, -24}, {92, -15}, {112, -4}, {135, 6}, {158, 9}, {180, 12}};
  const CloudField field(spotted ? spotEdge : edge, SEA, spotted ? 23.7f : nep ? 51.3f : 77.9f); Pictures picture(W, H); vector<float> far((size_t)W * H);
  const V SUN = nep ? V{1.f, .985f, .95f} : V{.98f, 1.f, 1.f}, SKY = nep ? V{.030f, .042f, .060f} : V{.030f, .045f, .050f}, BELOW = nep ? V{.115f, .25f, .35f} : V{.15f, .30f, .325f}, TOPS = nep ? V{.95f, .975f, 1.f} : V{.88f, .98f, .98f}, DEEP = nep ? V{.52f, .74f, .90f} : V{.50f, .78f, .81f};
  auto trace = [&](V d, float &depth, float &alpha) { V c; float left = 1, t = 2.4f, half = 0; const float along = dot(d, sun), glow = .55f * phase(along, .62f) + .45f * phase(along, -.15f), pixel = 2 * PI / W; alpha = 0; depth = 0; if (d.y > .62f) return c;
    for (int i = 0; i < 260 && t < 95 && left > .01f; i++) { V p = d * t; int m = t * pixel > .10f ? 5 : t * pixel > .035f ? 6 : 7; float f = field.inside(p, m); if (f <= 0) { t += std::min(3.f, std::max(.05f + .004f * t, -f * .42f)); continue; }
      float ds = .10f + .011f * t, k = CloudField::thick(f, t), a = 1 - expf(-k * 2.6f * ds), tau = field.between(p, sun, 7, .18f, 5);
      float crease = expf(-.55f * field.between(p, unit(V{-.35f, 1.f, .25f}), 5, .22f, 6)), open = expf(-std::max(0.f, f) * .55f), up = clamp(.5f + (p.y - SEA) / 22); V light = SUN * ((.34f + .72f * crease) * 1.12f * glow * (.62f * expf(-tau * 1.15f) + .30f * expf(-tau * .30f) + .08f * expf(-tau * .06f))) + SKY * ((.3f + 1.1f * crease) * open * (.50f + .80f * up)) + BELOW * (open * (.75f - .45f * up));
      float deep = clamp(.45f - (p.y - SEA) / 9 + 1.1f * noise({p.x / 13 + field.seed, p.y / 6 + 40, p.z / 13}) - .10f * f); V r = light * mix(TOPS, DEEP, deep * .8f);
      c = c + r * (left * a); left *= 1 - a; if (left < .5f && half == 0) half = t; t += ds; }
    alpha = 1 - left; if (alpha > .985f) alpha = 1; depth = half; return c; };
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float a = 0, z = 0; for (int s = 0; s < 4; s++) { float q, m; c = c + trace(towards(x + (s % 2 + .5f) / 2, y + (s / 2 + .5f) / 2, W, H), q, m); a += m; if (q > z) z = q; }
      a *= .25f; picture.put(x, y, c * (.25f / std::max(a, 1e-3f)), a); far[(size_t)y * W + x] = z; } });
  const string name = out + (spotted ? "Neptune_Spot_Bank" : nep ? "Neptune_Bank" : "Uranus_Bank"); picture.write(name, true); saveDepth(name + ".f32", far);
}

// --- What is on a ball: Uranus from the side of its rings, and three of its moons ----------------------------------------
static void ball(const string &name, int W, const string &out, std::function<V(V, float, float)> paint) { Pictures p(W, W / 2); rows(W / 2, [&](int y) { for (int x = 0; x < W; x++) { V c; for (int s = 0; s < 4; s++) { V d = towards(x + (s % 2 + .5f) / 2, y + (s / 2 + .5f) / 2, W, W / 2); c = c + paint(d, asinf(clamp(d.y, -1, 1)) / DEG, atan2f(d.x, -d.z) / DEG) * .25f; } p.put(x, y, c); } }); p.write(out + name, false); }
static void uranusMap(int W, const string &out) { ball("Uranus_Map", W, out, [&](V d, float lat, float lon) { float wind = lat + .6f * noise({d.x * 6, d.y * 12, d.z * 6}); V a = uranusHaze(wind, lon); a = a * (1 + .10f * fbm({d.x * 2.4f, wind / 3.2f, d.z * 2.4f}, 5, .6f)); a = mix(a, rgb(0x6fb0bd), .30f * step(-.1f, .6f, noise({3, wind / 9, 171})));
    static const float LO[] = {30, 85, 150, 60, -40, -110, -160, 10}, LA[] = {33, 29, 36, 57, 31, 35, 28, 45}; // A few bright clouds of methane, stretched by the wind
    for (int i = 0; i < 8; i++) { float w = lon - LO[i]; w -= 360 * roundf(w / 360); float u = w / 7, v = (lat - LA[i]) / 1.1f; a = mix(a, V{.86f, .97f, 1.f}, .50f * clamp(expf(-u * u - v * v) * (.75f + 1.7f * fbm({w / 2.6f, lat * 1.1f, 9.f * i}, 5, .6f)))); } return a; }); }
// Ice with craters, all as old as the planets. RAYS: how many of them are young and white, CRACKS: valleys where the ice was torn open
static void moon(const string &name, int W, const string &out, V dark, V pale, int seed, float rays, float cracks) {
  struct Hole { V at; float size, fresh; }; vector<Hole> holes; auto r = [&](int i, int k) { return (hash(i, k, seed) & 0xffffff) / 16777216.f; };
  for (int i = 0; i < 420; i++) { float z = r(i, 1) * 2 - 1, a = r(i, 2) * 2 * PI, q = sqrtf(1 - z * z); holes.push_back({{q * cosf(a), z, q * sinf(a)}, .018f + .15f * powf(r(i, 3), 5), r(i, 4) < rays ? 1.f : 0.f}); }
  ball(name, W, out, [&](V d, float lat, float lon) { float h = .5f + .75f * fbm(d * 2.3f + V{(float)seed, 0, 0}, 6, .58f), rise = .5f * fbm(d * 13.f, 4, .6f); float white = 0;
    for (auto &c : holes) { float q = len(d - c.at) / c.size; if (q > 4) continue; V e = c.at + unit(V{1, .3f, .4f}) * (c.size * .3f); float slope = dot(unit(d - c.at + V{1e-5f, 0, 0}), unit(V{.9f, .25f, .35f})); if (q < 1.25f) rise += slope * (q < 1 ? .55f : -.30f) * step(.35f, .95f, q) * step(1.25f, 1.05f, q); if (c.fresh > 0) { V x = d - c.at; float a = atan2f(dot(x, unit(cross(c.at, {0, 1, .1f}))), dot(x, unit(cross(c.at, cross(c.at, {0, 1, .1f}))))); white += expf(-q * .9f) * (.55f + .8f * std::max(0.f, noise({4 * cosf(a), 4 * sinf(a), 5}))); } }
    float torn = cracks > 0 ? step(.055f, .0f, fabsf(noise(d * 1.7f + V{seed * 1.f, 2, 5}))) + .7f * step(.04f, .0f, fabsf(noise(d * 3.1f + V{4, seed * 1.f, 7}))) : 0; V c = mix(dark, pale, clamp(h)); c = c * (1 + .55f * rise) * (1 - .45f * cracks * std::min(1.f, torn)); return mix(c, V{.86f, .87f, .88f}, clamp(white * .8f)); }); }

int main(int n, char **a) {
  if (n < 4) { puts("paint_layers WHAT WIDTH OUT/"); return 1; } const string what = a[1], out = a[3]; const int W = atoi(a[2]); makeStars();
  if (what == "neptune" || what == "neptune_spot") neptuneLayers(W, out, what != "neptune"); if (what == "uranus_clouds") uranusLayers(W, out); if (what == "neptune_bank" || what == "neptune_spot_bank" || what == "uranus_bank") bank(W, out, what[0] == 'n', what == "neptune_spot_bank");
  if (what == "uranus") { Pictures p(W, W / 2); rows(W / 2, [&](int y) { for (int x = 0; x < W; x++) { V c; for (int s = 0; s < 4; s++) { V d = towards(x + (s % 2 + .5f) / 2, y + (s / 2 + .5f) / 2, W, W / 2); c = c + (sky(d, .75f) + sunAt(d, URANUS_SUN, .028f, .6f)) * .25f; } p.put(x, y, c); } }); p.write(out + "Uranus", false); }
  if (what == "uranus_map") uranusMap(W, out); if (what == "miranda") moon("Uranus_Miranda", W, out, rgb(0x8d9094), rgb(0xb9bcbf), 5, .02f, .4f); if (what == "ariel") moon("Uranus_Ariel", W, out, rgb(0x9b9b9d), rgb(0xd2d0cc), 11, .06f, .35f); if (what == "umbriel") moon("Uranus_Umbriel", W, out, rgb(0x5a5a5e), rgb(0x7c7a7a), 23, .008f, 0);
}
