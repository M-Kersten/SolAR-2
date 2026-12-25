// Paints what you see around you at Earth, Jupiter, Saturn, Uranus and Neptune, as one picture of everything around the eye.
//   clang++ -O3 -ffast-math -std=c++17 paint_space.cpp -o paint_space && ./paint_space jupiter 8192 out/
// x = right, y = up, -z = straight ahead. The middle of the picture is straight ahead, its top row is straight up.
// Writes NAME.ppm, NAME_light.pfm (small, for lighting objects) and, where the clouds move, NAME_flow.ppm.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <thread>
#include <vector>
#include <atomic>
using std::string; using std::vector;
const float PI = 3.14159265f, DEG = PI / 180;

struct V { float x = 0, y = 0, z = 0; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static V operator*(float s, V a) { return a * s; }
static V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static float len(V a) { return sqrtf(dot(a, a)); }
static V unit(V a) { return a * (1 / len(a)); }
static float mix(float a, float b, float t) { return a + (b - a) * t; }
static V mix(V a, V b, float t) { return a + (b - a) * t; }
static float clamp(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
static float step(float a, float b, float x) { float t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }
static V rgb(uint32_t c) { auto f = [](float v) { v /= 255; return v <= .04045f ? v / 12.92f : powf((v + .055f) / 1.055f, 2.4f); }; return {f(c >> 16 & 255), f(c >> 8 & 255), f(c & 255)}; }
static V look(float yaw, float pitch) { yaw *= DEG; pitch *= DEG; return {sinf(yaw) * cosf(pitch), sinf(pitch), -cosf(yaw) * cosf(pitch)}; }

static uint32_t hash(int x, int y, int z) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + 974711u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; return h ^ (h >> 13); }
static float noise(V p) { // Smooth noise between about -1 and 1
  int x = (int)floorf(p.x), y = (int)floorf(p.y), z = (int)floorf(p.z); float fx = p.x - x, fy = p.y - y, fz = p.z - z;
  auto fade = [](float t) { return t * t * t * (t * (t * 6 - 15) + 10); };
  auto g = [&](int i, int j, int k) { uint32_t h = hash(x + i, y + j, z + k); float a = fx - i, b = fy - j, c = fz - k; int s = h & 15; float u = s < 8 ? a : b, v = s < 4 ? b : (s == 12 || s == 14) ? a : c; return ((s & 1) ? -u : u) + ((s & 2) ? -v : v); };
  float u = fade(fx), v = fade(fy), w = fade(fz);
  return mix(mix(mix(g(0, 0, 0), g(1, 0, 0), u), mix(g(0, 1, 0), g(1, 1, 0), u), v), mix(mix(g(0, 0, 1), g(1, 0, 1), u), mix(g(0, 1, 1), g(1, 1, 1), u), v), w);
}
static float fbm(V p, int n, float gain = .5f) { float s = 0, a = 1, t = 0; for (int i = 0; i < n; i++) { s += a * noise(p); t += a; a *= gain; p = {p.x * 2.03f + 17.1f, p.y * 2.03f + 5.3f, p.z * 2.03f + 9.7f}; } return s / t; }

template <class F> static void rows(int n, F f) { std::atomic<int> next{0}; vector<std::thread> t; for (unsigned i = 0; i < std::thread::hardware_concurrency(); i++) t.emplace_back([&] { for (int y; (y = next++) < n;) f(y); }); for (auto &x : t) x.join(); }
struct Grid { int w, h, n; vector<float> d; Grid(int w, int h, int n) : w(w), h(h), n(n), d((size_t)w * h * n) {} float *at(int x, int y) { return &d[((size_t)y * w + x) * n]; }
  void get(float x, float y, float *o) const { x = clamp(x, 0, w - 1.001f); y = clamp(y, 0, h - 1.001f); int i = (int)x, j = (int)y; float u = x - i, v = y - j; const float *a = &d[((size_t)j * w + i) * n], *b = a + n, *c = a + (size_t)w * n, *e = c + n; for (int k = 0; k < n; k++) o[k] = (a[k] * (1 - u) + b[k] * u) * (1 - v) + (c[k] * (1 - u) + e[k] * u) * v; }
  // The same along smooth curves. Straight lines show up as a sawtooth where the wind changes fast
  void smooth(float x, float y, float *o) const { x = clamp(x, 1, w - 2.001f); y = clamp(y, 1, h - 2.001f); int i = (int)x, j = (int)y; auto curve = [](float t, float *c) { c[0] = t * (t * (2 - t) - 1) / 2; c[1] = (t * t * (3 * t - 5) + 2) / 2; c[2] = t * (t * (4 - 3 * t) + 1) / 2; c[3] = t * t * (t - 1) / 2; }; float cx[4], cy[4]; curve(x - i, cx); curve(y - j, cy);
    for (int k = 0; k < n; k++) o[k] = 0; for (int b = 0; b < 4; b++) for (int a = 0; a < 4; a++) { const float *p = &d[((size_t)(j + b - 1) * w + i + a - 1) * n]; float c = cx[a] * cy[b]; for (int k = 0; k < n; k++) o[k] += c * p[k]; } } };

// First hit of a ray with a ball (or -1)
static float hit(V o, V d, float r) { float b = dot(o, d), c = dot(o, o) - r * r, q = b * b - c; if (q < 0) return -1; float t = -b - sqrtf(q); return t > 0 ? t : -1; }

// --- Stars: the same sky everywhere, because the stars are so far away that a trip between planets changes nothing ---
struct Star { V d; float size, power; V tint; };
static vector<Star> STARS; static vector<vector<int>> CELLS; const int CW = 180, CH = 90;
static void uvOf(V d, float &u, float &v) { u = atan2f(d.x, -d.z) / (2 * PI) + .5f; v = .5f - asinf(clamp(d.y, -1, 1)) / PI; }
static const V GALAXY = unit({.55f, .62f, .56f});
static void makeStars() {
  auto r = [](int i, int k) { return (hash(i, k, 7) & 0xffffff) / 16777216.f; }; CELLS.resize(CW * CH);
  for (int i = 0; i < 26000; i++) {
    float z = r(i, 1) * 2 - 1, a = r(i, 2) * 2 * PI, q = sqrtf(1 - z * z); V d = {q * cosf(a), z, q * sinf(a)};
    float band = fabsf(dot(d, GALAXY)); if (r(i, 3) > .32f + .68f * expf(-band * band * 14)) continue;
    float m = r(i, 4), p = .05f * powf(m + 2e-3f, -.62f); float t = r(i, 5);
    STARS.push_back({d, .034f + .016f * std::min(p, 2.f), std::min(p, 2.6f), t < .25f ? V{.72f, .83f, 1} : t < .75f ? V{1, .98f, .94f} : V{1, .82f, .62f}});
  }
  for (int i = 0; i < (int)STARS.size(); i++) { float u, v; uvOf(STARS[i].d, u, v); int cx = u * CW, cy = v * CH, wide = std::min(CW / 2, 1 + (int)(1.2f / std::max(.01f, sinf(v * PI)))); for (int y = -1; y <= 1; y++) for (int x = -wide; x <= wide; x++) if (cy + y >= 0 && cy + y < CH) CELLS[(cy + y) * CW + ((cx + x) % CW + CW) % CW].push_back(i); }
}
static V sky(V d, float power = 1) {
  float u, v; uvOf(d, u, v); V c;
  for (int i : CELLS[std::min(CH - 1, (int)(v * CH)) * CW + std::min(CW - 1, (int)(u * CW))]) { const Star &s = STARS[i]; V e = d - s.d; float q = dot(e, e) / (s.size * s.size * DEG * DEG); if (q < 9) c = c + s.tint * (s.power * expf(-q * 1.4f)); }
  float band = dot(d, GALAXY), glow = expf(-band * band * 16), dust = fbm(d * 6.f, 8, .6f);
  c = c + V{.0066f, .0062f, .0070f} * (glow * clamp(.7f + 1.3f * fbm(d * 3.2f, 7, .6f)) * (1 - .75f * step(-.1f, .4f, dust) * expf(-band * band * 60)));
  return c * power;
}
static V sunAt(V d, V sun, float size, float power, V tint = {1, .97f, .92f}) { // The true size of the Sun, with some glare around it
  float a = acosf(clamp(dot(d, sun), -1, 1)) / DEG, r = size / 2; float disc = 1 - step(r * .92f, r * 1.08f + .02f, a);
  return tint * (disc * 30 + power * (.9f * expf(-a / .35f) + .16f * expf(-a / 1.8f) + .018f * expf(-a / 9)));
}

using Painter = std::function<V(V)>;
static V film(V c) { auto f = [](float x) { x = std::max(0.f, x); return x < .6f ? x : .6f + .4f * (1 - expf(-(x - .6f) / .4f)); }; return {f(c.x), f(c.y), f(c.z)}; }
static uint8_t code(float x) { x = clamp(x); return (uint8_t)(255 * (x <= .0031308f ? 12.92f * x : 1.055f * powf(x, 1 / 2.4f) - .055f) + .5f); }
static void save(const string &name, int W, const string &out, Painter paint, int ss = 2) {
  int H = W / 2, LW = 1024, LH = 512, k = std::max(1, W / LW); vector<uint8_t> img((size_t)W * H * 3); vector<float> light(LW * LH * 3); vector<std::vector<float>> rowsum(H);
  rows(H, [&](int y) { rowsum[y].assign(LW * 3, 0); for (int x = 0; x < W; x++) { V c; for (int j = 0; j < ss; j++) for (int i = 0; i < ss; i++) { float a = ((x + (i + .5f) / ss) / W - .5f) * 2 * PI, b = (.5f - (y + (j + .5f) / ss) / H) * PI; V s = paint({sinf(a) * cosf(b), sinf(b), -cosf(a) * cosf(b)}); c = c + s; }
      c = c * (1.f / (ss * ss)); int l = std::min(LW - 1, x / k); rowsum[y][l * 3] += c.x; rowsum[y][l * 3 + 1] += c.y; rowsum[y][l * 3 + 2] += c.z;
      c = film(c); float grain = ((hash(x, y, 3) & 255) / 255.f - .5f) / 255; uint8_t *p = &img[((size_t)y * W + x) * 3]; p[0] = code(c.x + grain * c.x); p[1] = code(c.y + grain * c.y); p[2] = code(c.z + grain * c.z); } });
  for (int y = 0; y < H; y++) for (int i = 0; i < LW * 3; i++) light[std::min(LH - 1, y / k) * LW * 3 + i] += rowsum[y][i] / (k * k);
  FILE *f = fopen((out + name + ".ppm").c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", W, H); fwrite(img.data(), 1, img.size(), f); fclose(f);
  f = fopen((out + name + "_light.pfm").c_str(), "wb"); fprintf(f, "PF\n%d %d\n-1.0\n", LW, LH); for (int y = LH - 1; y >= 0; y--) fwrite(&light[y * LW * 3], 4, LW * 3, f); fclose(f);
}
// How the clouds move across the picture, in parts of the picture per unit of time. 0.5 = no movement.
static void saveFlow(const string &name, const string &out, std::function<bool(V, V &)> moved) {
  int W = 1024, H = 512; vector<uint8_t> img(W * H * 3); float most = 1e-9f; vector<float> uv(W * H * 2);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float a = ((x + .5f) / W - .5f) * 2 * PI, b = (.5f - (y + .5f) / H) * PI; V d = {sinf(a) * cosf(b), sinf(b), -cosf(a) * cosf(b)}, e; if (!moved(d, e)) continue; float u, v, s, t; uvOf(d, u, v); uvOf(e, s, t); if (fabsf(s - u) > .3f) continue; uv[(y * W + x) * 2] = s - u; uv[(y * W + x) * 2 + 1] = v - t; most = std::max(most, std::max(fabsf(s - u), fabsf(v - t))); }
  for (int i = 0; i < W * H; i++) { img[i * 3] = 128 + 127 * uv[i * 2] / most; img[i * 3 + 1] = 128 + 127 * uv[i * 2 + 1] / most; img[i * 3 + 2] = (uv[i * 2] || uv[i * 2 + 1]) ? 255 : 0; }
  FILE *f = fopen((out + name + "_flow.ppm").c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", W, H); fwrite(img.data(), 1, img.size(), f); fclose(f); printf("%s flow: 1 = %.5f of the picture\n", name.c_str(), most);
}

// --- Jupiter: 3,600 km above the clouds, as low as the space probe Juno flew, with the Great Red Spot in front of you --
// LOOK=test ./paint_space jupiter 3072 out/ makes three quick pictures: left, ahead and right. Try other places with HEIGHT, TILT, LAT and SUN.
struct Curve { vector<std::pair<float, V>> p; V at(float x) const { if (x <= p[0].first) return p[0].second; for (size_t i = 1; i < p.size(); i++) if (x <= p[i].first) { float t = (x - p[i - 1].first) / (p[i].first - p[i - 1].first); return mix(p[i - 1].second, p[i].second, t * t * (3 - 2 * t)); } return p.back().second; } };
// Noise that leaves out everything smaller than a pixel. WIDE = the size of a pixel, in the units of p
static float detail(V p, int n, float gain, float wide) { float s = 0, a = 1, t = 0; for (int i = 0; i < n; i++) { float keep = 1 - step(.25f, .6f, wide); if (keep > 0) s += keep * a * noise(p); t += a; a *= gain; wide *= 2.03f; p = {p.x * 2.03f + 17.1f, p.y * 2.03f + 5.3f, p.z * 2.03f + 9.7f}; } return s / t; }
static float setting(const char *name, float usual) { const char *s = getenv(name); return s ? atof(s) : usual; }
static void jupiter(int W, const string &out) {
  // Where everything is. The size of the planet is 1, its north is away from you.
  const float D = setting("HEIGHT", 1.05f), tilt = setting("TILT", -51), LAT = setting("LAT", -28) * DEG, SUN = setting("SUN", .13f); const V centre = look(0, tilt) * D, up = unit(centre * -1), north = unit(look(0, tilt + 90)), east = cross(north, up);
  const V axis = north * cosf(LAT) + up * sinf(LAT), out0 = up * cosf(LAT) - north * sinf(LAT); // The point below you lies at the latitude LAT
  const V sun = unit(up * SUN - east * .93f + north * .12f), io = look(setting("IOX", 21), setting("IOY", 25)), europa = look(-39, 32);
  const float SHX = setting("SHX", -11.5f), SHY = setting("SHY", -20.5f); // The shadow of the moon Io, as wide as the moon itself (3,640 km)
  // The clouds are painted on a map of the part that you can see. Winds come from further away, so those are known in a wider area
  const float seen = acosf(1 / D) / DEG + 1.5f, X1 = std::min(80.f, seen / cosf(std::min(70.f, fabsf(LAT / DEG) + seen) * DEG)), X0 = -X1, Y0 = std::max(-76.f, LAT / DEG - seen), Y1 = std::min(14.f, LAT / DEG + seen); const int TW = std::min(6144, W), TH = TW * (Y1 - Y0) / (X1 - X0);
  const float GX0 = -80, GX1 = 80, GY0 = -76, GY1 = 14; const int GW = 2560, GH = 1440, FW = (X1 - X0) / .02f, FH = (Y1 - Y0) / .02f;
  struct Spot { float x, y, a, b, s; }; // s = strength; the red one first
  const Spot red{0, -22.2f, 6.2f, 4.5f, 7.2f}; // About 14,000 km wide: it has been shrinking for years
  const vector<Spot> ovals{{-38, -33.4f, 2.1f, 1.5f, 1.5f}, {13, -33.6f, 2.4f, 1.6f, 1.8f}, {-14, -40.6f, 1.5f, 1.2f, 1.0f}, {-2, -40.8f, 1.4f, 1.15f, 1.0f}, {9, -40.5f, 1.5f, 1.2f, 1.0f}, {22, -40.9f, 1.35f, 1.1f, .9f}, {35, -40.6f, 1.5f, 1.2f, 1.0f}, {-29, -40.9f, 1.3f, 1.1f, .9f}, {4, -52, 2.0f, 1.5f, 1.4f}, {-24, -58, 1.8f, 1.5f, 1.3f}, {34, -56, 2.2f, 1.7f, 1.4f}};
  Curve jets{{{-76, {.12f}}, {-68, {-.1f}}, {-64, {.3f}}, {-58, {-.08f}}, {-52.5f, {.38f}}, {-48, {-.06f}}, {-43, {.36f}}, {-39, {-.16f}}, {-36, {.4f}}, {-31.8f, {-.26f}}, {-26.6f, {.5f}}, {-22.2f, {0}}, {-17, {-.62f}}, {-12, {.12f}}, {-6.5f, {1.3f}}, {0, {.8f}}, {6, {1.05f}}, {14, {-.2f}}}};
  vector<float> zonal(GH + 1); { float s = 0; for (int y = 0; y <= GH; y++) { s -= jets.at(GY0 + (GY1 - GY0) * y / GH).x * (GY1 - GY0) / GH; zonal[y] = s; } }
  auto within = [](const Spot &s, float x, float y) { float u = (x - s.x) / s.a, v = (y - s.y) / s.b; return u * u + v * v; };
  auto rough = [&](float x, float y) { float wake = step(-70, -40, x) * (1 - step(-11, -5, x)) * expf(-powf((y + 15.5f) / 3.2f, 2)); float polar = step(-40, -58, y); return .16f + 1.15f * wake + .55f * polar + .22f * expf(-powf((y + 8) / 3, 2)); };
  auto stream = [&](float x, float y, bool close) { float k = clamp((y - GY0) / (GY1 - GY0)) * GH; int j = std::min(GH - 1, (int)k); float p = mix(zonal[j], zonal[j + 1], k - j); p -= red.s * .8f * expf(-within(red, x, y) * .95f); for (auto &o : ovals) p -= o.s * expf(-within(o, x, y)); float calm = 1 - .80f * expf(-within(red, x, y) * .5f);
    p += calm * rough(x, y) * (1.6f * noise({x / 5.2f, y / 3.2f, 1}) + .85f * noise({x / 2.5f, y / 1.7f, 9}) + .46f * noise({x / 1.2f, y / .9f, 21}) + .22f * noise({x / .55f, y / .42f, 33}) + .08f * noise({x / .26f, y / .21f, 45})); if (close) { float busy = (.25f + .75f * calm) * (.25f + rough(x, y)) * step(-.25f, .45f, noise({x / 3.1f, y / 1.7f, 55})); p += busy * (.42f * noise({x / 1.05f, y / .80f, 61}) + .20f * noise({x / .52f, y / .42f, 67}) + .055f * noise({x / .25f, y / .21f, 73})); } return p; };
  struct Winds { Grid v; float x0, y0, x1, y1; void get(float x, float y, float *o) const { v.get((x - x0) / (x1 - x0) * v.w, (y - y0) / (y1 - y0) * v.h, o); } };
  auto winds = [&](float x0, float y0, float x1, float y1, int w, int h, bool close) { Grid psi(w + 1, h + 1, 1), v(w, h, 2); float dx = (x1 - x0) / w, dy = (y1 - y0) / h; rows(h + 1, [&](int j) { for (int i = 0; i <= w; i++) *psi.at(i, j) = stream(x0 + dx * i, y0 + dy * j, close); });
    rows(h, [&](int j) { for (int i = 0; i < w; i++) { v.at(i, j)[0] = -(*psi.at(i, j + 1) - *psi.at(i, j)) / dy; v.at(i, j)[1] = (*psi.at(i + 1, j) - *psi.at(i, j)) / dx; } }); return Winds{v, x0, y0, x1, y1}; };
  const Winds wide = winds(GX0, GY0, GX1, GY1, GW, GH, false), near = winds(X0, Y0, X1, Y1, FW, FH, true);
  auto speed = [&](float x, float y, float *v) { wide.get(x, y, v); }; auto swirl = [&](float x, float y, float *v) { if (x > X0 && x < X1 && y > Y0 && y < Y1) near.get(x, y, v); else wide.get(x, y, v); };
  Curve bands{{{-76, rgb(0x75787f)}, {-66, rgb(0x8d8986)}, {-60, rgb(0x7f7c7d)}, {-55, rgb(0xa39a8f)}, {-50, rgb(0x8b7d74)}, {-46.5f, rgb(0xb9a993)}, {-43, rgb(0x957f6d)}, {-39, rgb(0xd0bfa5)}, {-36, rgb(0xa98a6e)}, {-33, rgb(0xdccbb0)}, {-29.5f, rgb(0xb8936f)}, {-27, rgb(0xe5d5ba)}, {-22, rgb(0xefe4cf)}, {-18.6f, rgb(0xe0c8a6)}, {-16.6f, rgb(0xa9693f)}, {-13.5f, rgb(0xb98154)}, {-10.5f, rgb(0x8f4f2e)}, {-7.6f, rgb(0xa9683f)}, {-5.6f, rgb(0xe8d9bf)}, {0, rgb(0xf1e8d8)}, {5, rgb(0xe3cda9)}, {8, rgb(0x935433)}, {14, rgb(0xb27a50)}}};
  // Where the clouds at each place came from: long ago (s), not so long ago (m) and just now (n)
  Grid from(TW, TH, 6); const float PX = (X1 - X0) / TW, PY = (Y1 - Y0) / TH;
  rows(TH, [&](int j) { for (int i = 0; i < TW; i++) { float sx = X0 + PX * (i + .5f), sy = Y0 + PY * (j + .5f), v[2], *o = from.at(i, j);
      auto back = [&](int n, float dt, bool close) { for (int k = 0; k < n; k++) { close ? swirl(sx, sy, v) : speed(sx, sy, v); float ax = sx - v[0] * dt / 2, ay = sy - v[1] * dt / 2; close ? swirl(ax, ay, v) : speed(ax, ay, v); sx -= v[0] * dt; sy -= v[1] * dt; } };
      back(50, .05f, true); o[4] = sx; o[5] = sy; back(30, .05f, true); back(40, .13f, false); o[2] = sx; o[3] = sy; back(190, .13f, false); o[0] = sx; o[1] = sy; } });
  // The colour and the height of the clouds at one place. PIXEL = how wide a pixel is there, in degrees
  auto clouds = [&](float x, float y, float pixel, V &c) {
    float gx = (x - X0) / PX - .5f, gy = (y - Y0) / PY - .5f, o[6], a[6], b[6], m[6]; from.smooth(gx, gy, o); from.get(gx + .5f, gy, a); from.get(gx, gy + .5f, b); from.get(gx, gy, m); auto spread = [&](int k) { return std::max(fabsf(a[k] - m[k]) / (.5f * PX), fabsf(b[k] - m[k]) / (.5f * PY)) * pixel; };
    float sx = o[0], sy = o[1], mx = o[2], my = o[3], psx = spread(0), psy = spread(1), pmx = spread(2), pmy = spread(3), nx = o[4], ny = o[5], pnx = spread(4), pny = spread(5);
    float w = 1.1f * noise({sx / 9, sy / 2.2f, 3}) + .5f * noise({sx / 3, sy / 1.1f, 5}); c = bands.at(sy + w);
    float streak = detail({sx / 5.5f, sy * 1.5f, 11}, 8, .62f, std::max(psx / 5.5f, psy * 1.5f)), fine = detail({mx * .9f, my * 2.4f, 23}, 9, .62f, std::max(pmx * .9f, pmy * 2.4f)), curl = detail({mx * .55f + 3 * fine, my * .8f, 41}, 6, .5f, std::max(pmx * .55f, pmy * .8f));
    c = c * (1 + .36f * streak + .32f * fine); c = mix(c, c * V{1.12f, .96f, .8f}, clamp(.5f + 1.5f * curl) * .6f);
    float turmoil = clamp(rough(sx, sy) * 1.1f - .15f), lumps = detail({mx * .5f, my * .75f, 57}, 9, .60f, std::max(pmx * .5f, pmy * .75f)), puff = step(.12f, .42f, lumps) * turmoil; c = mix(c, rgb(0xf3ead9), puff * .8f);
    float q = sqrtf(within(red, sx, sy)), qn = sqrtf(within(red, x, y)); // In the storm the clouds stay in the storm
    V storm = mix(rgb(0xb5583a), rgb(0xc87450), step(.1f, .6f, q + .35f * curl)); storm = mix(storm, rgb(0xd99a74), step(.6f, 1.02f, q + .2f * streak)); storm = mix(storm, rgb(0xecc9a8), .55f * step(.05f, .38f, fine + .5f * curl)); storm = storm * (1 + .55f * streak + .45f * fine);
    float in = 1 - step(1.0f, 1.2f, q + .22f * streak + .12f * fine); V moat = mix(rgb(0xefe3cd) * (1 + .3f * streak + .25f * fine), c, step(1.15f, 1.7f, qn + .5f * fine)); c = mix(mix(c, moat, .8f * (1 - step(1.4f, 1.9f, qn))), storm, in);
    for (auto &s : ovals) { float r = sqrtf(within(s, sx, sy)); if (r < 1.7f) { c = mix(c, rgb(0x8a6a52), .45f * expf(-powf((r - 1.25f) / .2f, 2))); c = mix(c, rgb(0xf4ecdf) * (1 + .15f * fine), 1 - step(.75f, 1.05f, r)); } }
    // Clouds that formed just now, so the wind did not smear them yet: deep blue gaps, brown haze and white towers that stick out above the rest
    float patch = .5f + .9f * noise({nx / 4.6f, ny / 2.1f, 77}), swirls = .5f * detail({mx * .5f, my * 1.1f, 79}, 5, .6f, std::max(pmx * .5f, pmy * 1.1f));
    float gaps = step(.04f, .42f, detail({nx * .55f + 2.2f * swirls, ny * 1.05f, 71}, 9, .60f, std::max(pnx * .55f, pny * 1.05f)) + .5f * swirls) * clamp(patch) * (1 - .75f * in), haze = step(.02f, .40f, detail({nx * .35f, ny * .95f + 1.5f * swirls, 83}, 8, .58f, std::max(pnx * .35f, pny * .95f)));
    c = mix(c, c * V{1.06f, .80f, .56f}, haze * .55f * (1 - .5f * in)); c = mix(c, c * V{.52f, .62f, .72f}, gaps * .80f);
    float tower = step(.13f, .42f, detail({nx * 1.5f, ny * 2.0f, 87}, 8, .60f, std::max(pnx * 1.5f, pny * 2.0f)) + .32f * noise({nx * .5f, ny * .9f, 91})) * (.55f + .45f * turmoil) * (1 - .55f * in) * (1 - .7f * gaps); c = mix(c, rgb(0xfffaf0), tower * .85f);
    float small = detail({nx * 4.5f + 1.5f * swirls, ny * 7.5f, 95}, 7, .70f, std::max(pnx * 4.5f, pny * 7.5f)); c = c * (1 + (.34f + .22f * tower + .16f * gaps) * small); // Small clouds, as wide as a big city
    c = {std::max(0.f, c.x), std::max(0.f, c.y), std::max(0.f, c.z)}; return .55f * (c.x + c.y + c.z) / 3 + .24f * streak + .26f * fine + .45f * puff - .38f * gaps + .50f * tower + .10f * small + .3f * in * (1 - q * .5f); };
  Grid high(TW, TH, 1); rows(TH, [&](int j) { for (int i = 0; i < TW; i++) { V c; *high.at(i, j) = clouds(X0 + PX * (i + .5f), Y0 + PY * (j + .5f), .04f, c); } });
  auto place = [&](V n, float &lon, float &lat) { lat = asinf(clamp(dot(n, axis), -1, 1)) / DEG; lon = atan2f(dot(n, east), dot(n, out0)) / DEG; };
  const float TALL = setting("TALL", .0006f); // The height of the clouds: 1 = 43 km
  auto disc = [&](V d, V at, float size, V a, V b, float seed, V &c) { V e = d - at; float r = size / 2 * DEG, q = len(e) / r; if (q > 1.06f) return; V x = unit(cross({0, 1, 0}, at)), y = cross(at, x); float px = dot(e, x) / r, py = dot(e, y) / r, pz = sqrtf(std::max(0.f, 1 - q * q)); V n = x * px + y * py - at * pz; float l = std::max(0.f, dot(n, sun)); V m = mix(a, b, clamp(.5f + 1.3f * fbm({px * 3 + seed, py * 3, pz * 3}, 5))); c = mix(c, m * (l * 1.3f + .004f), 1 - step(.97f, 1.04f, q)); };
  const float EDGE = asinf(1 / D); const V down = unit(centre);
  // Down here there is air: pale haze above the edge of the planet and above the clouds around you, dark blue higher up, and fewer stars
  auto air = [&](V c, V d) { float high = std::max(0.f, acosf(clamp(dot(d, down), -1, 1)) - EDGE) / DEG, up = std::max(0.f, asinf(clamp(d.y, -1, 1)) / DEG + 4), day = .22f + .78f * step(-.95f, .85f, dot(d, sun)); float low = .28f * expf(-high / 5) + .13f * expf(-high / 19), bank = .13f * expf(-powf(up / 17, 1.25f));
    V glow = mix(V{.20f, .315f, .50f}, V{.76f, .59f, .42f}, expf(-high / 7)) * low + V{.44f, .42f, .44f} * bank + V{.010f, .017f, .032f}; return c * (1 - clamp(3.2f * (low + bank), 0, .93f)) + glow * day; };
  auto paint = [&](V d) {
    V c = sky(d, .55f) + sunAt(d, sun, .103f, .8f); disc(d, io, 1.5f, rgb(0xd9b24a), rgb(0xf0e2a0), 3, c); disc(d, europa, 1.05f, rgb(0xd8cfc0), rgb(0xa98a6c), 9, c);
    float b = dot(centre, d), miss = sqrtf(std::max(0.f, D * D - b * b)); c = air(c, d); if (b < 0) return c;
    if (miss > 1) { V n = unit(d * b - centre); float l = step(-.12f, .3f, dot(n, sun)), h = miss - 1; return c * (1 - .8f * l * expf(-h * 700)) + V{.66f, .58f, .47f} * (l * .62f * expf(-h * 800)) + V{.30f, .36f, .44f} * (l * .30f * expf(-h * 210)); }
    float t = b - sqrtf(1 - miss * miss); V n = unit(d * t - centre); float lon, lat; place(n, lon, lat); float mu = std::max(1e-3f, dot(n, d * -1)), l0 = dot(n, sun), pixel = t * (2 * PI / 8192) / DEG; // A pixel stretches near the edge, so take the middle of both sizes
    pixel *= std::min(6.f, powf(mu, -.6f)); V a, z; clouds(lon, lat, pixel, a); const float e = std::max(.030f, pixel), soften = std::max(.028f, pixel), cl = cosf(lat * DEG), o = clouds(lon, lat, soften, z); float px = (clouds(lon + e / cl, lat, soften, z) - o) / (e * DEG) * TALL, py = (clouds(lon, lat + e, soften, z) - o) / (e * DEG) * TALL;
    V ex = unit(cross(axis, n)), ny = cross(n, ex); auto soft = [](float v) { return v / (1 + .55f * fabsf(v)); }; float relief = .45f + .55f * step(.04f, .30f, dot(n, sun)); V m = unit(n - ex * soft(px) * relief - ny * soft(py) * relief); // In the evening light every bump would become a black hole
    // Tall clouds throw a shadow on their neighbours
    float shade = 1; { V flat = sun - n * l0; float f = len(flat), sx = dot(flat, ex) / f, sy = dot(flat, ny) / f, rise = std::max(.06f, l0) / f; auto tall = [&](float x, float y) { float r; high.get((x - X0) / PX - .5f, (y - Y0) / PY - .5f, &r); return r; }; float here = tall(lon, lat), most = 0; for (int i = 1; i <= 14; i++) { float s = .012f * i * (1 + .10f * i); most = std::max(most, (tall(lon + sx * s / cl, lat + sy * s) - here) * TALL / (s * DEG) - rise); } shade = 1 - .50f * step(0, .50f, most) * step(.02f, .24f, l0); }
    float l = std::max(0.f, (dot(m, sun) + .16f) / 1.16f) * step(-.04f, .12f, l0) /* Light soaks into a cloud */, dark = 1; { float u = (lon - SHX) * cl * std::max(.3f, l0), v = lat - SHY; dark = step(1.35f, 1.62f, sqrtf(u * u + v * v)); }
    V r = a * (powf(l, .74f) * setting("BRIGHT", 2.2f) * dark * shade * (.50f + .50f * powf(mu, .42f)) + .0016f); float haze = powf(1 - mu, 4) * step(-.1f, .35f, l0); r = mix(r, V{.62f, .56f, .48f} * std::max(0.f, l0 * 1.3f + .20f), haze * .62f * (.25f + .75f * dark));
    float dusk = expf(-powf((l0 - .04f) / .07f, 2)); r = r * mix(V{1, 1, 1}, V{1.25f, .82f, .6f}, dusk * .55f); return mix(r, air({}, d), .60f * powf(1 - mu, 5)); };
  if (getenv("LOOK")) { // Quick pictures to choose the place: straight ahead, left and right, as wide as a headset shows
    const int w = 1000, h = 800; vector<uint8_t> img(w * 3 * h * 3); rows(h, [&](int y) { for (int x = 0; x < w * 3; x++) { float yaw = setting("YAW", 0) + (x / w - 1) * setting("STEP", 75), u = (x % w + .5f) / w * 2 - 1, v = 1 - (y + .5f) / h * 2; const float k = tanf(setting("WIDE", 96) / 2 * DEG); V f = look(yaw, setting("PITCH", -8)), r = look(yaw + 90, 0), q = cross(r, f), c = film(paint(unit(f + r * (u * k) + q * (v * k * h / w)))); uint8_t *p = &img[(y * w * 3 + x) * 3]; p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); } });
    FILE *f = fopen((out + getenv("LOOK") + ".ppm").c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", w * 3, h); fwrite(img.data(), 1, img.size(), f); fclose(f); return; }
  save("jupiter", W, out, paint);
  saveFlow("jupiter", out, [&](V d, V &e) { if (d.y < -.93f) return false; float b = dot(centre, d), miss = sqrtf(std::max(0.f, D * D - b * b)); if (b < 0 || miss > .995f) return false; float t = b - sqrtf(1 - miss * miss); V n = unit(d * t - centre); float lon, lat, v[2]; place(n, lon, lat); speed(lon, lat, v);
    { float u = (lon - SHX) * cosf(lat * DEG) * std::max(.3f, dot(n, sun)), w = lat - SHY, free = step(1.9f, 3.6f, sqrtf(u * u + w * w)); v[0] *= free; v[1] *= free; } // The shadow of Io is part of the picture but not of the clouds, so there they stand still
    lon += v[0] * .3f; lat += v[1] * .3f; lon *= DEG; lat *= DEG; V n2 = axis * sinf(lat) + (out0 * cosf(lon) + east * sinf(lon)) * cosf(lat); e = unit(centre + n2); return true; });
}

// --- Clouds with round heads, in metres around the eyes. EDGE says how high they reach, in degrees, for each direction (0 = ahead,
// 90 = right). Below -9 degrees they end there and you look over them. SEA = the usual top of the clouds, below the eyes. ---------
struct CloudField {
  float SEA, seed; vector<float> EDGE;
  CloudField(const vector<std::pair<float, float>> &edge, float sea, float seed) : SEA(sea), seed(seed), EDGE(721) {
    auto edgeAt = [&](float a) { for (size_t i = 1; i < edge.size(); i++) if (a <= edge[i].first) { float t = (a - edge[i - 1].first) / (edge[i].first - edge[i - 1].first); return mix(edge[i - 1].second, edge[i].second, t * t * (3 - 2 * t)); } return edge.back().second; };
    for (int i = 0; i <= 720; i++) EDGE[i] = edgeAt(i * .5f - 180); }
  float edgeOf(float x, float z) const { float k = (atan2f(x, -z) / DEG + 180) * 2; int i = std::min(719, std::max(0, (int)k)); return mix(EDGE[i], EDGE[i + 1], clamp(k - i)); }
  // Round heads like a cauliflower: noise folded at zero gives sharp valleys between round hills
  static float heads(V p, int n, float gain) { float s = 0, a = 1; for (int i = 0; i < n; i++) { s += a * (fabsf(noise(p)) * 2.1f - .5f); a *= gain; p = {p.x * 2.13f + 17.1f, p.y * 2.13f + 5.3f, p.z * 2.13f + 9.7f}; } return s; }
  // Metres inside (+) or outside (-) of the clouds, roughly
  float inside(V p, int n) const { float r = sqrtf(p.x * p.x + p.z * p.z), e = edgeOf(p.x, p.z), top = SEA; const float FAR = 34;
    if (e > -9) top = mix(SEA, FAR * tanf(e * DEG), step(7, FAR, r) * step(-9, -2, e)); float end = e < -2 ? SEA / tanf(std::min(e, -7.f) * DEG) : 60; top -= std::max(0.f, r - end) * 1.3f; // Here the clouds end, and you look down
    float rise = clamp((top - SEA) / 14), big = 1.7f + 4.2f * rise; float f = top - p.y; if (f < -big * 2.2f - 2) return f + big * 1.4f; f += big * heads({p.x / 9.5f + 3 + seed, p.y / 7.5f, p.z / 9.5f}, std::min(n, 3), .52f);
    if (n > 3) f += .42f * (1 + .8f * rise) * heads({p.x / 1.05f + seed, p.y / .85f, p.z / 1.05f + 7}, n - 3, .55f); return f; }
  static float thick(float f, float t) { return clamp(f / (.38f + .012f * t)); }
  // How much cloud there is between a place and a light
  float between(V p, V to, int steps, float first, int fine, float most = 1e9f) const { float tau = 0, s = first, at = 0; for (int j = 0; j < steps && at < most; j++) { float g = inside(p + to * (at + s * .5f), j < 3 ? fine : 3); tau += clamp(g / .5f) * s; at += s; s *= 1.75f; } return tau; }
};
static float phase(float c, float g) { return (1 - g * g) / powf(1 + g * g - 2 * g * c, 1.5f); }
static void savePam(const string &file, int w, int h, const vector<uint8_t> &img) { FILE *f = fopen(file.c_str(), "wb"); fprintf(f, "P7\nWIDTH %d\nHEIGHT %d\nDEPTH 4\nMAXVAL 255\nTUPLTYPE RGB_ALPHA\nENDHDR\n", w, h); fwrite(img.data(), 1, img.size(), f); fclose(f); }
static void saveDepth(const string &file, const vector<float> &far) { FILE *f = fopen(file.c_str(), "wb"); fwrite(far.data(), 4, far.size(), f); fclose(f); } // 1024 x 512, in metres, 0 = no cloud

// --- The clouds around the deck at Jupiter, in metres from the eyes. They lie under the deck, and rise to the left, to the right and
// behind you, so you are in the clouds and do not see the black sky there. In front they leave the storm free. -----------------------
static void clouds(int W, const string &out) {
  const V below = look(0, -51), north = look(0, 39), east = cross(north, below * -1), sun = unit(below * -.13f - east * .93f + north * .12f); // The sun of jupiter()
  const float SEA = -5.6f; // The usual top of the clouds: well below the deck, whose bottom is at -2.6
  // How high the edge of the clouds is, in degrees, for each direction (0 = ahead, 90 = right)
  const vector<std::pair<float, float>> edge{{-180, 12}, {-150, 17}, {-125, 14}, {-108, 6}, {-91, 3}, {-78, -7}, {-62, -15}, {-40, -22}, {-15, -27}, {10, -26}, {35, -24}, {55, -21}, {72, -17}, {86, -4}, {98, 13}, {116, 23}, {135, 15}, {155, 10}, {180, 12}};
  const CloudField field(edge, SEA, 0); auto inside = [&](V p, int n) { return field.inside(p, n); };
  const int H = W / 2; vector<uint8_t> img((size_t)W * H * 4); vector<float> far(1024 * 512);
  auto trace = [&](V d, float &depth, float &alpha) {
    V c; float left = 1, t = 2.4f, sum = 0, weight = 0; const float along = dot(d, sun), glow = .55f * phase(along, .62f) + .45f * phase(along, -.15f), pixel = 2 * PI / W; if (d.y > .62f) { depth = 60; alpha = 0; return c; }
    for (int i = 0; i < 260 && t < 95 && left > .01f; i++) { V p = d * t; int n = t * pixel > .10f ? 5 : t * pixel > .035f ? 6 : 7; float f = inside(p, n); if (f <= 0) { t += std::min(3.f, std::max(.05f + .004f * t, -f * .42f)); continue; }
      float ds = .10f + .011f * t, k = CloudField::thick(f, t), a = 1 - expf(-k * 2.6f * ds); // How much light gets here through the clouds between this place and the sun
      float tau = field.between(p, sun, 7, .18f, 5);
      float open = expf(-std::max(0.f, f) * .55f), up = clamp(.5f + (p.y - SEA) / 22); V light = V{1.f, .860f, .660f} * (1.42f * glow * (.62f * expf(-tau * 1.15f) + .30f * expf(-tau * .30f) + .08f * expf(-tau * .06f)));
      light = light + V{.118f, .112f, .112f} * (open * (.50f + .80f * up)) + V{.215f, .110f, .060f} * (open * (.60f - .35f * up)); // The sky above, and the red storm below
      // White ammonia ice on the heads, brown and ochre in the valleys
      float deep = clamp(.55f - (p.y - SEA) / 9 + 1.1f * noise({p.x / 13, p.y / 6 + 40, p.z / 13}) - .10f * f), old = clamp(.5f + 1.4f * noise({p.x / 21 + 9, p.y / 12, p.z / 21})); V ice = mix(V{.98f, .93f, .84f}, mix(V{.90f, .72f, .50f}, V{.80f, .50f, .32f}, old), deep * .80f);
      float air = 1 - expf(-t / 130); V r = mix(light * ice, V{.40f, .31f, .235f}, air * .8f); c = c + r * (left * a); sum += t * left * a; weight += left * a; left *= 1 - a; t += ds; }
    alpha = 1 - left; if (alpha > .985f) alpha = 1; depth = weight > .02f ? sum / weight : 60; return c; };
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float a = 0, z = 0, w = 0; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { float u = ((x + (i + .5f) / 2) / W - .5f) * 2 * PI, v = (.5f - (y + (j + .5f) / 2) / H) * PI, q, m; V k = trace({sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}, q, m); c = c + k; a += m; z += q * (m + 1e-3f); w += m + 1e-3f; }
      c = film(c * .25f); a *= .25f; float e = std::max(a, 1e-3f); uint8_t *p = &img[((size_t)y * W + x) * 4]; p[0] = code(std::min(1.f, c.x / e)); p[1] = code(std::min(1.f, c.y / e)); p[2] = code(std::min(1.f, c.z / e)); p[3] = 255 * clamp(a) + .5f; if (x % (W / 1024) == 0 && y % (W / 1024) == 0) far[(size_t)(y / (W / 1024)) * 1024 + x / (W / 1024)] = a > .05f ? z / w : 0; } });
  savePam(out + "jupiter_near.pam", W, H, img); saveDepth(out + "jupiter_near_depth.f32", far);
}

