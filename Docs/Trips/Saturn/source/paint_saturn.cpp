// Paints the skies of the new places at Saturn, with the brushes of ../../../Planets/source/paint_space.cpp (its axes too: x = right, y = up, -z = straight ahead).
//   clang++ -O3 -ffast-math -std=c++17 paint_saturn.cpp -o paint_saturn && ./paint_saturn waves 8192 out/
#define main paint_space_main
#ifdef HERE
#include "paint_space.cpp"
#else
#include "../../../Planets/source/paint_space.cpp"
#endif
#undef main

static float angle(V a, V b) { return acosf(clamp(dot(a, b), -1, 1)) / DEG; }
static const float FLAT = .902f;   // Saturn turns so fast that it is not round
static const Curve BANDS{{{0, rgb(0xecdcb4)}, {6, rgb(0xf2e4c0)}, {14, rgb(0xddc697)}, {21, rgb(0xe9d6a9)}, {28, rgb(0xcdb588)}, {35, rgb(0xdfcb9d)}, {43, rgb(0xbca880)}, {51, rgb(0xccbc94)}, {60, rgb(0xaaa07f)}, {68, rgb(0xb7ad8c)}, {75, rgb(0x938f7b)}, {81, rgb(0x7d8078)}, {90, rgb(0x6b7470)}}};
// From above it is golden, and the water-blue of the pole stays inside the jet stream with six corners. 1 = that is how it is painted.
// WARM = how much of that gold there is from the side
static float FROM_ABOVE = 0; static const float WARM = .85f;
static const Curve GOLD{{{0, rgb(0xf0dcaa)}, {6, rgb(0xf8e6b8)}, {14, rgb(0xe6c88a)}, {21, rgb(0xf2d8a0)}, {28, rgb(0xd6b272)}, {35, rgb(0xecca8c)}, {43, rgb(0xcfa864)}, {49, rgb(0xe8c684)}, {55, rgb(0xd2aa66)}, {61, rgb(0xe4c07c)}, {67, rgb(0xcaa262)}, {72, rgb(0xdab474)}, {90, rgb(0xc8a062)}}};
static const Curve POLE{{{70, rgb(0xb4b096)}, {77, rgb(0x9ba89c)}, {79, rgb(0x86a0a2)}, {82, rgb(0x76949c)}, {84, rgb(0x89a2a2)}, {86.5f, rgb(0x6a8890)}, {89, rgb(0x4a6874)}, {90, rgb(0x2c424c)}}};
// How much light the rings stop, from the inside out in radii of the planet: C, B, the Cassini division, A with its gap
static const Curve DENSE{{{1.235f, {0, 0, 0}}, {1.245f, {.12f, 0, 0}}, {1.50f, {.22f, 0, 0}}, {1.525f, {.28f, 0, 0}}, {1.535f, {.82f, 0, 0}}, {1.65f, {.93f, 0, 0}}, {1.945f, {.96f, 0, 0}}, {1.952f, {.10f, 0, 0}}, {2.02f, {.16f, 0, 0}}, {2.03f, {.72f, 0, 0}}, {2.21f, {.62f, 0, 0}}, {2.2135f, {.02f, 0, 0}}, {2.2165f, {.02f, 0, 0}}, {2.22f, {.60f, 0, 0}}, {2.267f, {.55f, 0, 0}}, {2.272f, {0, 0, 0}}}};

// Colour of the clouds, before there is light on it. LAT and LON in degrees, PIXEL = how large a pixel is there, in degrees
static V clouds_(float lat, float lon, float pixel) {
  const float wave = lat + .55f * noise({lon / 14, lat / 3, 2}) + .18f * noise({lon / 4, lat, 4}) + .05f * noise({lon * 1.1f, lat * 4, 6});
  V a = mix(BANDS.at(fabsf(wave)), GOLD.at(fabsf(wave)), WARM); if (FROM_ABOVE > 0) { const float r = 90 - lat, side = 14.2f / cosf(fmodf(fabsf(lon) + 30, 60) * DEG - 30 * DEG); const float six = r * 14.2f / side, soft = .35f * noise({lon / 7, lat / 2, 3}); a = mix(GOLD.at(fabsf(wave)), POLE.at(clamp(90 - mix(r, six, step(8, 13.5f, r)) + soft, 70, 90)), step(1.1f, -1.3f, r - side + soft)); } a = a * (1 + .075f * fbm({lon / 40, wave * 1.4f, 7}, 5, .6f) + .10f * detail({lon / 9, wave * 3.1f, 9}, 6, .62f, pixel * 3) + .05f * detail({lon / 2.5f, wave * 11, 15}, 5, .6f, pixel * 11));
  return a;
}

