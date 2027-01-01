// Paints what the player sees at "The diamond sea", deep in Uranus. The icebergs are diamond, and light goes through them as it really does.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 paint_diamonds.cpp -o out/paint_diamonds && ./out/paint_diamonds 4096 out/
// Writes two pictures of 360 x 180 degrees, and two tables:
//   Diamonds_far.ppm    without the icebergs that are close to the deck, but the sea does mirror those
//   Diamonds_near.pam   only those
//   Diamonds_near.txt   their shapes: number, normal and distance of every facet, and the middle. +Z is ahead, like in Unity
//   Diamonds_away.txt   how far away everything is, 96 x 48 directions, from the top left
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
static const float H = 5.2f;                                              // From the eyes to the sea, in metres
struct Facet { V n; float d; };
struct Body { V c; float r; vector<Facet> f; int group; bool close; };
static vector<Body> BODIES;
static float chance(int i, int k) { return (hash(i * 31 + 7, k * 17 + 3, 911) & 0xffffff) / 16777215.f; }
struct Turn { V x, y, z; V operator()(V p) const { return x * p.x + y * p.y + z * p.z; } };
static Turn turned(float yaw, float tilt, float roll) {                   // In degrees
  float a = yaw * DEG, b = tilt * DEG, c = roll * DEG; V y = {sinf(b) * sinf(a), cosf(b), sinf(b) * cosf(a)}, x = unit(cross(y, {sinf(c + 1), .3f, cosf(c + 1)})), z = cross(x, y); return {x, y, z}; }