// --- The night side of Jupiter. The deck floats between towers of cloud, with the last light of day far away on the left, and
// lightning on the right. The same clouds three times: around the deck, 12 times as big and 150 times as big. ---------------------
// `night` paints the far part and the clouds around the deck. `flashes` paints the light of four strikes, one in each colour channel.
struct Layer { CloudField field; float scale; };
struct Strike { V at; float reach, power; }; // In metres
static void night(int W, const string &out, bool flashes) {
  const vector<Layer> layers{
    {{{{-180, 8}, {-150, 17}, {-122, 21}, {-98, 5}, {-78, -9}, {-55, -13}, {-32, -5}, {-10, 4}, {10, -3}, {28, -17}, {48, -25}, {80, -28}, {108, -25}, {126, -13}, {143, 4}, {160, 11}, {180, 8}}, -5.6f, 0}, 1},
    {{{{-180, 15}, {-155, 22}, {-126, 25}, {-104, 8}, {-84, 0}, {-60, -4}, {-42, 9}, {-18, 19}, {4, 24}, {24, 15}, {40, -5}, {54, -19}, {68, -15}, {78, 9}, {90, 25}, {102, 21}, {114, 3}, {125, -12}, {138, 6}, {156, 17}, {180, 15}}, -5.6f, 41.3f}, 12},
    {{{{-180, 6}, {-140, 9}, {-110, 3.5f}, {-88, 1.2f}, {-62, 2}, {-30, 6}, {0, 8}, {30, 4.5f}, {52, 2.2f}, {66, 3.5f}, {88, 6}, {112, 7}, {126, 4}, {150, 8}, {180, 6}}, -5.6f, 87.9f}, 150}};
  const V moon = look(28, 47), day = look(-91, 3); // Io shines on the clouds, because there it is still day
  const vector<Strike> strikes{{look(77.5f, 3) * 262, 40, 1.25f}, {look(57, -17) * 330, 52, 1.35f}, {look(-128, 8) * 370, 70, 1.9f}, {look(137, -12) * 18, 4.2f, 1.2f}};
  // The one that you see: it jumps from the big tower on the right down between the clouds
  struct Bolt { V a, b; float width; }; vector<Bolt> bolts; const float BOLT = 268;
  { auto random = [n = 0]() mutable { n++; return (hash(n, 5, 71) & 0xffff) / 32768.f - 1; };
    std::function<void(float, float, float, float, float, int)> strike = [&](float x0, float y0, float x1, float y1, float width, int deep) { const int N = 28; float px = x0, py = y0, wx = 0, wy = 0; float dx = (x1 - x0) / N, dy = (y1 - y0) / N;
      for (int i = 1; i <= N; i++) { wx = wx * .74f + random() * .95f * fabsf(dy); wy = wy * .5f + random() * .30f * fabsf(dy); float pull = 1 - (float)i / N, x = x0 + dx * i + wx * 1.6f * std::min(1.f, pull * 4), y = y0 + dy * i + wy; float w = width * (1 - .45f * i / N); bolts.push_back({look(px, py), look(x, y), w});
        if (deep < 2 && random() > (deep ? .80f : .58f)) { float side = random() > 0 ? 1 : -1, far = (.18f + .22f * (random() * .5f + .5f)) * (y0 - y1); strike(x, y, x + side * far * (.7f + .5f * (random() * .5f + .5f)), y - far * .8f, w * .45f, deep + 1); } px = x; py = y; } };
    strike(77.5f, 13, 63, -15, .13f, 0); }
  const float PIXEL = 360.f / W; auto boltAt = [&](V d) { const float inView = step(.935f, .965f, dot(d, look(70, -2))); if (inView <= 0) return 0.f; float s = 0, haze = 1e9f; for (auto &b : bolts) { V e = b.b - b.a, q = d - b.a; float t = clamp(dot(q, e) / dot(e, e)), a = len(q - e * t) / DEG; { const float wide = std::max(b.width, PIXEL * .8f); s = std::max(s, std::min(1.f, 1.4f * b.width / wide) * (1 - step(wide * .45f, wide * 1.35f, a))); } if (b.width > .04f) haze = std::min(haze, a); } return s * 1.0f + .20f * expf(-haze / .30f) + .07f * inView * expf(-haze / 1.6f); };

  auto trace = [&](const Layer &layer, V d, int size, V &c, float *light, float &left, float &depth) { // Adds one layer behind what is there already
    const CloudField &f0 = layer.field; const float S = layer.scale, near = S > 1 ? 7 : 2.4f, pixel = 2 * PI / size, moonGlow = .55f * phase(dot(d, moon), .55f) + .45f * phase(dot(d, moon), -.15f), dayGlow = .75f * phase(dot(d, day), .5f) + .10f; float t = near, sum = 0, weight = 0, bolt = flashes && S == 12 ? boltAt(d) : 0; if (d.y > .55f) return;
    for (int i = 0; i < 280 && t < 95 && left > .01f; i++) { V p = d * t; if (bolt > 0 && t > BOLT / S) { light[0] += left * bolt; bolt = 0; }
      int n = t * pixel > .10f ? 5 : t * pixel > .035f ? 6 : 7; float f = f0.inside(p, n) * (S > 1 ? step(near, near + 4, t) * 1.f : 1.f) - (S > 1 ? 3 * (1 - step(near, near + 4, t)) : 0); if (f <= 0) { t += std::min(3.f, std::max(.05f + .004f * t, -f * .42f)); continue; }
      float ds = .10f + .011f * t, k = CloudField::thick(f, t), a = 1 - expf(-k * 2.6f * ds), air = 1 - expf(-t * S / (S > 100 ? 9000.f : 2600.f));
      if (flashes) for (int s = 0; s < 4; s++) { const Strike &l = strikes[s]; V e = l.at * (1 / S) - p; float away = len(e), R = l.reach / S, q = l.power * R * R / (away * away + R * R); if (q < .012f) continue; float tau = f0.between(p, e * (1 / away), 5, .30f, 4, away); light[s] += left * a * q * (.46f * expf(-tau * .60f) + .20f * expf(-tau * .17f) + .02f * expf(-tau * .03f)) * (1 - .5f * air); }
      else { float open = expf(-std::max(0.f, f) * .55f), up = clamp(.5f + (p.y - f0.SEA) / 22), tm = f0.between(p, moon, 6, .18f, 5), td = f0.between(p, day, 4, .35f, 4), low = S > 100 ? 1.f : S > 1 ? .62f : .40f;
        V l = V{.80f, .92f, 1.12f} * (.165f * moonGlow * (.74f * expf(-tm * 1.25f) + .20f * expf(-tm * .36f) + .02f * expf(-tm * .08f))) + V{1.f, .42f, .17f} * (.130f * low * dayGlow * (.80f * expf(-td * 1.2f) + .16f * expf(-td * .30f))) + V{.0042f, .0064f, .0115f} * (open * (.35f + .95f * up));
        float deep = clamp(.55f - (p.y - f0.SEA) / 9 + 1.1f * noise({p.x / 13 + f0.seed, p.y / 6 + 40, p.z / 13}) - .10f * f); V ice = mix(V{.96f, .94f, .90f}, V{.84f, .68f, .54f}, deep * .75f);
        V haze = V{.0085f, .0115f, .0185f} + V{.115f, .048f, .018f} * powf(clamp(.5f + .5f * dot(unit({d.x, 0, d.z}), unit({day.x, 0, day.z}))), 6); c = c + mix(l * ice, haze, air) * (left * a); }
      sum += t * S * left * a; weight += left * a; left *= 1 - a; t += ds; }
    if (bolt > 0) light[0] += left * bolt; depth = weight > .02f ? sum / weight : 0; };

  auto disc = [&](V d, V at, float size, V a, V b, V &c) { V e = d - at; float r = size / 2 * DEG, q = len(e) / r; if (q > 1.06f) return; V x = unit(cross({0, 1, 0}, at)), y = cross(at, x); float px = dot(e, x) / r, py = dot(e, y) / r, pz = sqrtf(std::max(0.f, 1 - q * q)); V n = x * px + y * py - at * pz, sun = unit(look(-91, -18)); float l = std::max(0.f, dot(n, unit(sun + at * -1.1f))); // Nearly full
    c = mix(c, mix(a, b, clamp(.5f + 1.4f * fbm({px * 3 + 3, py * 3, pz * 3}, 5))) * (l * 1.25f + .006f), 1 - step(.97f, 1.04f, q)); };
  auto space = [&](V d) { float high = asinf(clamp(d.y, -1, 1)) / DEG, side = .5f + .5f * dot(unit({d.x, 0, d.z}), unit({day.x, 0, day.z})); V c = sky(d, .85f); disc(d, moon, 1.5f, rgb(0xd9b24a), rgb(0xf0e2a0), c); const float a = acosf(clamp(dot(d, moon), -1, 1)) / DEG; c = c + V{.95f, .88f, .66f} * (.05f * expf(-a / 1.1f) + .012f * expf(-a / 7));
    float h = std::max(0.f, high), dusk = powf(clamp(side), 9), wide = powf(clamp(side), 3); c = c * (1 - .85f * clamp(dusk * expf(-h / 9) + .35f * expf(-h / 6)));
    return c + V{.0042f, .0062f, .0120f} * (1 + 1.6f * expf(-h / 14)) + V{.98f, .40f, .13f} * (.62f * dusk * expf(-h / 3.2f)) + V{.62f, .30f, .20f} * (.17f * wide * expf(-h / 8)) + V{.12f, .17f, .34f} * (.16f * wide * expf(-h / 22)); };

  const int H = W / 2, SS = flashes ? 1 : 2; const string name = out + "jupiter_night"; vector<uint8_t> img((size_t)W * H * 4), back(flashes ? (size_t)W * H * 4 : 0); vector<float> far(1024 * 512);
  auto ray = [&](int x, int y, int i, int j) { float u = ((x + (i + .5f) / SS) / W - .5f) * 2 * PI, v = (.5f - (y + (j + .5f) / SS) / H) * PI; return V{sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}; };
  // The clouds around the deck: colour and how thick they are, or the light of the strikes on them
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float a = 0, z = 0, w = 0, l[4] = {}; for (int j = 0; j < SS; j++) for (int i = 0; i < SS; i++) { float left = 1, depth = 0; trace(layers[0], ray(x, y, i, j), W * SS, c, l, left, depth); a += 1 - left; z += depth * (1 - left); w += 1 - left; }
      a /= SS * SS; if (a > .985f) a = 1; const float e = std::max(a, 1e-3f); uint8_t *p = &img[((size_t)y * W + x) * 4];
      if (flashes) { for (int s = 0; s < 4; s++) p[s] = 255 * sqrtf(clamp(l[s] / e)) + .5f; continue; }
      c = film(c * (1.f / (SS * SS))); float grain = ((hash(x, y, 3) & 255) / 255.f - .5f) / 255; p[0] = code(std::min(1.f, c.x / e) + grain * c.x); p[1] = code(std::min(1.f, c.y / e) + grain * c.y); p[2] = code(std::min(1.f, c.z / e) + grain * c.z); p[3] = 255 * a + .5f; const int k = std::max(1, W / 1024); if (x % k == 0 && y % k == 0) far[(size_t)(y / k) * 1024 + x / k] = a > .05f ? z / w : 0; } });
  if (flashes) { savePam(name + "_near_flash.pam", W, H, img);
    rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c, d = ray(x, y, 0, 0); float l[4] = {}, left = 1, depth; trace(layers[1], d, W, c, l, left, depth); trace(layers[2], d, W, c, l, left, depth); for (int s = 0; s < 4; s++) back[((size_t)y * W + x) * 4 + s] = 255 * sqrtf(clamp(l[s])) + .5f; } }); savePam(name + "_flash.pam", W, H, back); return; }
  savePam(name + "_near.pam", W, H, img); saveDepth(name + "_near_depth.f32", far);
  save("jupiter_night", W, out, [&](V d) { V c; float left = 1, depth, none[4]; trace(layers[1], d, W * 2, c, none, left, depth); trace(layers[2], d, W * 2, c, none, left, depth); return left > .01f ? c + space(d) * left : c; });
}