// A ball of clouds in the sky. MIDDLE and size in radii of the planet, NORTH = its pole
static V saturnIn(V c, V d, V middle, V north, V sun, int W, float air = 1) {
  auto squash = [&](V p) { return p + north * (dot(p, north) * (1 / FLAT - 1)); }; const V a1 = unit(cross(north, fabsf(north.y) < .9f ? V{0, 1, 0} : V{1, 0, 0})), a2 = cross(north, a1);
  V o = squash(middle * -1), e = squash(d); const float k = len(e); e = e * (1 / k); const float b = dot(o, e), q = b * b - dot(o, o) + 1, miss = sqrtf(std::max(0.f, dot(o, o) - b * b)); if (b > 0) return c;
  if (q < 0) { const V n = unit(o + e * -b); return c + V{.60f, .52f, .38f} * (step(-.1f, .35f, dot(n, sun)) * air * (.5f * expf(-(miss - 1) * 420) + .05f * expf(-(miss - 1) * 70))); }
  const float t = (-b - sqrtf(q)) / k; const V p = d * t - middle, s = squash(p), n = unit(squash(s)); const float lat = asinf(clamp(dot(s, north), -1, 1)) / DEG, lon = atan2f(dot(p, a1), dot(p, a2)) / DEG, mu = std::max(0.f, dot(n, d * -1)), l0 = dot(n, sun), l = .5f * (l0 + sqrtf(l0 * l0 + .010f)) - .006f; // Haze above the clouds makes the evening soft
  V a = clouds_(lat, lon, 360.f / W * t / std::max(.15f, mu)); { const float r = 90 - lat, side = 14.2f / cosf(fmodf(fabsf(lon) + 30, 60) * DEG - 30 * DEG); a = a * (1 - .28f * expf(-powf((r - side) / 1.1f, 2))); } // The jet stream with six corners
  V r = a * (powf(std::max(0.f, l), .9f) * 1.18f * (.4f + .6f * powf(mu, .5f)));
  { const float up = dot(sun, north), g = -dot(p, north) / up; if (g > 0) { float dark = 0; for (int i = -3; i <= 3; i++) dark += DENSE.at(len(p + sun * (g * (1 + i * .004f)))).x / 7; r = r * (1 - .93f * dark); } } // The shadow of the rings
  r = r + a * V{.9f, .95f, 1.1f} * (.020f * step(.5f, -.6f, l)); r = r * (1 + .22f * FROM_ABOVE) + a * V{1.05f, .95f, .78f} * (.045f * FROM_ABOVE * step(.35f, -.35f, l0)); // The rings light the night up a bit
  return mix(r, V{.62f, .55f, .42f} * std::max(0.f, l + .1f), powf(1 - mu, 4) * .5f * air);
}

// In the gap where a small moon lives: Saturn is 52 degrees wide, and its middle is as high as the rings
static void waves(int W, const string &out) {
  const float yaw = setting("YAW", -38); const V middle = look(yaw, 0) * (136505 / 60268.f), sun = look(yaw + setting("SUNYAW", -142), setting("SUNPITCH", 20));
  save("Saturn_Waves_Sky", W, out, [&](V d) { V c = sky(d, .62f) + sunAt(d, sun, .056f, .75f); c = saturnIn(c, d, middle, {0, 1, 0}, sun, W);
    // The other rings, far outside: only a thin line of light
    const float back = dot(d, look(yaw, 0)); if (back < .2f) c = c + V{.50f, .46f, .38f} * (.55f * expf(-powf((d.y / DEG + .16f) / .035f, 2)) + .10f * expf(-powf((d.y / DEG + .06f) / .10f, 2))) * step(.2f, -.3f, back); return c; });
}