/// Diamond grows in eight planes, like two pyramids on top of each other. Their tips and some of the edges are cut off
static Body crystal(V at, V size, Turn t, int seed) {
  Body b; b.c = at; b.r = 0; int k = 0; auto add = [&](V n, float d) { V m = unit({n.x / size.x, n.y / size.y, n.z / size.z}); float s = d / len(V{n.x / size.x, n.y / size.y, n.z / size.z}); V w = {(chance(seed, k) - .5f) * .16f, (chance(seed, k + 40) - .5f) * .16f, (chance(seed, k + 80) - .5f) * .16f}; k++; b.f.push_back({unit(t(unit(m + w))), s}); };
  for (int i = 0; i < 8; i++) add(unit(V{i & 1 ? 1.f : -1.f, i & 2 ? 1.f : -1.f, i & 4 ? 1.f : -1.f}), .577f * (.84f + .32f * chance(seed, 100 + i)));
  for (int i = 0; i < 6; i++) { V n = {0, 0, 0}; (i / 2 == 0 ? n.x : i / 2 == 1 ? n.y : n.z) = i & 1 ? 1 : -1; add(n, .70f + .34f * chance(seed, 120 + i)); }
  for (int i = 0; i < 4; i++) { float a = (i + chance(seed, 140 + i)) * PI / 2; add(unit(V{cosf(a), .55f * (chance(seed, 150 + i) - .3f), sinf(a)}), .66f + .14f * chance(seed, 160 + i)); }
  b.r = 1.05f * std::max(size.x, std::max(size.y, size.z)); b.group = 0; b.close = false; return b;
}
static void berg(float yaw, float away, float high, int many, int seed, bool close, float slim = 1) {
  static int group = 0; group++; V foot = look(yaw, 0) * away; foot.y = -H;
  for (int i = 0; i < many; i++) {
    float part = i == 0 ? 1 : .34f + .42f * chance(seed, 200 + i), a = (i + .7f * chance(seed, 220 + i)) * 2 * PI / std::max(1, many - 1), out = i == 0 ? 0 : high * (.30f + .22f * chance(seed, 240 + i)) * slim; float s = high * part;
    V at = foot + V{cosf(a) * out, s * (.08f - .16f * chance(seed, 260 + i)), sinf(a) * out}; float tilt = (i == 0 ? 7 : 16) + 17 * chance(seed, 280 + i);
    Body b = crystal(at, {s * .60f * slim, s * 1.06f, s * .60f * slim}, turned(i == 0 ? 360 * chance(seed, 300) : a / DEG, tilt, 360 * chance(seed, 320 + i)), seed * 13 + i); b.group = group; b.close = close; BODIES.push_back(b); }
}
static void scenery() {
  berg(10, 120, 50, 6, 21, false); berg(-36, 74, 21, 5, 5, false); berg(37, 62, 24, 4, 8, false); berg(100, 58, 33, 5, 12, false); berg(-104, 52, 27, 5, 14, false); berg(177, 78, 44, 6, 17, false); berg(-13, 210, 40, 5, 19, false); berg(-68, 150, 64, 5, 23, false); berg(68, 170, 70, 5, 25, false); berg(-142, 120, 48, 5, 27, false); berg(140, 140, 60, 5, 28, false);
  for (int i = 0; i < 46; i++) berg(360 * chance(i, 1), 130 + 420 * chance(i, 2), 8 + 46 * chance(i, 3) * chance(i, 4), 2 + 3 * chance(i, 5), 50 + i, false);
  berg(-61, 16.5f, 9.5f, 5, 31, true); berg(64, 13, 6.8f, 4, 33, true); berg(143, 15, 8.2f, 4, 35, true); berg(-148, 20, 11, 5, 37, true); berg(96, 24, 10, 4, 38, true);
  berg(-9, 15, 1.7f, 2, 41, true, 1.2f); berg(17, 20, 2.6f, 3, 42, true, 1.2f); berg(-37, 10, 1.5f, 1, 43, true, 1.3f); berg(33, 9.5f, 1.3f, 1, 44, true, 1.3f); berg(-96, 9, 2.0f, 2, 45, true, 1.2f); berg(116, 8.5f, 1.6f, 1, 46, true, 1.3f); berg(178, 10, 2.2f, 2, 47, true, 1.2f);
}
struct Hit { float t = 1e9f; V n; int body = -1; float edge = 1e9f; };
static bool into(const Body &b, V o, V d, float &t, V &n, float &edge) {
  float in = 0, second = 0, out = 1e9f; V q = o - b.c; for (const Facet &f : b.f) { float k = dot(f.n, d), s = f.d - dot(f.n, q); if (k < 0) { float u = s / k; if (u > in) { second = in; in = u; n = f.n; } else if (u > second) second = u; } else if (k > 0) out = std::min(out, s / k); else if (s < 0) return false; }
  if (in >= out || in <= 1e-4f) return false; t = in; edge = std::min(in - second, out - in); return true; }
static bool inside(const Body &b, V p) { V q = p - b.c; if (dot(q, q) > b.r * b.r * 1.3f) return false; for (const Facet &f : b.f) if (dot(f.n, q) > f.d - 1e-4f) return false; return true; }
/// skip: 1 = without what is close, 2 = only that
static Hit nearest(V o, V d, int skip) {
  Hit h; for (int i = 0; i < (int)BODIES.size(); i++) { const Body &b = BODIES[i]; if (skip == 1 && b.close || skip == 2 && !b.close) continue; V q = b.c - o; float m = dot(q, d), away = dot(q, q) - m * m, R = b.r * b.r * 1.32f; if (away > R || m < -b.r * 1.2f || m - b.r * 1.2f > h.t) continue; float t, e; V n; if (into(b, o, d, t, n, e) && t < h.t) { h.t = t; h.n = n; h.body = i; h.edge = e; } } return h; }