// --- In the shadow of the moon Io. It hangs in front of the sun, so on the deck it is dusk, but all around on the horizon the clouds are
// still in the sun: the shadow is only 3,600 km wide. The same clouds three times, as at night. Io and the sun are not in the picture,
// because they move. `shadow` paints how dark it is. `sunlight` paints the light that the sun adds when the edge of the shadow comes by:
// its colour, and in the fourth channel when it gets there. 1 = first, far away in the west; .5 = at the deck; 0 = far away in the east. ---
static void shadow(int W, const string &out, bool sunlight) {
  const vector<Layer> layers{
    {{{{-180, 12}, {-155, 19}, {-128, 15}, {-108, 1}, {-92, -10}, {-74, -17}, {-52, -20}, {-30, -15}, {-12, -19}, {10, -24}, {30, -17}, {46, -3}, {56, 3}, {66, -8}, {80, -20}, {98, -17}, {114, 0}, {132, 16}, {155, 11}, {180, 12}}, -5.6f, 23.7f}, 1},
    {{{{-180, 17}, {-152, 21}, {-128, 10}, {-112, 13}, {-98, 5}, {-84, -5}, {-60, -9}, {-40, -3}, {-26, 4}, {-13, 11}, {-2, 0}, {14, -9}, {32, -10}, {50, 7}, {60, 13}, {72, 0}, {88, -9}, {104, -4}, {120, 9}, {145, 19}, {180, 17}}, -5.6f, 63.1f}, 12},
    {{{{-180, 5}, {-150, 7}, {-120, 3}, {-96, 5.5f}, {-80, 1.0f}, {-58, -1.5f}, {-38, .5f}, {-22, 3}, {-4, -1}, {16, -1}, {38, 1.5f}, {60, 5}, {80, 0}, {96, -1.5f}, {116, 2.5f}, {150, 6}, {180, 5}}, -5.6f, 119.4f}, 150}};
  const V sun = look(-60, 24), west = look(-90, 0), glows[3] = {look(-60, 5), look(75, 5), look(178, 5)};
  // The light rolls in from the west: first over the clouds far away, last over the ones near the deck. Its edge is not a straight line
  auto arrival = [&](V d, float away) { V flat = unit({d.x, 0, d.z}); return .5f + .47f * dot(flat, west) * std::min(1.f, .10f + .90f * logf(1 + away / 3) / logf(1 + 9000 / 3.f)) + .035f * noise(flat * 6.f + V{0, 2 * logf(1 + away), 0}); };
  auto trace = [&](const Layer &layer, V d, int size, V &c, V &lit, float &when, float &left, float &depth) { // Adds one layer behind what is there already
    const CloudField &f0 = layer.field; const float S = layer.scale, near = S > 1 ? 7 : 2.4f, pixel = 2 * PI / size; float t = near, sum = 0, weight = 0, ring[3]; if (d.y > .55f) return;
    for (int g = 0; g < 3; g++) ring[g] = .80f * phase(dot(d, glows[g]), .55f) + .10f; const float glow = .55f * phase(dot(d, sun), .62f) + .45f * phase(dot(d, sun), -.15f), low = S > 100 ? 1.f : S > 1 ? .85f : .70f;
    for (int i = 0; i < 280 && t < 95 && left > .01f; i++) { V p = d * t; int n = t * pixel > .10f ? 5 : t * pixel > .035f ? 6 : 7; float in = step(near, near + 4, t), f = f0.inside(p, n) * (S > 1 ? in : 1.f) - (S > 1 ? 3 * (1 - in) : 0); if (f <= 0) { t += std::min(3.f, std::max(.05f + .004f * t, -f * .42f)); continue; }
      const float ds = .10f + .011f * t, k = CloudField::thick(f, t), a = 1 - expf(-k * 2.6f * ds), air = 1 - expf(-t * S / (S > 100 ? 9000.f : 2600.f)), open = expf(-std::max(0.f, f) * .55f), up = clamp(.5f + (p.y - f0.SEA) / 22);
      float around = 0; for (int g = 0; g < 3; g++) { float tau = f0.between(p, glows[g], 4, .30f, 4); around += ring[g] * (.86f * expf(-tau * 1.45f) + .07f * expf(-tau * .34f)); }
      V l = V{1.f, .59f, .33f} * (.150f * low * around) + V{.0170f, .0285f, .0640f} * (open * (.25f + 1.1f * up)) + V{.009f, .005f, .005f} * (open * (1 - up));
      float deep = clamp(.55f - (p.y - f0.SEA) / 9 + 1.1f * noise({p.x / 13 + f0.seed, p.y / 6 + 40, p.z / 13}) - .10f * f), old = clamp(.5f + 1.4f * noise({p.x / 21 + 9, p.y / 12, p.z / 21})); V ice = mix(V{.98f, .94f, .87f}, mix(V{.88f, .71f, .52f}, V{.80f, .53f, .37f}, old), deep * .52f);
      const float share = left * a; c = c + mix(l * ice, V{.012f, .017f, .030f} + V{.190f, .098f, .048f} * (S > 100 ? 1.f : .42f), air) * share;
      if (sunlight) { float tau = f0.between(p, sun, 7, .18f, 5); V s = V{1.f, .860f, .660f} * (.98f * glow * (.62f * expf(-tau * 1.15f) + .30f * expf(-tau * .30f) + .08f * expf(-tau * .06f))) + V{.105f, .108f, .118f} * (open * (.50f + .80f * up)) + V{.110f, .066f, .040f} * (open * (1 - .6f * up)); lit = lit + mix(s * ice, V{.40f, .35f, .30f}, air * .85f) * share; when += arrival(d, t * S) * share; }
      sum += t * S * share; weight += share; left *= 1 - a; t += ds; }
    depth = weight > .02f ? sum / weight : 0; };

  // The sky: stars in the middle of the day, and the light of the world outside the shadow all around
  auto space = [&](V d) { const float high = asinf(clamp(d.y, -1, 1)) / DEG, h = std::max(0.f, high), yaw = atan2f(d.x, -d.z); V flat{sinf(yaw), 0, -cosf(yaw)}; const float uneven = 1 + .35f * noise(flat * 1.7f + V{3, 1, 8}) + .18f * noise(flat * 5.f + V{0, h / 6, 0});
    V c = sky(d, .85f) * (1 - .92f * expf(-h / 11)); c = c + V{1.f, .60f, .27f} * (.95f * uneven * expf(-h / 2.9f)) + V{.72f, .36f, .24f} * (.27f * uneven * expf(-h / 7.f)) + V{.20f, .23f, .40f} * (.105f * expf(-h / 17)) + V{.0050f, .0078f, .0165f};
    const float top = .75f + .75f * fbm(flat * 9.f + V{5, 2, 1}, 5) + .12f * noise(flat * 90.f), streak = fbm({flat.x * 14, high * 3.2f, flat.z * 14}, 6); return mix(c, V{1.f, .765f, .49f} * (.74f + .55f * streak), .80f * (1 - step(top - .10f, top + .16f, high))); }; // Clouds in the sun, further away than the shadow reaches
  auto day = [&](V d) { const float h = std::max(0.f, asinf(clamp(d.y, -1, 1)) / DEG), toSun = acosf(clamp(dot(d, sun), -1, 1)) / DEG; return V{.20f, .30f, .47f} * (.42f * expf(-h / 16) + .10f) + V{.80f, .64f, .47f} * (.46f * expf(-h / 6)) + V{1.f, .86f, .66f} * (.30f * expf(-toSun / 7) + .10f * expf(-toSun / 20)); };

  const int H = W / 2, SS = 2; const string name = out + "jupiter_shadow"; vector<uint8_t> img((size_t)W * H * 4), back(sunlight ? (size_t)W * H * 4 : 0); vector<float> far(1024 * 512);
  auto ray = [&](int x, int y, int i, int j) { float u = ((x + (i + .5f) / SS) / W - .5f) * 2 * PI, v = (.5f - (y + (j + .5f) / SS) / H) * PI; return V{sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}; };
  auto root = [](float v) { return (uint8_t)(255 * sqrtf(clamp(v)) + .5f); };
  auto keep = [&](uint8_t *p, V dark, V lit, float when, float grain) { V more = film(dark + lit) - film(dark); p[0] = root(more.x); p[1] = root(more.y); p[2] = root(more.z); p[3] = 254 * clamp(when) + grain; }; // Dark and light together are just as bright as a picture in the sun. The grain hides the 255 steps of time in the smooth sky
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c, s; float a = 0, z = 0, w = 0, when = 0; for (int j = 0; j < SS; j++) for (int i = 0; i < SS; i++) { float left = 1, depth = 0; trace(layers[0], ray(x, y, i, j), W * SS, c, s, when, left, depth); a += 1 - left; z += depth * (1 - left); w += 1 - left; }
      const float e = std::max(a, 1e-3f); a /= SS * SS; if (a > .985f) a = 1; uint8_t *p = &img[((size_t)y * W + x) * 4]; if (sunlight) { keep(p, c * (1 / e), s * (1 / e), when / e, (hash(x, y, 5) & 255) / 255.f); continue; }
      c = film(c * (1 / e)); float grain = ((hash(x, y, 3) & 255) / 255.f - .5f) / 255; p[0] = code(c.x + grain * c.x); p[1] = code(c.y + grain * c.y); p[2] = code(c.z + grain * c.z); p[3] = 255 * a + .5f; const int k = std::max(1, W / 1024); if (x % k == 0 && y % k == 0) far[(size_t)(y / k) * 1024 + x / k] = a > .05f ? z / w : 0; } });
  if (sunlight) { savePam(name + "_near_sunlight.pam", W, H, img);
    rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c, s; float when = 0; for (int j = 0; j < SS; j++) for (int i = 0; i < SS; i++) { V d = ray(x, y, i, j); float left = 1, depth; trace(layers[1], d, W * SS, c, s, when, left, depth); trace(layers[2], d, W * SS, c, s, when, left, depth); if (left > .01f) { c = c + space(d) * left; s = s + day(d) * left; when += (.60f + .13f * dot(d, west)) * left; } }
        const float n = 1.f / (SS * SS); keep(&back[((size_t)y * W + x) * 4], c * n, s * n, when * n, (hash(x, y, 7) & 255) / 255.f); } }); savePam(name + "_sunlight.pam", W, H, back); return; }
  savePam(name + "_near.pam", W, H, img); saveDepth(name + "_near_depth.f32", far);
  save("jupiter_shadow", W, out, [&](V d) { V c, s; float left = 1, depth, when = 0; trace(layers[1], d, W * 2, c, s, when, left, depth); trace(layers[2], d, W * 2, c, s, when, left, depth); return left > .01f ? c + space(d) * left : c; });
}
// Four loose wisps of the same cloud, seen from the front with the sun on the left: 2 x 2 in one picture
static void wisps(int W, const string &out) {
  const V sun = unit(V{-.93f, .19f, -.05f}); const int half = W / 2; vector<uint8_t> img((size_t)W * W * 4);
  rows(W, [&](int y) { for (int x = 0; x < W; x++) { const int which = (y / half) * 2 + x / half; const float seed = which * 31.7f + 5; V c; float cover = 0;
      for (int k = 0; k < 4; k++) { const float u = ((x % half) + (k % 2 + .5f) / 2) / half * 2 - 1, v = 1 - ((y % half) + (k / 2 + .5f) / 2) / half * 2; float left = 1; V sum;
        auto thick = [&](V p) { V q = p; q.x += .28f * noise({p.x * 1.3f + seed, p.y * 1.3f, p.z * 1.3f}); q.y += .20f * noise({p.x * 1.6f, p.y * 1.6f + seed, p.z * 1.6f}); float ball = 1 - sqrtf(q.x * q.x * 1.25f + q.y * q.y * 3.6f + q.z * q.z * 3.2f), rim = 1 - step(.70f, .97f, std::max(fabsf(p.x), fabsf(p.y))); float torn = fbm({p.x * 1.7f + seed, p.y * 3.1f + seed, p.z * 2.2f}, 7, .60f); return std::max(0.f, ball * 1.15f + 1.35f * torn - .22f) * rim; };
        for (float z = -.6f; z < .6f && left > .02f; z += .03f) { V p{u, v, z}; float d = thick(p); if (d <= 0) continue; float tau = 0; for (int j = 1; j <= 5; j++) tau += thick(p + sun * (.09f * j)) * .09f; float a = 1 - expf(-d * 5.5f * .03f); V l = V{1.f, .860f, .660f} * (.80f * expf(-tau * 5.f) + .22f * expf(-tau)) + V{.20f, .165f, .145f}; sum = sum + l * V{.98f, .92f, .82f} * (left * a); left *= 1 - a; }
        c = c + sum; cover += 1 - left; }
      const float e = std::max(cover, 1e-3f); uint8_t *p = &img[((size_t)y * W + x) * 4]; V r = film(c * (1 / e)); p[0] = code(r.x); p[1] = code(r.y); p[2] = code(r.z); p[3] = 255 * clamp(cover / 4) + .5f; } });
  FILE *f = fopen((out + "wisps.pam").c_str(), "wb"); fprintf(f, "P7\nWIDTH %d\nHEIGHT %d\nDEPTH 4\nMAXVAL 255\nTUPLTYPE RGB_ALPHA\nENDHDR\n", W, W); fwrite(img.data(), 1, img.size(), f); fclose(f);
}

