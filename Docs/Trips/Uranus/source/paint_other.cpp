// Paints what the player sees at "The other half": the ice of Miranda, exactly where the pictures of Voyager stop. Behind and to the left is what it
// saw. Ahead is a plain, on which the mountains of the player come.
//   ./out/paint_other 8192 out/ [quick]
//   Other_far.ppm    360 x 180 degrees, from the eyes
//   Other_near.bin   the shape of the ground: columns, rows, and for every corner x y z. +Z is ahead, like in Unity. The picture goes over it from the eyes
#include <atomic>
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
// In metres
static const float R = 235800, EYES = 3.05f, DECK = 1.62f, RAIL = 1.49f; static const int POSTS = 16;
static const V SUN = look(-140, 24), URANUS = look(-46, 38);
static const V SUNLIGHT = V{1, .955f, .885f} * .98f, SHINE = V{.17f, .50f, .58f} * .16f, REST = V{.050f, .064f, .080f};
/// The middle of the part without a good map
static const float AHEAD = 18 * PI / 180;
static float chance(int i, int j, int k) { return (hash(i * 31 + 7, j * 17 + 3, k) & 0xffffff) / 16777215.f; }

static const float PIT[7] = {900, 260, 74, 21, 6.2f, 1.9f, .6f};
static float pits(float x, float z, float wide) {
  float h = 0; const float away = sqrtf(x * x + z * z); for (int k = 0; k < 7; k++) { if (PIT[k] < wide * 1.4f) break; if (away < PIT[k] * 1.3f) continue; float cell = PIT[k] * (k < 2 ? 5.5f : 3.4f); int i = (int)floorf(x / cell), j = (int)floorf(z / cell);
    for (int b = j - 1; b <= j + 1; b++) for (int a = i - 1; a <= i + 1; a++) { if (chance(a, b, 900 + k) > (k < 3 ? .42f : .50f)) continue; float r = PIT[k] * (.35f + .65f * powf(chance(a, b, 910 + k), 2)), dx = x - (a + .1f + .8f * chance(a, b, 920 + k)) * cell, dz = z - (b + .1f + .8f * chance(a, b, 930 + k)) * cell, d2 = (dx * dx + dz * dz) / (r * r); if (d2 > 3.6f) continue;
      float d = sqrtf(d2) * (1 + .07f * noise({dx / r * 1.6f, 3.5f + k, dz / r * 1.6f})), age = .30f + .70f * chance(a, b, 940 + k); h += age * r * (d < 1 ? std::max(-.17f, (d * d - 1) * .30f + .05f) : .05f * powf(d, -4.5f) * step(1.85f, 1.2f, d)); } }
  return h; }
/// Blocks of ice that once fell here. Every one has flat faces. BARE = how much of the ice you see
static float blocks(float x, float z, float wide, float &bare) {
  static const float SIZE[4] = {5.2f, 1.25f, .42f, .15f}, CELL[4] = {31, 5.4f, 1.9f, .62f}, MANY[4] = {.42f, .34f, .30f, .32f}; float most = 0; const float away = sqrtf(x * x + z * z);
  for (int k = 0; k < 4; k++) { if (SIZE[k] < wide * 1.2f || k == 0 && away < 17) continue; int i = (int)floorf(x / CELL[k]), j = (int)floorf(z / CELL[k]);
    for (int b = j - 1; b <= j + 1; b++) for (int a = i - 1; a <= i + 1; a++) {
      // They lie together in some places, and not at all in others
      if (chance(a, b, 500 + k) > MANY[k] * (.35f + 1.5f * step(-.2f, .4f, noise({a * CELL[k] / 21, 9.5f, b * CELL[k] / 21})))) continue; float s = SIZE[k] * (.28f + .72f * powf(chance(a, b, 510 + k), 2.2f)), px = (a + .15f + .7f * chance(a, b, 520 + k)) * CELL[k], pz = (b + .15f + .7f * chance(a, b, 530 + k)) * CELL[k], dx = (x - px) / s, dz = (z - pz) / s; if (dx * dx + dz * dz > 1.3f || sqrtf(px * px + pz * pz) < 2.3f + s) continue;
      float h = .62f; for (int f = 0; f < 9; f++) { float t = (f + .8f * chance(a * 9 + f, b, 540 + k)) / 9 * 2 * PI, steep = f % 3 == 0 ? .35f + .5f * chance(a * 9 + f, b, 550 + k) : 1.6f + 2.6f * chance(a * 9 + f, b, 550 + k), out = f % 3 == 0 ? .22f : .42f + .34f * chance(a * 9 + f, b, 560 + k); h = std::min(h, (out - (dx * cosf(t) + dz * sinf(t))) * steep + (f % 3 == 0 ? .34f : .05f)); }
      if (h * s > most) { most = h * s; bare = step(0, .06f, h); } } }
  return most; }