static V airOf(V d) {
  float up = std::max(0.f, d.y); V deep = mix(V{.0036f, .0245f, .0290f}, V{.0008f, .0052f, .0092f}, step(0, .62f, up)); float a = atan2f(d.x, -d.z);
  float low = expf(-up / .060f) * (.62f + .5f * noise({cosf(a) * 2.2f, sinf(a) * 2.2f, 4})), warm = powf(std::max(0.f, dot(unit({d.x, 0, d.z}), look(52, 0))), 9) + .55f * powf(std::max(0.f, dot(unit({d.x, 0, d.z}), look(-128, 0))), 12);
  float veil = step(-.12f, .55f, fbm(V{d.x, d.y * 2.6f, d.z} * 2.3f + V{3, 1, 8}, 6, .56f));
  // Far away it rains: curtains under the clouds
  float rain = step(.05f, .5f, noise({cosf(a) * 3.1f, sinf(a) * 3.1f, 11 + up * .6f})) * (.6f + .4f * noise({cosf(a) * 60, sinf(a) * 60, up * 2.5f})) * step(.55f, .06f, up) * step(-.02f, .10f, up);
  V glow = mix(V{.090f, .265f, .265f}, V{.52f, .185f, .115f}, clamp(warm)); return deep * (1 + 1.1f * veil) + glow * low + mix(V{.013f, .043f, .046f}, V{.115f, .040f, .036f}, clamp(warm)) * (veil * expf(-up / .24f)) + V{.030f, .062f, .066f} * rain;
}
static V skyDeep(V d) { return airOf(d); }
static const V LAMPS[4] = {{1.0536f, -.55f, -1.0536f}, {-1.0536f, -.55f, -1.0536f}, {1.0536f, -.55f, 1.0536f}, {-1.0536f, -.55f, 1.0536f}};
/// The hot depth shines up through the dark sea, and the waves gather that light in a net of thin lines
static float net(float x, float z, float wide) {
  V p = {x, 0, z}; p = p + V{noise({x * .23f, 2, z * .23f}), 0, noise({x * .23f, 7, z * .23f})} * 1.5f; float a = 1 - fabsf(noise({p.x * .21f, .4f, p.z * .21f})) * 2.1f, b = 1 - fabsf(noise({p.x * .27f + 9, 3.1f, p.z * .27f})) * 2.1f, c = 1 - fabsf(noise({p.x * .62f, 6.2f, p.z * .62f})) * 2.0f;
  float g = powf(clamp(a), 6) * .55f + powf(clamp(b), 6) * .45f + 1.5f * powf(clamp(a) * clamp(b), 5) + .20f * powf(clamp(c), 6); return mix(g, .16f, step(.8f, 5, wide)); }
static float patch(float x, float z) { return step(-.18f, .55f, fbm({x * .045f, 5, z * .045f}, 4)); }
static V glowOf(float x, float z, float wide) { float g = net(x, z, wide), s = patch(x, z); return V{.0015f, .0115f, .0140f} + V{.012f, .098f, .102f} * s + V{.24f, .62f, .60f} * (g * (.14f + .86f * s) * .62f) + V{.62f, .78f, .74f} * (g * g * s * .55f); }
static V seaAt(V o, V d, float t, int level);
static V bodyAt(V o, V d, const Hit &h, int level);
static V scene(V o, V d, int level, int skip = 0) {
  Hit h = nearest(o, d, skip); float sea = d.y < -1e-5f ? (-H - o.y) / d.y : 1e9f; if (sea < 1e-3f) sea = 1e9f; float t = std::min(h.t, sea); V air = airOf({d.x, std::max(d.y, .004f), d.z}); if (t > 5000) { V c = airOf(d); if (level > 0) for (V l : LAMPS) { V w = unit(l - o); c = c + V{9, 5.2f, 2.2f} * powf(std::max(0.f, dot(w, d)), 2600); } return c; }
  V c = h.t < sea ? bodyAt(o, d, h, level) : seaAt(o, d, sea, level); return mix(air, c, expf(-t / 330)); }
static float fresnel(float c, float n) { // From air into the crystal
  float s = 1 - (1 - c * c) / (n * n), k = sqrtf(std::max(0.f, s)); float a = (c - n * k) / (c + n * k), b = (k - n * c) / (k + n * c); return .5f * (a * a + b * b); }