// --- Saturn: in the middle of the B ring, with the ice (made in Blender) at your feet ---------------------------------
static bool NEAR = false; // The place where Voyager 2 is, instead of the place where the player lands
static void saturn(int W, const string &out) {
  const float R = 1, AT = 105000 / 60268.f, FLAT = .902f; const V centre = {0, 0, -AT}; const V sun = unit({-.80f, .26f, .42f});
  Curve bands{{{0, rgb(0xe9d6ac)}, {8, rgb(0xf0dfb8)}, {17, rgb(0xd9bf8d)}, {23, rgb(0xe6d0a0)}, {30, rgb(0xcbb083)}, {37, rgb(0xdcc797)}, {44, rgb(0xb9a47c)}, {52, rgb(0xc9b88f)}, {60, rgb(0xa79b7c)}, {68, rgb(0xb5a988)}, {75, rgb(0x8f8c78)}, {80, rgb(0x7b8078)}, {90, rgb(0x6d7672)}}};
  auto moon = [&](V d, V at, float size, V tint, V &c) { V e = d - at; float r = size / 2 * DEG, q = len(e) / r; if (q > 1.1f) return; V x = unit(cross({0, 1, 0}, at)), y = cross(at, x); V n = x * (dot(e, x) / r) + y * (dot(e, y) / r) - at * sqrtf(std::max(0.f, 1 - q * q)); c = mix(c, tint * (1.2f * std::max(0.f, dot(n, sun)) + .003f), 1 - step(.94f, 1.08f, q)); };
  save("saturn", W, out, [&](V d) {
    V c = sky(d, .55f) + sunAt(d, sun, .056f, .75f); moon(d, look(48, 15), .55f, rgb(0xd99a48), c); moon(d, look(-33, 9), .32f, rgb(0xf4f6f8), c); moon(d, look(71, 5), .4f, rgb(0xcfccc6), c);
    V s = {1, 1 / FLAT, 1}; V o = centre * -1 * s, e = d * s; float k = len(e); e = e * (1 / k); float b = dot(o, e), g = dot(o, o) - R, q = b * b - g; float miss = sqrtf(std::max(0.f, dot(o, o) - b * b)); if (b > 0) return c;
    V close = o + e * -b; if (q < 0) { V n = unit(close * s); return c + V{.60f, .52f, .38f} * (step(-.1f, .35f, dot(n, sun)) * (.5f * expf(-(miss - 1) * 420) + .05f * expf(-(miss - 1) * 70))); }
    V p = o + e * (-b - sqrtf(q)); V n = unit(p * s); float lat = asinf(clamp(p.y, -1, 1)) / DEG, lon = atan2f(p.x, p.z) / DEG;
    float wave = lat + .5f * noise({lon / 14, lat / 3, 2}) + .16f * noise({lon / 4, lat, 4}); V a = bands.at(fabsf(wave)); a = a * (1 + .055f * fbm({lon / 40, lat * 1.4f, 7}, 5, .6f) + .035f * fbm({lon / 9, lat * 3.1f, 9}, 5));
    { float r = 90 - lat, side = 14.2f / cosf(fmodf(fabsf(lon) + 30, 60) * DEG - 30 * DEG); a = a * (1 - .28f * expf(-powf((r - side) / 1.1f, 2))); } // The six-sided jet stream around the north pole
    float l = dot(n, sun), mu = std::max(0.f, dot(n, d * -1)); V r = a * (powf(std::max(0.f, l), .9f) * 1.22f * (.4f + .6f * powf(mu, .5f)));
    r = r + a * V{.9f, .95f, 1.1f} * (.024f * step(.5f, -.6f, l)); // Light that the rings throw on the night side
    return mix(r, V{.62f, .55f, .42f} * std::max(0.f, l + .1f), powf(1 - mu, 4) * .5f); });
}