// Where a ray from O along D goes into the planet, or -1. NORTH = its pole
static float into(V o, V d, V north) {
  auto squash = [&](V p) { return p + north * (dot(p, north) * (1 / FLAT - 1)); }; const V a = squash(o), e = squash(d); const float ee = dot(e, e), b = dot(a, e), q = b * b - ee * (dot(a, a) - 1); if (q < 0) return -1; const float t = (-b - sqrtf(q)) / ee; return t > 0 ? t : -1;
}
static const Curve ICE{{{1.235f, rgb(0x6d655a)}, {1.52f, rgb(0x8a8172)}, {1.54f, rgb(0xcbb993)}, {1.66f, rgb(0xd9c9a4)}, {1.80f, rgb(0xe9dcbb)}, {1.945f, rgb(0xe6dabc)}, {1.955f, rgb(0x8b8375)}, {2.02f, rgb(0x968e80)}, {2.03f, rgb(0xcdc3ab)}, {2.15f, rgb(0xd2c9b3)}, {2.27f, rgb(0xc4bca9)}}};
// The rings from above: how much of what is behind them they hide (first), and their colour in the sunlight
static std::pair<float, V> ringAt(float r, float pixel) {
  float a = DENSE.at(r).x; if (r > 2.27f || r < 1.236f) a = 0; const float deep = r > 1.53f && r < 1.95f ? .34f : r > 2.025f ? .13f : .30f;
  const float lines = fbm({r * 46, 3, 5}, 3, .6f) + .8f * detail({r * 210, 8, 2}, 5, .62f, pixel * 210); a = clamp(a * (1 + deep * lines), 0, 1); V c = ICE.at(r) * (1 + .5f * deep * lines); c = c * (.25f + .85f * powf(a, .7f));
  const float f = expf(-powf((r - 2.326f) / .0022f, 2)); if (f > a) { a = f * .5f; c = V{.75f, .72f, .66f}; } return {a, c};
}

// Above the north pole. The rings are around the planet like a big halo
static void harp(int W, const string &out) {
  FROM_ABOVE = 1;
  const V C = look(setting("YAW", 3), setting("PITCH", 7)), up = unit(V{0, 1, 0} - C * C.y); const float far = setting("FAR", 2.95f), tilt = setting("TILT", 35) * DEG; const V north = C * -cosf(tilt) + up * sinf(tilt), away = C * sinf(tilt) + up * cosf(tilt), side = cross(away, north), middle = C * far;
  const float high = 18 * DEG, turn = setting("SUNTURN", 285) * DEG; const V sun = unit(north * sinf(high) + (side * sinf(turn) + away * cosf(turn)) * cosf(high)); printf("sun at yaw %.1f, height %.1f\n", atan2f(sun.x, -sun.z) / DEG, asinf(sun.y) / DEG);
  save("Saturn_Harp_Sky", W, out, [&](V d0) {
    V total{0, 0, 0}; const V r1 = unit(cross(d0, V{0, 1, .01f})), r2 = cross(d0, r1); const float px = 2 * float(M_PI) / W; const int N = angle(d0, C) < 60 ? 2 : 1;
    for (int k = 0; k < N * N; k++) {
      const V d = unit(d0 + r1 * (((k % N) + .5f) / N * px - px / 2) + r2 * (((k / N) + .5f) / N * px - px / 2)); V c = sky(d, .55f) + sunAt(d, sun, .056f, .6f); const float hit = into(middle * -1, d, north); c = saturnIn(c, d, middle, north, sun, W);
      const float t = dot(middle, north) / dot(d, north); if (t > 0 && (hit < 0 || t < hit)) { const V p = d * t - middle; const float r = len(p), pixel = px * t / std::max(.2f, fabsf(dot(d, north))); auto [a, ice] = ringAt(r, pixel);
        if (a > 0) { const bool dark = into(p, sun, north) > 0; V lit = ice * (dark ? .030f : .98f) + (dark ? V{.010f, .009f, .007f} : V{0, 0, 0}); c = c * (1 - a) + lit * std::min(1.f, a * 1.15f); } }
      total = total + c * (1.f / (N * N)); }
    return total; });
  FILE *f = fopen((out + "Harp_places.json").c_str(), "w"); auto v = [](V p) { return "[" + std::to_string(p.x) + ", " + std::to_string(p.y) + ", " + std::to_string(-p.z) + "]"; }; fprintf(f, "{\"middle\": %s, \"north\": %s, \"away\": %s, \"sun\": %s, \"far\": %f}\n", v(C).c_str(), v(north).c_str(), v(away).c_str(), v(sun).c_str(), far); fclose(f);
}