static bool bend(V d, V n, float from, float to, V &out) { float r = from / to, c = -dot(n, d), k = 1 - r * r * (1 - c * c); if (k < 0) return false; out = unit(d * r + n * (r * c - sqrtf(k))); return true; }
static V below(V o, V d, float size) { // Seen from under the surface. In a big crystal the net of light has bigger holes
  float t = 26, fine = 1.3f * std::min(1.f, 11 / size); V p = o + d * t; float g = net(p.x * fine, p.z * fine, 0), up = clamp(-d.y); return mix(V{.007f, .040f, .046f}, V{.034f, .145f, .150f}, up) + V{.95f, 1.0f, .95f} * (g * g * 1.5f * (.25f + .75f * up)); }
static V seaAt(V o, V d, float t, int level) {
  V p = o + d * t; float wide = t * t * .0016f / H + (level ? .6f : 0); auto high = [&](float x, float z) { return .050f * noise({x * .55f, 1, z * .75f}) * (1 - step(.8f, 5, wide)) + .016f * noise({x * 2.1f, 5, z * 2.7f}) * (1 - step(.2f, 1.6f, wide)); };
  const float e = .05f; float h = high(p.x, p.z); V n = unit({(h - high(p.x + e, p.z)) / e, 1, (h - high(p.x, p.z + e)) / e}); float c = std::max(.02f, -dot(n, d)), F = .045f + .955f * powf(1 - c, 5); F = std::min(F, .82f);
  V deep = glowOf(p.x + n.x * 2, p.z + n.z * 2, wide) * (.42f + .58f * step(.03f, .5f, c));
  if (level == 0) { V in; if (bend(d, n, 1, 1.33f, in)) { Hit u; for (int i = 0; i < (int)BODIES.size(); i++) { const Body &b = BODIES[i]; V q = b.c - p; if (dot(q, q) > 60 * 60) continue; float tt, ee; V nn; if (into(b, p, in, tt, nn, ee) && tt < u.t) { u.t = tt; u.n = nn; u.body = i; } } if (u.body >= 0) { float lit = .35f + .65f * std::max(0.f, -u.n.y); float g = net((p.x + in.x * u.t) * 2, (p.z + in.z * u.t) * 2, 0); deep = mix(deep, V{.055f, .27f, .28f} * lit + V{.45f, .62f, .60f} * (g * .5f), .72f * expf(-u.t / 2.6f)); } } }
  V r = d - n * (2 * dot(d, n)); r.y = std::max(r.y, .02f); r = unit(r); V m = level < 2 ? scene(p + V{0, .002f, 0}, r, level + 1) : airOf(r); return deep * (1 - F) + m * F;
}
/// Light goes in, and bounces from facet to facet until it finds a way out. Red, green and blue bend a little differently
static V bodyAt(V o, V d, const Hit &h, int level) {
  const Body &first = BODIES[h.body]; V p = o + d * h.t; float c = -dot(h.n, d); V n = h.n; float R = fresnel(c, 2.42f); V mirror = d - n * (2 * dot(d, n)); V light = (level < 2 ? scene(p + n * .003f, unit(mirror), level + 1) : airOf(unit(mirror))) * R; const int most = level ? 2 : 6, colors = level ? 1 : 3; V got = {0, 0, 0}; float size = first.r;
  for (int k = 0; k < colors; k++) {
    float index = colors == 1 ? 2.42f : 2.33f + .085f * k; V w; if (!bend(d, n, 1, index, w)) continue; V at = p - n * .002f; int in = h.body; float left = 1 - R, path = 0; V sum = {0, 0, 0};
    for (int bounce = 0, guard = 0; bounce < most && guard < 14; guard++) {
      const Body &b = BODIES[in]; float out = 1e9f; V m = {0, 1, 0}; V q = at - b.c; for (const Facet &f : b.f) { float s = dot(f.n, w); if (s > 1e-5f) { float u = (f.d - dot(f.n, q)) / s; if (u < out) { out = u; m = f.n; } } } out = std::max(out, 0.f); at = at + w * out; path += out;
      int next = -1; for (int i = 0; i < (int)BODIES.size(); i++) if (i != in && BODIES[i].group == b.group && inside(BODIES[i], at)) { next = i; break; } if (next >= 0) { in = next; at = at + w * .001f; continue; } // Into the crystal that it has grown into
      if (at.y < -H - .02f * size) { V tint = {expf(-.30f * path / size), expf(-.10f * path / size), expf(-.09f * path / size)}; sum = sum + below(at, w, size) * tint * left; left = 0; break; }
      V leaves; float cosine = dot(m, w); if (bend(w, m * -1, index, 1, leaves)) { float r = fresnel(std::max(.001f, dot(m, leaves)), index); V tint = {expf(-.30f * path / size), expf(-.10f * path / size), expf(-.09f * path / size)}; V seen = level == 0 ? scene(at + m * .003f, leaves, 1) : airOf(leaves.y > 0 ? leaves : V{leaves.x, .02f, leaves.z}); if (leaves.y < 0 && level) seen = below(at, leaves, size); sum = sum + seen * tint * (left * (1 - r)); left *= r; }
      w = unit(w - m * (2 * cosine)); at = at - m * .002f; bounce++; if (left < .02f) break;
    }
    // What still bounces around has the color of everything around it
    sum = sum + V{.030f, .066f, .070f} * left; if (colors == 1) got = sum; else if (k == 0) got.x = sum.x; else if (k == 1) got.y = sum.y; else got.z = sum.z;
  }
  light = light + got; float line = expf(-powf(h.edge / (.0045f * size + .0011f * h.t), 2)); return light + V{.42f, .52f, .52f} * (line * .6f);
}
int main(int n, char **a) {
  const int W = atoi(a[1]); const string out = a[2]; const string only = n > 3 ? a[3] : ""; scenery();
  if (only == "" || only == "far") save("Diamonds_far", W, out, [](V d) { return scene({0, 0, 0}, d, 0, 1) * 1.12f; }, 2);
  if (only == "" || only == "near") { // With where they are
    vector<uint8_t> img((size_t)W * W / 2 * 4); rows(W / 2, [&](int y) { for (int x = 0; x < W; x++) { V c = {0, 0, 0}; int got = 0; for (int s = 0; s < 4; s++) { float u = (x + .25f + .5f * (s & 1)) / W, v = (y + .25f + .5f * (s >> 1)) / (W / 2); V d = look((u - .5f) * 360, (.5f - v) * 180); Hit h = nearest({0, 0, 0}, d, 2); float sea = d.y < 0 ? -H / d.y : 1e9f; if (h.body < 0 || h.t > sea) continue; c = c + film(mix(airOf({d.x, std::max(d.y, .004f), d.z}), bodyAt({0, 0, 0}, d, h, 0), expf(-h.t / 330)) * 1.12f); got++; } uint8_t *p = &img[((size_t)y * W + x) * 4]; if (got) c = c * (1.f / got); p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); p[3] = got * 255 / 4; } }); savePam(out + "Diamonds_near.pam", W, W / 2, img); }
  FILE *f = fopen((out + "Diamonds_near.txt").c_str(), "w"); int k = 0; for (const Body &b : BODIES) if (b.close) { for (const Facet &q : b.f) fprintf(f, "%d %.6f %.6f %.6f %.5f %.4f %.4f %.4f\n", k, q.n.x, q.n.y, -q.n.z, q.d, b.c.x, b.c.y, -b.c.z); k++; } fclose(f);
  f = fopen((out + "Diamonds_away.txt").c_str(), "w"); for (int y = 0; y < 48; y++) { for (int x = 0; x < 96; x++) { V d = look(((x + .5f) / 96 - .5f) * 360, (.5f - (y + .5f) / 48) * 180); Hit h = nearest({0, 0, 0}, d, 0); float sea = d.y < 0 ? -H / d.y : 1e9f; fprintf(f, "%.2f ", std::min(60.f, std::min(h.t, sea))); } fprintf(f, "\n"); } fclose(f);
}