// --- Saturn: in the gap between the clouds and the rings, where Cassini flew 22 times -----------------------------------
// You are a little north of the plane of the rings, so they rise from behind the planet and go over your head like an arch.
static void saturnGap(int W, const string &out) {
  const float D = setting("HEIGHT", 1.045f), FLAT = .902f; const V centre = look(0, setting("TILT", -54)) * D; const V up = unit(centre * -1);
  const V side = unit(cross(up, look(0, 0))); const float A = setting("AXIS", -14) * DEG; const V ahead = unit(cross(side, up)); // Along the equator, away from you
  const V north = unit(side * -cosf(A) + ahead * sinf(A) + up * setting("NORTH", .24f)); const V a1 = unit(cross(north, up)), a2 = cross(north, a1); const float turn = dot(a2, up) < 0 ? -1 : 1; /* The seam of the longitude is on the far side */ const V sun = unit(look(setting("SUNYAW", 130), setting("SUNPITCH", 28)));
  Curve bands{{{0, rgb(0xe9d6ac)}, {8, rgb(0xf0dfb8)}, {17, rgb(0xd9bf8d)}, {23, rgb(0xe6d0a0)}, {30, rgb(0xcbb083)}, {37, rgb(0xdcc797)}, {44, rgb(0xb9a47c)}, {52, rgb(0xc9b88f)}, {60, rgb(0xa79b7c)}, {68, rgb(0xb5a988)}, {90, rgb(0x8f8c78)}}};
  // How much light a ring stops, from the inside out in radii of the planet: D, C, B, the Cassini division, A with its gap
  Curve dense{{{1.11f, {0, 0, 0}}, {1.13f, {.02f, 0, 0}}, {1.235f, {.03f, 0, 0}}, {1.245f, {.16f, 0, 0}}, {1.50f, {.26f, 0, 0}}, {1.525f, {.30f, 0, 0}}, {1.535f, {.86f, 0, 0}}, {1.945f, {.96f, 0, 0}}, {1.952f, {.10f, 0, 0}}, {2.02f, {.16f, 0, 0}}, {2.03f, {.72f, 0, 0}}, {2.21f, {.62f, 0, 0}}, {2.2135f, {.02f, 0, 0}}, {2.2165f, {.02f, 0, 0}}, {2.22f, {.60f, 0, 0}}, {2.267f, {.55f, 0, 0}}, {2.272f, {0, 0, 0}}}};
  save("saturn_gap", W, out, [&](V d) {
    V c = sky(d, .6f) + sunAt(d, sun, .056f, .8f); float far = 1e9f;
    auto squash = [&](V p) { return p + north * (dot(p, north) * (1 / FLAT - 1)); }; V o = squash(centre * -1), e = squash(d); float k = len(e); e = e * (1 / k); float b = dot(o, e), q = b * b - dot(o, o) + 1, miss = sqrtf(std::max(0.f, dot(o, o) - b * b)); V r = c;
    if (b < 0 && q >= 0) { float t = (-b - sqrtf(q)) / k; far = t; V p = d * t - centre, n = unit(squash(squash(p))); float lat = asinf(clamp(dot(squash(p), north), -1, 1)) / DEG, lon = atan2f(dot(p, a1) * turn, dot(p, a2) * turn) / DEG, wide = t * 40;
      float wave = lat + .7f * noise({lon / 11, lat / 2.2f, 2}) + .22f * noise({lon / 2.6f, lat * 1.2f, 4}) + .05f * noise({lon * 1.6f, lat * 5, 6}); V a = bands.at(fabsf(wave));
      a = a * a * V{1.25f, 1.30f, 1.42f}; a = a * (1 + .26f * fbm({lon / 30, wave * 1.5f, 7}, 6, .62f) + .24f * detail({lon / 3.2f, wave * 6.5f, 9}, 7, .62f, wide * .05f) + .13f * detail({lon * 2.2f, wave * 26, 15}, 6, .6f, wide * .3f)); float curl = step(.16f, .52f, detail({lon / 1.7f + .8f * noise({lon * .8f, lat * 2, 3}), wave * 4.4f, 33}, 7, .6f, wide * .08f)); a = mix(a, V{.98f, .93f, .80f}, .34f * curl);
      float l = dot(n, sun), mu = std::max(0.f, dot(n, d * -1)); r = a * (powf(std::max(0.f, l), .85f) * 1.02f * (.45f + .55f * powf(mu, .45f))) + a * V{.9f, .95f, 1.1f} * .02f;
      { float s = dot(sun, north); if (fabsf(s) > 1e-3f) { float g = -dot(p, north) / s; if (g > 0) { V h = p + sun * g; r = r * (1 - .62f * dense.at(len(h)).x); } } } // The shadow of the rings on the clouds
      float haze = 1 - expf(-powf(t / 1.05f, 2)); r = mix(r, V{.86f, .74f, .52f} * (.06f + .66f * std::max(0.f, l)), clamp(haze * .55f + .5f * powf(1 - mu, 6))); }
    else if (b < 0) { V n = unit(o + e * -b); r = r + V{.66f, .56f, .38f} * (step(-.1f, .35f, dot(n, sun)) * (.6f * expf(-(miss - 1) * 260) + .07f * expf(-(miss - 1) * 45)) * step(0, .25f, -b)); }
    float t = dot(centre, north) / dot(d, north); if (t > 0 && t < far) { V p = d * t - centre; float g = len(p); if (g > 1.1f && g < 2.28f) { float soft = std::min(.05f, .0009f * t / std::max(.02f, fabsf(dot(d, north)))); float cover = 0, tone = 0; // From close by the edge is sharp, far away it is a blur
      for (int i = -2; i <= 2; i++) { float x = g + i * soft * .5f; cover += dense.at(x).x / 5; tone += (.16f * detail({x * 90, 3, 1}, 6, .75f, soft * 90) + .10f * detail({x * 700, 8, 1}, 4, .7f, soft * 700)) / 5; }
      float slant = 1 / std::max(.05f, fabsf(dot(d, north))); float stop = 1 - powf(1 - clamp(cover * (1 + 1.6f * tone), 0, .985f), std::min(5.f, .5f + .5f * slant)); float lit = 1; { float s = dot(p, sun); V m = squash(p - sun * s); if (s < 0 && dot(m, m) < 1) lit = .03f; }
      bool sameSide = dot(sun, north) * dot(centre * -1, north) > 0; V ice = mix(rgb(0x9d9282), rgb(0xe9d9ba), clamp((g - 1.2f) / .5f)) * (1 + 1.5f * tone); r = mix(r, ice * (lit * (sameSide ? .95f : .30f)), stop); } }
    return r; });
}