// The sky of Enceladus, close to its south pole. Saturn is a thick crescent there, upside down, and the rings are only a line: Enceladus goes around in the same plane
static void enceladus(int W, const string &out) {
  const V T = look(-9, 15.5f), up = unit(V{0, 1, 0} - T * T.y), north = up * -1, sun = look(45, 14), middle = T * (238040 / 60268.f); printf("the sun is %.1f degrees below the rings\n", -asinf(dot(sun, north)) / DEG);
  save("Saturn_Enceladus_Sky", W, out, [&](V d) {
    V c = sky(d, .60f) + sunAt(d, sun, .056f, 1.0f); c = saturnIn(c, d, middle, north, sun, W); const float off = asinf(clamp(dot(d, up), -1, 1)) / DEG, side = angle(d, T);
    c = c + V{.86f, .80f, .66f} * (.95f * expf(-powf(off / .034f, 2)) * step(35.1f, 34.4f, side)) + V{.62f, .70f, .84f} * (.016f * (expf(-powf(off / 1.1f, 2)) + .7f * expf(-fabsf(off) / 3.2f)) * (1 + 7 * expf(-angle(d, sun) / 11)));
    return c; });
}

// From Iapetus. Its way around the planet is tilted, so it is the only large moon that sees the rings open. It is at the equator there, so the rings stand upright.
// Saturn is a picture of its own: it is only as wide as a thumb at arm's length, and has to be sharp. The sky itself has the stars and the Sun.
static void iapetus(int W, const string &out) {
  const V T = look(-38, 27), right = unit(cross(T, V{0, 1, 0})), up = cross(right, T), sun = look(117, 25); const float open = setting("OPEN", 14) * DEG, lean = 14 * DEG;
  const V north = unit((right * -cosf(lean) + up * sinf(lean)) * cosf(open) - T * sinf(open)), middle = T * (3560800 / 60268.f);
  save("Saturn_Iapetus_Sky", W, out, [&](V d) { return sky(d, .85f) + sunAt(d, sun, .056f, 1.0f); });
  const int S = 1024, ss = 5; const float wide = tanf(2.7f * DEG); vector<uint8_t> img((size_t)S * S * 4);
  rows(S, [&](int y) { for (int x = 0; x < S; x++) {
    V total{0, 0, 0}; float cover = 0;
    for (int k = 0; k < ss * ss; k++) {
      const float u = ((x + ((k % ss) + .5f) / ss) / S * 2 - 1) * wide, v = (1 - (y + ((k / ss) + .5f) / ss) / S * 2) * wide, px = 2 * wide / S; const V d = unit(T + right * u + up * v);
      const float hit = into(middle * -1, d, north); V c{0, 0, 0}; float a = 0; if (hit > 0) { c = saturnIn(c, d, middle, north, sun, 60000); a = 1; }
      const float t = dot(middle, north) / dot(d, north); if (t > 0 && (hit < 0 || t < hit)) { const V p = d * t - middle; auto [b, ice] = ringAt(len(p), px * t / std::max(.12f, fabsf(dot(d, north))) / ss);
        if (b > 0) { const bool dark = into(p, sun, north) > 0; const V lit = ice * (dark ? .02f : 1.05f); c = c * (1 - b) + lit * std::min(1.f, b * 1.1f); a = a + (1 - a) * b; } }
      total = total + c; cover += a; }
    const float n = 1.f / (ss * ss); total = total * n; cover *= n; uint8_t *p = &img[((size_t)y * S + x) * 4]; const V c = film(cover > 0 ? total * (1 / cover) : V{.6f, .55f, .45f}); p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); p[3] = uint8_t(255 * cover + .5f); } });
  savePam(out + "Saturn_Iapetus_Planet.pam", S, S, img);
}

int main(int n, char **a) { makeStars(); const string what = a[1], out = a[3]; const int W = atoi(a[2]); if (what == "waves") waves(W, out); if (what == "harp") harp(W, out); if (what == "enceladus") enceladus(W, out); if (what == "iapetus") iapetus(W, out); return 0; }