static float ridged(V p, int n) { float a = .5f, sum = 0, w = 1; for (int i = 0; i < n; i++) { float v = 1 - fabsf(noise(p)) * 1.9f; v = std::max(0.f, v); v *= v * w; sum += v * a; w = clamp(v * 1.9f); a *= .5f; p = p * 2.07f + V{3.1f, 1.7f, 5.3f}; } return sum; }
static float known(float x, float z) { float ahead = x * sinf(AHEAD) - z * cosf(AHEAD); return step(150, -1500, ahead + .16f * x); }
/// From the ground straight below the eyes, in metres. WIDE = the size of what is too small to see
static float highAt(float x, float z, float wide, float &bare) {
  const float away = sqrtf(x * x + z * z), k = known(x, z); float h = 0; bare = 0;
  if (away > 500) h += 1500 * powf(ridged({x / 5200 + 1.3f + .20f * noise({x / 1700, 21, z / 1700}) + .07f * noise({x / 560, 23, z / 560}), 4.5f, z / 5200 + .7f + .20f * noise({x / 1700, 22, z / 1700}) + .07f * noise({x / 560, 24, z / 560})}, wide > 60 ? 5 : wide > 12 ? 7 : 9), 1.35f) * k * step(700, 4200, away);
  // The land of long ridges: steps beside each other
  { float turn = x * .42f + z * .90f, bent = turn / 118 + .55f * noise({x / 330, 7, z / 330}) + .15f * noise({x / 90, 3, z / 90}), at = bent - floorf(bent), one = step(0, .38f, at) * step(1, .55f, at); h += k * step(70, 420, away) * one * (22 + 16 * noise({floorf(bent) * 3.7f, 1, turn / 900})); }
  const float calm = .30f + .70f * k; h += (17 * fbm({x / 260, 3, z / 260}, 4) * step(40, 260, away) + 2.3f * fbm({x / 47, 5, z / 47}, 4) * step(9, 60, away)) * calm + .36f * detail({x / 9.5f, 8, z / 9.5f}, 6, .52f, wide / 9.5f) * step(.5f, 7, away);
  if (wide < .5f) { float grain = detail({x / 1.1f, 2, z / 1.1f}, 7, .56f, wide / 1.1f); h += .060f * grain + .030f * fabsf(noise({x / .33f, 6, z / .33f + .4f * noise({x / .7f, 1, z / .7f})})); }
  h += pits(x, z, wide); if (wide < 3) h += blocks(x, z, wide, bare); return h; }
static float landAt(float x, float z, float wide, float &bare) { return -EYES + highAt(x, z, wide, bare) - (x * x + z * z) / (2 * R); }

static const float FURTHEST = 60000;
/// How far away the ground is in this direction, in metres. 0 = the sky
static float hitAt(V d, float from, float pixel) {
  float t = std::max(from, 1.2f), last = t, bare, before = 0; for (int i = 0; i < 1100 && t < FURTHEST; i++) { V p = d * t; float over = p.y - landAt(p.x, p.z, std::max(pixel * t * .7f, .002f), bare); if (over <= pixel * t * .12f) { float a = last, b = t; if (i > 0) for (int k = 0; k < 9; k++) { float m = (a + b) / 2; V q = d * m; (q.y - landAt(q.x, q.z, std::max(pixel * m * .7f, .002f), bare) <= 0 ? b : a) = m; } return b; }
    if (p.y > 1700 && d.y > 0) return 0; last = t; before = over; t += std::max(over * (t < 60 ? .30f : .38f), t * std::max(pixel * 1.1f, .0011f) + .004f); }
  return d.y < -.0008f && last < FURTHEST ? last : 0; }

/// The deck hangs above the ice, and the Sun shines past it
static float deckShade(V p) { auto on = [&](float y) { float t = (y - p.y) / SUN.y; return p + SUN * t; }; float s = 1; if (p.y > -1.6f) return 1; V q = on(-1.50f); float a = sqrtf(q.x * q.x + q.z * q.z); s = std::min(s, step(DECK - .015f, DECK + .02f, a)); q = on(-.555f); a = sqrtf(q.x * q.x + q.z * q.z); s = std::min(s, step(.016f, .040f, fabsf(a - RAIL))); q = on(-.98f); a = sqrtf(q.x * q.x + q.z * q.z); s = std::min(s, mix(.6f, 1, step(.004f, .02f, fabsf(a - RAIL))));
  // Where the light goes through the ring of posts
  float ax = SUN.x, az = SUN.z, l = sqrtf(ax * ax + az * az); ax /= l; az /= l; float along = p.x * ax + p.z * az, c = p.x * p.x + p.z * p.z - RAIL * RAIL, D = along * along - c; if (D > 0) for (int side = -1; side <= 1; side += 2) { float t = (-along + side * sqrtf(D)); if (t < 0) continue; float y = p.y + t * SUN.y / l; if (y < -1.5f || y > -.55f) continue; float x = p.x + ax * t, z = p.z + az * t, post = atan2f(x, -z) / (2 * PI) * POSTS, off = fabsf(post - roundf(post)) / POSTS * 2 * PI * RAIL; s = std::min(s, step(.020f, .042f, off)); }
  return s; }