// --- Uranus: beside the rings, which stand upright because the whole planet lies on its side ---------------------------
static void uranus(int W, const string &out) {
  const V axis = unit(V{-.93f, .13f, .34f}); // The north pole points left and a little to you, almost straight at the Sun
  const V sun = unit(axis + V{.02f, .22f, .06f}); const bool near = NEAR; // The landing is two and a half times its own radius away. Voyager 2 waits just above the clouds
  const V centre = near ? look(6, setting("TILT", -50)) * setting("HEIGHT", 1.07f) : look(4, 9) * 2.55f; const float K = 1 / 25559.f;
  struct Ring { float r, w, a; }; const vector<Ring> rings{ /* radius and width in km, drawn wider than the real 2 to 100 km so that you can see them */ {41837, 60, .30f}, {42234, 60, .30f}, {42571, 60, .32f}, {44718, 110, .42f}, {45661, 120, .42f}, {47176, 60, .34f}, {47627, 90, .44f}, {48300, 120, .46f}, {50024, 60, .3f}, {51149, 420, .85f}};
  const V a1 = unit(cross(axis, {0, 0, 1})), a2 = cross(axis, a1); // The plane of the rings. The moons move in it, so they are real objects and not painted
  save(near ? "uranus_voyager" : "uranus", W, out, [&](V d) {
    V c = sky(d, .75f) + sunAt(d, sun, .028f, .6f);
    float b = dot(centre, d), dd = dot(centre, centre), miss = sqrtf(std::max(0.f, dd - b * b)), far = 1e9f; V r = c;
    if (b > 0 && miss < 1) { far = b - sqrtf(1 - miss * miss); V n = unit(d * far - centre); float lat = asinf(clamp(dot(n, axis), -1, 1)) / DEG, l = dot(n, sun), mu = std::max(0.f, dot(n, d * -1));
      V a = mix(rgb(0x93c6cc), rgb(0xa9d5d8), step(20, 48, lat)); a = mix(a, rgb(0xdcefee), .62f * step(43, 74, lat)); V x = n * 1.f; float lonn = atan2f(dot(x, a1), dot(x, a2)) / DEG; a = a * (1 + .016f * sinf(lat * .33f) + .012f * fbm({lonn / 60, lat / 5, 3}, 4));
      for (int i = 0; i < 4; i++) { static const float LO[] = {30, 85, 150, 60}, LA[] = {33, 29, 36, 57}; float u = (lonn - LO[i]) / 7, v = (lat - LA[i]) / 1.1f; a = mix(a, V{.92f, .96f, .97f}, .38f * expf(-u * u - v * v) * clamp(.6f + 1.2f * noise({lonn / 3, lat, 1.f * i}))); }
      if (near) { float wind = lat + .8f * noise({lonn / 9, lat / 2, 6}); a = a * (1 + .05f * fbm({lonn / 22, wind * .9f, 11}, 5, .6f) + .035f * fbm({lonn / 3, wind * 3.2f, 13}, 6, .6f)); float wisp = step(.12f, .5f, fbm({lonn / 6, wind * 1.6f, 21}, 6, .6f)); a = mix(a, V{.93f, .97f, .98f}, .34f * wisp); }
      r = a * (powf(std::max(0.f, l), .85f) * 1.12f * (.36f + .64f * powf(mu, .55f))); r = mix(r, V{.55f, .74f, .78f} * std::max(0.f, l + .1f), .4f * powf(1 - mu, 4)); }
    else if (b > 0) { V n = unit(d * b - centre); r = r + V{.40f, .60f, .64f} * (step(-.1f, .4f, dot(n, sun)) * (.45f * expf(-(miss - 1) * 300) + .05f * expf(-(miss - 1) * 50))); }
    float t = dot(centre, axis) / dot(d, axis); if (t > 0 && t < far) { V p = d * t - centre; float q = len(p) / K; float lit = 1; { float s = dot(p, sun); V e = p - sun * s; if (s < 0 && dot(e, e) < 1) lit = .02f; }
      float cover = 0; for (auto &g : rings) { float w = g.w * .42f, soft = 22 * t; cover = std::max(cover, g.a * step(g.r - w - soft, g.r - w + soft, q) * (1 - step(g.r + w - soft, g.r + w + soft, q))); }
      float dust = q > 38000 && q < 52500 ? .022f * (1 + .6f * noise({q / 700, 1, 1})) * step(38000, 41000, q) * (1 - step(51400, 52500, q)) : 0; float glitter = 1 + .25f * noise(p * 60.f);
      r = mix(r, V{.215f, .205f, .195f} * (lit * glitter), cover) + V{.5f, .5f, .5f} * (dust * lit * .35f); }
    return r; });
}

