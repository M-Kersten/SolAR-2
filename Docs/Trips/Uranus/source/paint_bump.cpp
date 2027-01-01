// Paints what the player sees at "The big bump": Uranus as it may have been four billion years ago.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 paint_bump.cpp -o out/paint_bump && ./out/paint_bump 4096 out/
// Writes three pictures of 360 x 180 degrees:
//   Bump_sky.ppm     the sky of the young solar system: stars, and the dust that is left in the plane of the planets
//   Bump_planet.ppm  a map of young Uranus, with enough on it to see that it turns
//   Bump_world.ppm   the world that hits it. It never turns, so its light and shadows are painted on it
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
static const V SUN = look(-142, 24);                                    // Behind the player on the left, so most of the planet is lit
static const V UP = unit({.10f, 1, -.16f});                              // At a right angle to the plane of the planets

static V skyThen(V d) {
  V c = sky(d, .85f) + sunAt(d, SUN, .10f, 1.1f, {1, .93f, .80f});
  float up = asinf(clamp(dot(d, UP), -1, 1)) / DEG, away = acosf(clamp(dot(d, SUN), -1, 1)) / DEG;
  // What is left of the disk that all planets came from. It is brightest close to the Sun and has thin lanes in it
  float lanes = 1 + .34f * fbm({up * .55f, atan2f(d.x, -d.z) * 1.1f, 3}, 5, .55f) + .20f * noise(d * 9.f), wide = 7.5f + 2.5f * noise(d * 1.7f);
  float dust = expf(-powf(fabsf(up - 1.5f * noise(d * 1.3f)) / wide, 1.5f)) * lanes; c = c + mix(V{.021f, .0165f, .0125f}, V{.012f, .0135f, .0165f}, step(40, 150, away)) * (dust * (.62f + 1.9f * expf(-away / 34)));
  c = c * (1 - .28f * expf(-powf(up / (wide * .28f), 2)) * step(-.15f, .35f, noise({up * .8f, atan2f(d.x, -d.z) * 2.3f, 9})));
  // Lumps that never became a planet: small dots, more of them close to that plane
  for (int k = 0; k < 2; k++) { float cell = k ? 34.f : 17.f; V q = d * cell; int x = floorf(q.x), y = floorf(q.y), z = floorf(q.z); for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) for (int l = -1; l <= 1; l++) { uint32_t s = hash(x + i, y + j, z + l + 77 * k); auto r = [&](int n) { return (hash(s & 0xffff, s >> 16, n) & 0xffff) / 65536.f; };
      V m = V{x + i + r(1), y + j + r(2), z + l + r(3)} * (1 / cell); float size = len(m); if (fabsf(size - 1) > .55f / cell) continue; m = m * (1 / size); float off = asinf(clamp(dot(m, UP), -1, 1)) / DEG; if (r(4) > .62f * expf(-off * off / 90)) continue; float a = len(d - m) / DEG, w = .030f + .040f * r(5) * r(5); c = c + mix(V{1, .86f, .70f}, V{.75f, .88f, 1}, r(6)) * (.30f * (.4f + r(7)) * expf(-powf(a / w, 2))); } }
  return c;
}
/// lat and lon in degrees
static V planet(V n) {
  float lat = asinf(clamp(n.y, -1, 1)) / DEG; V w = n + V{noise(n * 2.6f), 0, noise(n * 2.6f + V{4, 4, 4})} * .05f; float wind = lat + 3.4f * fbm(V{n.x, n.y * 1.8f, n.z} * 2.4f, 4) + 1.1f * fbm(V{w.x, w.y * 4, w.z} * 8.f, 4, .6f);
  static const Curve bands{{{-90, rgb(0x5fa5b0)}, {-66, rgb(0x7dbdc4)}, {-52, rgb(0x4d97a4)}, {-40, rgb(0x9ed4d5)}, {-29, rgb(0x5aa6b1)}, {-19, rgb(0xb9e2dd)}, {-8, rgb(0x6cb6bd)}, {1, rgb(0xd3ede2)}, {10, rgb(0x74bcc1)}, {20, rgb(0x4e9ba8)}, {30, rgb(0xa6d9d7)}, {43, rgb(0x57a2ae)}, {57, rgb(0x8ecbcd)}, {72, rgb(0x62a9b3)}, {90, rgb(0x4f98a5)}}};
  V c = bands.at(wind); float fine = fbm(V{w.x, w.y * 7, w.z} * 7.f, 6, .58f); c = c * (1 + .17f * fine);
  // Long white streaks of ice, and storms. Without those nobody would see it turn
  float streak = step(.10f, .52f, fbm(V{w.x * 1.3f, w.y * 10, w.z * 1.3f} * 3.1f, 6, .6f)) * step(.0f, .30f, noise(n * 2.1f + V{8, 1, 3}) + .12f); c = mix(c, V{.90f, .97f, .97f}, .55f * streak);
  static const float LO[] = {-150, -62, 18, 77, 128, -18, 170, -105}, LA[] = {-24, 31, -33, 14, 40, -52, 6, -6}, SZ[] = {13, 10, 15, 8, 9, 7, 7, 6}; static const bool PALE[] = {0, 1, 0, 1, 0, 1, 1, 0};
  for (int i = 0; i < 8; i++) { V m = look(LO[i], LA[i]), r = unit(cross({0, 1, 0}, m)), u = cross(m, r); float x = dot(n, r) / (SZ[i] * DEG) * .62f, y = dot(n, u) / (SZ[i] * DEG) * 1.05f, q = sqrtf(x * x + y * y); if (dot(n, m) < 0 || q > 2.2f) continue; float a = atan2f(y, x), swirl = .5f + .5f * sinf(a * 2 + q * 7.5f + 1.3f * noise(n * 30.f)); float in = expf(-powf(q, 3.2f)), rim = expf(-powf((q - 1.08f) / .22f, 2));
    V spot = PALE[i] ? mix(rgb(0xe9f6f1), rgb(0xa8d8d8), swirl) : mix(rgb(0x2c6877), rgb(0x47899a), swirl); c = mix(c, spot, .86f * in); c = mix(c, V{.92f, .98f, .97f}, .46f * rim * (.6f + .4f * swirl)); }
  return c;
}
// Craters: the depth at a point of the ball. Every size has its own cells
static float craters(V p, float size, float often, int seed, float *fresh = nullptr) {
  V q = p * (1 / size); int x = floorf(q.x), y = floorf(q.y), z = floorf(q.z); float h = 0;
  for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { uint32_t s = hash(x + i, y + j, z + k + seed * 71); auto r = [&](int n) { return (hash(s & 0xffff, s >> 16, n) & 0xffff) / 65536.f; }; if (r(1) > often) continue;
    V m = V{x + i + .2f + .6f * r(2), y + j + .2f + .6f * r(3), z + k + .2f + .6f * r(4)}; if (fabsf(len(m * size) - 1) > .55f * size) continue; V on = unit(m * size) * (1 / size); float w = .14f + .44f * r(5) * r(5), d = len(q - on) / w; d *= 1 + .10f * noise(p * (3 / (w * size)) + V{r(6) * 9, 0, 0}); if (d > 2.6f) continue;
    float bowl = d < 1 ? std::max((d * d - 1) * .62f, -.42f) : 0, rim = .26f * expf(-powf((d - 1) / (d < 1 ? .14f : .34f), 2)), hill = r(7) > .55f ? .22f * expf(-powf(d / .20f, 2)) : 0; h += (bowl + rim + hill) * w * size; if (fresh && r(8) > .82f) *fresh = std::max(*fresh, expf(-d * .9f) * (.6f + .4f * noise(p * (9 / (w * size))))); }
  return h;
}
static float ground(V n, float &melt, float &fresh) {
  V w = n + V{noise(n * 2.3f), noise(n * 2.3f + V{9, 2, 4}), noise(n * 2.3f + V{3, 8, 1})} * .10f; float big = fbm(w * 1.7f, 6, .55f); float h = .034f * big + .010f * fbm(w * 9.f, 6, .58f) + .0028f * fbm(n * 48.f, 5, .6f); fresh = 0;
  h += craters(n, .62f, .75f, 1) * .75f + craters(n, .30f, .68f, 2) * .85f + craters(n, .145f, .58f, 3, &fresh) * .9f + craters(n, .070f, .45f, 4, &fresh) + craters(n, .034f, .36f, 5) + craters(n, .017f, .28f, 6);
  // It is so young that the rock is still melted in the deepest cracks
  float ridge = 1 - fabsf(fbm(w * 2.3f + V{5, 3, 7}, 6, .56f)) * 5.2f, low = step(.03f, -.16f, big); melt = step(.70f, .97f, ridge) * low; h -= .011f * step(.55f, .95f, ridge) * low; return h;
}
static V world(V n) {
  float melt, fresh, no; float h = ground(n, melt, fresh); V r = unit(cross({0, 1, 0}, n)), u = cross(n, r); const float e = .0011f; float hr = ground(unit(n + r * e), no, no), hu = ground(unit(n + u * e), no, no); V m = unit(n - r * ((hr - h) / e * 1.05f) - u * ((hu - h) / e * 1.05f));
  float l = std::max(0.f, dot(m, SUN)), day = step(-.10f, .22f, dot(n, SUN)); // The shadows of what is higher towards the Sun
  float shade = 1; V along = unit(SUN - n * dot(n, SUN)); float climb = dot(n, SUN) / std::max(.05f, sqrtf(1 - powf(dot(n, SUN), 2))); for (int i = 1; i <= 9; i++) { float s = .004f * powf(1.55f, i), a, b; float other = ground(unit(n + along * s), a, b); shade = std::min(shade, 1 - step(0, .010f, other - (h + s * climb))); if (s > .16f) break; }
  V rock = mix(rgb(0x6d625a), rgb(0xa89a8a), clamp(.5f + 1.25f * fbm(n * 2.4f + V{4, 4, 4}, 6, .6f))); rock = mix(rock, rgb(0x8d6f58), .55f * step(.05f, .4f, fbm(n * 3.3f + V{1, 7, 2}, 5))); float ice = step(.022f, .046f, h + .012f * fbm(n * 14.f, 4)) + .8f * fresh; rock = mix(rock, rgb(0xd9e2e4), clamp(.75f * ice)); rock = rock * (1 + .16f * fbm(n * 60.f, 4));
  float hollow = clamp(1 + (h - .5f * (hr + hu)) * 0 + std::min(0.f, h + .012f) * 14, .45f, 1); V c = rock * ((powf(l, .92f) * day * (.08f + .92f * shade) * 1.45f + .030f) * hollow); c = c * V{1.05f, 1, .93f};
  return c + mix(V{.55f, .07f, .01f}, V{1.6f, .55f, .10f}, melt * melt) * (melt * .85f);
}
int main(int n, char **a) {
  const int W = atoi(a[1]); const string out = a[2]; const string only = n > 3 ? a[3] : ""; makeStars();
  if (only.empty() || only == "sky") save("Bump_sky", W, out, skyThen); if (only.empty() || only == "planet") save("Bump_planet", W / 2, out, planet); if (only.empty() || only == "world") save("Bump_world", W, out, world, W > 2048 ? 1 : 2);
}