static V groundAt(V d, float t, float pixel) {
  V p = d * t; float wide = std::max(pixel * t * .8f, .0025f), bare, b2; const float h = landAt(p.x, p.z, wide, bare), e = wide * 1.2f; V n = unit({-(landAt(p.x + e, p.z, wide, b2) - landAt(p.x - e, p.z, wide, b2)) / (2 * e), 1, -(landAt(p.x, p.z + e, wide, b2) - landAt(p.x, p.z - e, wide, b2)) / (2 * e)}); p.y = h;
  float sun = std::max(0.f, dot(n, SUN)); if (sun > 0) { float s = std::max(.03f, wide * 1.7f), l = 1; for (int i = 0; i < 30 && l > 0; i++) { V q = p + n * (wide * 1.2f) + SUN * s; float over = q.y - landAt(q.x, q.z, std::max(wide, s * .02f), b2); l = std::min(l, .5f + over / (.030f * s + wide)); s *= 1.38f; if (q.y > 1600) break; } sun *= step(0, 1, l); }
  // What is around it takes away a bit of the sky
  float ao = 0; { float s = std::max(.10f, wide * 3); for (int k = 0; k < 6; k++) { float a = k * 1.047f + 3 * chance((int)(p.x * 40), (int)(p.z * 40), 3); float up = (landAt(p.x + cosf(a) * s, p.z + sinf(a) * s, std::max(wide, s * .2f), b2) - p.y) / s; ao += std::max(0.f, up / sqrtf(1 + up * up)) / 6; } } ao = 1 - .85f * clamp(ao * 1.5f);
  sun *= deckShade(p); const float away = t; float cloud = fbm({p.x / 23, 6, p.z / 23}, 4) * step(4, 14, away) + .8f * fbm({p.x / 610, 2, p.z / 610}, 5) * step(200, 900, away), stain = detail({p.x / 2.3f, 4, p.z / 2.3f}, 5, .55f, wide / 2.3f), fine = wide < .1f ? noise({p.x / .045f, 5, p.z / .045f}) * .5f + noise({p.x / .017f, 9, p.z / .017f}) * .5f * (1 - step(.006f, .02f, wide)) : 0;
  // Frost lies on what is flat. On a steep side you see the ice
  float steep = step(.93f, .70f, n.y), ice = clamp(std::max(bare * steep, .85f * steep * step(-.4f, .2f, cloud)) + .25f * step(.15f, .5f, stain) * bare); V color = mix(V{.74f, .74f, .725f}, V{.33f, .47f, .55f}, ice * .85f) * (1 + .13f * cloud + .07f * stain + .13f * fine);
  color = mix(color, V{.42f, .39f, .35f}, .42f * step(.12f, .62f, stain * .7f + cloud * .35f) * (1 - ice)); V deep = V{.016f, .070f, .092f} * (.18f + .9f * ice) * ao; float shine = std::max(0.f, dot(n, URANUS));
  V light = SUNLIGHT * sun + SHINE * (shine * ao) + REST * ao + V{.115f, .108f, .100f} * (ao * ao * .75f); V c = color * light + deep * (.30f + .70f * sun);
  // Crystals that glitter close by
  if (sun > 0 && away < 16) { int i = (int)floorf(p.x / .021f), j = (int)floorf(p.z / .021f); float g = chance(i, j, 77); if (g > .985f) c = c + V{1, .98f, .94f} * (sun * (g - .985f) / .015f * .85f * step(16, 4, away)); }
  return c; }