// --- Neptune: 260 km above the blue haze, with ribbons of white ice cloud below ----------------------------------------
static void neptune(int W, const string &out) {
  const bool near = NEAR; const float R = 24622, H = near ? setting("HEIGHT", 430) : 270, TOP = 68, X0 = near ? 5200 : 0, Y0 = near ? 3100 : 0; const V sun = unit({-.62f, .36f, -.70f}); // Low, so that every ribbon has a shadow
  const V o = {0, R + H, 0}; const float ANG = 24 * DEG; // The ribbons run away from you, a bit to the right
  auto flat = [&](V p, float &x, float &y) { V n = unit(p); float a = atan2f(n.x, n.y) * R, b = atan2f(-n.z, n.y) * R; x = a * cosf(ANG) - b * sinf(ANG); y = a * sinf(ANG) + b * cosf(ANG); x += X0; y += Y0; }; // y = along the wind
  const float SX = setting("SPOTX", -60), SY = setting("SPOTY", 1150); auto away = [&](float x, float y) { float w = .10f * noise({x / 260, y / 260, 41}); float dx = (x - X0 - SX) / 640, dy = (y - Y0 - SY) / 480; return sqrtf(dx * dx + dy * dy) + w; }; // From the middle of the dark spot (0) to its edge (1)
  auto cover = [&](float x, float y) { float bend = 70 * noise({x / 900, y / 1700, 3}) + 16 * noise({x / 160, y / 520, 5}); float u = x + bend; float lanes = fbm({u / 210, y / 2600, 8}, 3), rib = fbm({u / 46, y / 420, 12}, 5, .62f), comb = fbm({u / 9 + .4f * rib, y / 60, 19}, 6, .64f), lump = fbm({u / 3.2f + comb, y / 14, 27}, 5, .62f); float open = 0, rim = 0; if (near) { float q = away(x, y); open = step(1.12f, .86f, q); rim = step(.86f, 1.04f, q) * step(1.38f, 1.08f, q) * step(-.2f, .8f, (y - Y0 - SY) / 480); } return step(.06f, .50f, (lanes * 1.15f + .50f * rib + .32f * comb + .15f * lump + .03f) - 1.1f * open + .42f * rim * (.7f + rib)); };
  auto deck = [&](float x, float y) { float w = fbm({x / 620 + .3f * noise({y / 900, x / 500, 2}), y / 2300, 31}, 5), s = fbm({x / 60, y / 1100, 37}, 5, .55f); float dx = (x + 560) / 520, dy = (y - 1500) / 760, spot = near ? step(1.08f, .62f, away(x, y)) : expf(-powf(dx * dx + dy * dy, 1.6f)); V c = mix(rgb(0x3f86ad), rgb(0x86bfd4), clamp(.45f + 1.25f * w + .45f * s)); if (near) { float a = atan2f(y - Y0 - SY, x - X0 - SX), q = away(x, y); c = c * (1 + .22f * spot * fbm({a * 1.3f + q * 3.5f, q * 5, 51}, 5)); } return near ? c * mix(V{1, 1, 1}, V{.22f, .36f, .56f}, spot) : c * (1 - .42f * spot); };
  save(near ? "neptune_voyager" : "neptune", W, out, [&](V d) {
    V c = sky(d, .9f) + sunAt(d, sun, .018f, 1.f); { V at = look(32, 21), e = d - at; float r = .62f / 2 * DEG, q = len(e) / r; if (q < 1.1f) { V x = unit(cross({0, 1, 0}, at)), y = cross(at, x); V n = x * (dot(e, x) / r) + y * (dot(e, y) / r) - at * sqrtf(std::max(0.f, 1 - q * q)); c = mix(c, mix(rgb(0xe6d3cb), rgb(0xb9aaa8), clamp(.5f + noise(n * 3.f))) * (1.2f * std::max(0.f, dot(n, sun)) + .004f), 1 - step(.92f, 1.08f, q)); } }
    float b = dot(o, d), t = hit(o, d, R); float s1 = dot(d, sun);
    if (t < 0) { float h = sqrtf(std::max(0.f, dot(o, o) - b * b)) - R; if (b > 9000) return c; // Haze: how much air there is along the way, whether you look up or down
      float g = expf(-h / 26) * .5f * erfcf(b / 1131) + .10f * expf(-h / 95) * erfcf(b / 2175); V glow = mix(V{.36f, .66f, .84f}, V{.72f, .86f, .92f}, clamp(expf(-h / 14) * .5f * erfcf(b / 830))); return c * expf(-3 * g) + glow * (g * (.55f + .9f * powf(std::max(0.f, s1), 6))) * .8f; }
    V p = o + d * t; float x, y; flat(p, x, y); V n = unit(p); float l = std::max(0.f, dot(n, sun)), mu = std::max(.02f, dot(n, d * -1));
    float reach = TOP / std::max(.12f, dot(n, sun)); float sx, sy; flat(p + sun * reach, sx, sy); float shade = cover(sx, sy); flat(p + sun * (reach * 1.12f), sx, sy); shade = .5f * shade + .5f * cover(sx, sy);
    V r = deck(x, y) * (.15f + 1.32f * l * (1 - .94f * shade)); float see = 1, shift = (hash((int)(d.x * 1e6f), (int)(d.y * 1e6f), (int)(d.z * 1e6f)) & 1023) / 1024.f; V white; // The ribbons are some 20 km thick: walk through them from top to bottom
    for (int i = 0; i < 9; i++) { float h = TOP + 9 - 2.6f * (i + shift - .5f), q = hit(o, d, R + h); if (q < 0) continue; V e = o + d * q; float ex, ey; flat(e, ex, ey); float a = cover(ex, ey); float thick = a * step(9, -2, fabsf(h - TOP) - 9 * a) * .34f; if (thick < .004f) continue; thick = clamp(thick * (.7f + .5f / std::max(.18f, mu))); float fx, fy; flat(e + sun * 24, fx, fy); float side = clamp(.62f + 1.1f * (a - cover(fx, fy))); V k = V{.93f, .97f, 1.f} * (.42f + .92f * side) * (.8f + .35f * l); white = white + k * (see * thick); see *= 1 - thick; }
    r = r * see + white; float far = t / 1000, fog = 1 - expf(-powf(far / 1.75f, 2.0f)); V air = mix(V{.30f, .55f, .70f}, V{.62f, .80f, .88f}, powf(std::max(0.f, s1), 5) * .9f); return mix(r, air, fog * .86f); });
  saveFlow(near ? "neptune_voyager" : "neptune", out, [&](V d, V &e) { if (d.y < -.8f) return false; float t = hit(o, d, R + TOP); if (t < 0) return false; V p = o + d * t; V along = unit(V{sinf(ANG), 0, -cosf(ANG)}); V q = p + along * 40.f; q = unit(q) * len(p); e = unit(q - o); return true; });
}

// --- Earth: on the path of the space station, 410 km above southern Germany, looking over the Alps to Italy ---------------
static void earth(int W, const string &out, const string &map) {
  const int MW = 5400, MH = 3300; const float LON0 = -25, LAT1 = 65, RES = 60; vector<uint8_t> m((size_t)MW * MH * 3); FILE *f = fopen(map.c_str(), "rb"); if (!f || fread(m.data(), 1, m.size(), f) != m.size()) { printf("no map\n"); exit(1); } fclose(f);
  float lin[256]; for (int i = 0; i < 256; i++) lin[i] = rgb(i << 16).x; auto px = [&](int x, int y) { x = std::max(0, std::min(MW - 1, x)); y = std::max(0, std::min(MH - 1, y)); uint8_t *p = &m[((size_t)y * MW + x) * 3]; return V{lin[p[0]], lin[p[1]], lin[p[2]]}; };
  auto ground = [&](float lon, float lat) { float x = (lon - LON0) * RES - .5f, y = (LAT1 - lat) * RES - .5f; int i = (int)floorf(x), j = (int)floorf(y); float u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return mix(mix(px(i, j), px(i + 1, j), u), mix(px(i, j + 1), px(i + 1, j + 1), u), v); };
  const float R = 6371, H = 410, LAT = 47.6f * DEG, LON = 9.0f * DEG, AIM = 158 * DEG; // AIM = compass direction straight ahead
  const V U = {cosf(LAT) * cosf(LON), cosf(LAT) * sinf(LON), sinf(LAT)}, E = {-sinf(LON), cosf(LON), 0}, N = cross(U, E); const V F = N * cosf(AIM) + E * sinf(AIM), S = E * cosf(AIM) - N * sinf(AIM);
  auto globe = [&](V p) { return S * p.x + U * p.y - F * p.z; }; const V o = {0, R + H, 0}, sun = unit(look(38, 24));
  auto spot = [&](float lat, float lon) { lat *= DEG; lon *= DEG; return V{cosf(lat) * cosf(lon), cosf(lat) * sinf(lon), sinf(lat)} * R; }; const V north = spot(43.6f, 11.6f), south = spot(39.8f, 15.6f); // Italy stays free of cloud, or nobody finds the boot
  auto cloud = [&](V g, float &thick) { V q = g * (1 / 900.f); V w = q + V{fbm(q * 1.4f, 4), fbm(q * 1.4f + V{7, 1, 3}, 4), fbm(q * 1.4f + V{2, 9, 5}, 4)} * .55f; float italy = std::max(expf(-powf(len(g - north) / 420, 2)), expf(-powf(len(g - south) / 420, 2))); float big = fbm(w * 1.5f + V{4.2f, .6f, 1.7f}, 5, .55f) - .60f * italy, mid = fbm(w * 9.f, 6, .58f), fine = fbm(g * (1 / 14.f), 5, .6f); float cells = fbm(g * (1 / 26.f) + V{3, 3, 3}, 7, .64f);
    float sheet = step(.10f, .46f, big + .32f * mid + .10f * fine), pop = step(.10f, .40f, cells + .35f * fine) * step(-.30f, .20f, big + .5f * mid) * .9f; thick = std::max(sheet * clamp(.55f + 1.1f * mid + .5f * fine), pop); return thick; };
  auto air = [&](V a, V d, float t, V light, V &through) { // One bounce of sunlight in the air: blue from the air itself, white from haze
    const int n = 12; float dt = t / n; V sum, sumM; float dr = 0, dm = 0; const V BR = {.0041f, .0095f, .0232f}; const float BM = .0045f; float c = dot(d, light), pr = .0597f * (1 + c * c), g = .76f, pm = .119f * (1 - g * g) * (1 + c * c) / ((2 + g * g) * powf(1 + g * g - 2 * g * c, 1.5f));
    for (int i = 0; i < n; i++) { V p = a + d * ((i + .5f) * dt); float h = std::max(0.f, len(p) - R), r = expf(-h / 8.4f) * dt, q = expf(-h / 1.5f) * dt; dr += r; dm += q; float b = dot(p, light), k = b * b - dot(p, p) + (R + 80) * (R + 80), s = -b + sqrtf(std::max(0.f, k)); if (hit(p, light, R) > 0) continue; float lr = 0, lm = 0; for (int j = 0; j < 4; j++) { V e = p + light * ((j + .5f) * s / 4); float y = std::max(0.f, len(e) - R); lr += expf(-y / 8.4f) * s / 4; lm += expf(-y / 1.5f) * s / 4; }
      V x = BR * (dr + lr); float y = BM * 1.1f * (dm + lm); V z = {expf(-x.x - y), expf(-x.y - y), expf(-x.z - y)}; sum = sum + z * r; sumM = sumM + z * q; }
    V x = BR * dr; float y = BM * 1.1f * dm; through = {expf(-x.x - y), expf(-x.y - y), expf(-x.z - y)}; return (sum * BR * pr + sumM * (BM * pm * .5f)) * 10.f; };
  save("earth", W, out, [&](V d) {
    V c = sky(d, .3f) + sunAt(d, sun, .53f, 1.5f); float b = dot(o, d), TOPR = R + 80, k = b * b - dot(o, o) + TOPR * TOPR; if (b > 0 || k < 0) return c; float t0 = std::max(0.f, -b - sqrtf(k)), t1 = -b + sqrtf(k), t = hit(o, d, R); V see;
    if (t > 0) { V p = o + d * t, g = globe(p), n = unit(g), nn = unit(p); float lat = asinf(n.z) / DEG, lon = atan2f(n.y, n.x) / DEG; V a = ground(lon, lat); float sea = step(1.15f, 1.7f, a.z / std::max(.001f, a.x)) * step(.12f, .05f, a.x); a = a * (1 + .22f * fbm(g * (1 / 3.f), 4) * (1 - sea)); a = mix(a * 1.75f, rgb(0x061a33) * (1 + .15f * fbm(g * (1 / 60.f), 4)), sea * .75f);
      float l = std::max(0.f, dot(nn, sun)); float th, sh; cloud(g, th); V moved = globe(p + sun * (9.f / std::max(.15f, l))); cloud(moved, sh); V r = a * (l * 1.9f * (1 - .72f * sh) + .05f);
      V half = unit(sun - d); float nh = std::max(0.f, dot(nn, half)); float rough = .040f * (1 + .45f * fbm(g * (1 / 120.f), 5, .6f)); float glint = expf((nh * nh - 1) / (rough * nh * nh)) / (4 * rough); float fres = .02f + .98f * powf(1 - std::max(0.f, dot(half, d * -1)), 5); r = r + V{1, .93f, .82f} * (sea * glint * fres * .80f * (1 - .8f * sh));
      V up = globe(p + sun * 5.f); float rim; cloud(up, rim); r = mix(r, V{1, 1, 1} * (.16f + 1.08f * l * (1 - .45f * clamp(rim - .15f))), clamp(th)); V glow = air(o + d * t0, d, t - t0, sun, see); return r * see + glow; }
    V glow = air(o + d * t0, d, t1 - t0, sun, see); return c * see + glow; });
}

int main(int n, char **a) {
  string what = a[1], out = a[3]; NEAR = what.find("_voyager") != string::npos; if (NEAR) what = what.substr(0, what.find("_voyager")); int W = atoi(a[2]); makeStars();
  if (what == "jupiter") jupiter(W, out); if (what == "clouds") clouds(W, out); if (what == "night") night(W, out, false); if (what == "flashes") night(W, out, true); if (what == "shadow") shadow(W, out, false); if (what == "sunlight") shadow(W, out, true); if (what == "wisps") wisps(W, out); if (what == "saturn") saturn(W, out); if (what == "saturn_gap") saturnGap(W, out); if (what == "uranus") uranus(W, out); if (what == "neptune") neptune(W, out); if (what == "earth") earth(W, out, a[4]);
  if (what == "stars") save("stars", W, out, [](V d) { return sky(d); });
}