static void write(const string &file, const vector<uint8_t> &img, int w, int h) { FILE *f = fopen(file.c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", w, h); fwrite(img.data(), 1, img.size(), f); fclose(f); }
int main(int argc, char **argv) {
  const int W = atoi(argv[1]), H = W / 2; const string out = argv[2]; const bool quick = argc > 3; makeStars(); auto way = [](float u, float v) { float a = (u - .5f) * 2 * PI, b = (.5f - v) * PI; return V{sinf(a) * cosf(b), sinf(b), -cosf(a) * cosf(b)}; };
  // First roughly, so that the exact search can begin close by
  const int lw = std::min(W, 2048), lh = lw / 2; vector<float> first((size_t)lw * lh); rows(lh, [&](int y) { for (int x = 0; x < lw; x++) first[(size_t)y * lw + x] = hitAt(way((x + .5f) / lw, (y + .5f) / lh), 0, 2 * PI / lw); });
  vector<float> nearest(first.size()); rows(lh, [&](int y) { for (int x = 0; x < lw; x++) { float n = 1e9f; for (int b = -2; b <= 2; b++) for (int a = -2; a <= 2; a++) { float t = first[(size_t)std::max(0, std::min(lh - 1, y + b)) * lw + (x + a + lw) % lw]; if (t > 0) n = std::min(n, t); } nearest[(size_t)y * lw + x] = n > 1e8f ? 0 : n; } }); printf("rough\n"); fflush(stdout);
  auto from = [&](float u, float v) { return nearest[(size_t)std::max(0, std::min(lh - 1, (int)(v * lh))) * lw + std::max(0, std::min(lw - 1, (int)(u * lw)))]; }; const float pixel = 2 * PI / W; vector<uint8_t> img((size_t)W * H * 3); vector<float> lin((size_t)W * H * 3);
  auto one = [&](float u, float v) { V d = way(u, v); if (d.y < -.88f) return V{.10f, .12f, .135f}; float f = from(u, v), t = f > 0 ? hitAt(d, f * .90f, pixel) : 0; return t > 0 ? groundAt(d, t, pixel) : sky(d, .85f) + sunAt(d, SUN, .06f, 1.6f, {1, .97f, .92f}); };
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c = one((x + .5f) / W, (y + .5f) / H); float *o = &lin[((size_t)y * W + x) * 3]; o[0] = c.x; o[1] = c.y; o[2] = c.z; } }); printf("once\n"); fflush(stdout);
  // Where something begins or ends, a pixel needs more than one look
  std::atomic<long> again(0); rows(H, [&](int y) { long n = 0; for (int x = 0; x < W; x++) { const float *o = &lin[((size_t)y * W + x) * 3]; V c = {o[0], o[1], o[2]}; float most = 0; const float me = powf(o[1] + .003f, .45f); for (int k = 0; k < 4; k++) { int xx = (x + (k == 0) - (k == 1) + W) % W, yy = std::max(0, std::min(H - 1, y + (k == 2) - (k == 3))); most = std::max(most, fabsf(powf(lin[((size_t)yy * W + xx) * 3 + 1] + .003f, .45f) - me)); }
    if (!quick && most > .085f) { n++; static const float AT[4][2] = {{.13f, .62f}, {.38f, .13f}, {.87f, .38f}, {.62f, .87f}}; c = film(c); for (int k = 0; k < 4; k++) c = c + film(one((x + AT[k][0]) / W, (y + AT[k][1]) / H)); c = c * .2f; } else c = film(c); uint8_t *p = &img[((size_t)y * W + x) * 3]; p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); } again += n; }); write(out + "Other_far.ppm", img, W, H); printf("%.1f percent looked at again\n", 100.0 * again / ((double)W * H)); printf("picture\n"); fflush(stdout);
  // The shape of the ground. Beyond FAR metres nobody sees depth any more
  const float FAR = 170; const int columns = 600, count = 118; vector<float> pitch(count); for (int j = 0; j < count; j++) { float a = j / (count - 1.f); pitch[j] = mix(-64, 3, powf(a, .82f)); } vector<float> at((size_t)(columns + 1) * count * 3); float close = 1e9f;
  rows(count, [&](int j) { for (int i = 0; i <= columns; i++) { float a = (i % columns / (float)columns - .5f) * 360, m = 0; int n = 0; float least = FAR; for (int k = 0; k < 5; k++) { V d = look(a + (k == 1) * .22f - (k == 2) * .22f, pitch[j] + (k == 3) * .2f - (k == 4) * .2f); float t = hitAt(d, 0, 2 * PI / 4096); if (t <= 0 || t > FAR) t = FAR; m += t; n++; least = std::min(least, t); if (k == 0 && t < FAR) m += t, n++; } float t = std::min(FAR, .5f * m / n + .5f * least); V d = look(i * 360.f / columns - 180, pitch[j]); float *o = &at[((size_t)j * (columns + 1) + i) * 3]; o[0] = d.x * t; o[1] = d.y * t; o[2] = -d.z * t; } });
  for (size_t i = 0; i < at.size(); i += 3) close = std::min(close, sqrtf(at[i] * at[i] + at[i + 1] * at[i + 1] + at[i + 2] * at[i + 2])); FILE *f = fopen((out + "Other_near.bin").c_str(), "wb"); int size[2] = {columns + 1, count}; fwrite(size, 4, 2, f); fwrite(at.data(), 4, at.size(), f); fclose(f); printf("%d x %d corners, %d triangles, closest %.2f m\n", size[0], size[1], columns * (count - 1) * 2, close);
}
