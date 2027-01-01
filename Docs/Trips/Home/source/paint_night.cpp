// Paints the night over the meadow for the way home, and the stars in it.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 paint_night.cpp -o out/paint_night && ./out/paint_night 4096 out/
// Writes night.ppm (the glow of the sky only) and stars.csv (yaw, pitch, brightness, how warm the color is). Then run compose.py.
#define main paint_space_main
#include "../../../Planets/source/paint_space.cpp"
#undef main

// The Milky Way goes up on the left, high over the head of a player who looks ahead, and down on the right
static const V HERE = look(-72, 9), HIGH = look(16, 57), POLE = unit(cross(HERE, HIGH)), CENTER = look(-34, 40);

static float ridge(V p, int n) { float s = 0, a = 1, t = 0; for (int i = 0; i < n; i++) { s += a * (1 - 2.2f * fabsf(noise(p))); t += a; a *= .55f; p = {p.x * 2.1f + 3.1f, p.y * 2.1f + 8.7f, p.z * 2.1f + 1.3f}; } return s / t; }

/// How many stars there are too small to see one by one: the Milky Way is made of those
static float crowd(V d) { float band = dot(d, POLE); return expf(-band * band * 60) * (.35f + .65f * powf(std::max(0.f, dot(d, CENTER)), 3)); }

static V night(V d) {
  float up = asinf(clamp(d.y, -1, 1)) / DEG, low = expf(-std::max(up, 0.f) / 13);
  V c = mix(V{.0021f, .0040f, .0118f}, V{.0046f, .0098f, .0230f}, expf(-std::max(up, 0.f) / 34));
  // Airglow over the hills, and what is left of the evening
  float west = expf(-powf((atan2f(d.x, -d.z) / DEG + 28) / 46, 2)); c = c + V{.0030f, .0085f, .0088f} * (low * .9f) + V{.0125f, .0058f, .0072f} * (expf(-std::max(up, 0.f) / 7) * west);

  // The Milky Way: a wide haze, clouds of stars in it, and dust in front of those
  V w = d + V{fbm(d * 2.1f, 5), fbm(d * 2.1f + V{9, 2, 4}, 5), fbm(d * 2.1f + V{3, 7, 1}, 5)} * .11f; float band = dot(w, POLE), near = std::max(0.f, dot(d, CENTER)), core = powf(near, 5);
  float wide = expf(-band * band * 21), body = expf(-band * band * (74 - 34 * core)); float clouds = clamp(.55f + 1.25f * fbm(w * 5.2f, 7, .58f)); float fine = clamp(.6f + 1.1f * fbm(w * 17, 5, .6f));
  float lane = ridge(w * 3.4f + V{2, 5, 8}, 6), dust = step(.10f, .62f, lane + .30f * expf(-band * band * 420)) * expf(-band * band * 95);
  V warm = mix(V{.58f, .72f, 1.0f}, V{1.0f, .81f, .76f}, clamp(core * 1.25f)); c = c + V{.0110f, .0135f, .0235f} * (wide * (.45f + .55f * clouds)) + warm * (.125f * body * (.14f + .86f * clouds) * (.45f + .55f * fine) * (.42f + 1.25f * core) * (1 - .90f * dust));
  // Three clouds of glowing gas, small and far apart
  struct Gas { V at; float size; V color; }; static const Gas GAS[] = {{look(-47, 31), 2.6f, {.046f, .011f, .022f}}, {look(-8, 53), 1.9f, {.036f, .009f, .020f}}, {look(52, 41), 2.2f, {.010f, .022f, .034f}}};
  for (auto &g : GAS) { V e = (w - g.at) * (1 / (g.size * DEG)); float q = dot(e, e); if (q < 14) c = c + g.color * (expf(-q * .55f) * clamp(.35f + 1.3f * fbm(w * 26, 5, .6f))); }
  return c;
}

int main(int argc, char **argv) {
  int W = atoi(argv[1]), H = W / 2; string out = argv[2]; vector<uint8_t> px((size_t)W * H * 3); auto code = [](float x) { x = clamp(x); return x <= .0031308f ? x * 12.92f : 1.055f * powf(x, 1 / 2.4f) - .055f; };
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c{}; for (int k = 0; k < 4; k++) { float yaw = ((x + .25f + .5f * (k & 1)) / W - .5f) * 360, pitch = (.5f - (y + .25f + .5f * (k >> 1)) / H) * 180; c = c + night(look(yaw, pitch)) * .25f; }
    { float pitch = (.5f - (y + .5f) / H) * 180; V d = look(((x + .5f) / W - .5f) * 360, pitch); auto q = [&](int k) { return (hash(x, y, k) & 0xffffff) / 16777216.f; }; if (pitch > 2 && q(31) < .17f * crowd(d) * d.y / std::max(.15f, d.y) * cosf(pitch * DEG)) { float b = .035f + .20f * powf(q(32), 5), w = q(33); c = c + (V{.75f, .86f, 1} * (1 - w) + V{1, .84f, .64f} * w) * b; } }
    uint32_t h = hash(x, y, 5); float a[3] = {c.x, c.y, c.z}; for (int k = 0; k < 3; k++) { h = h * 1664525u + 1013904223u; px[((size_t)y * W + x) * 3 + k] = (uint8_t)clamp(code(a[k]) * 255 + (h >> 24) / 255.f, 0, 255); } } });
  FILE *f = fopen((out + "night.ppm").c_str(), "wb"); fprintf(f, "P6 %d %d 255\n", W, H); fwrite(px.data(), 1, px.size(), f); fclose(f);

  auto r = [](int i, int k) { return (hash(i, k, 23) & 0xffffff) / 16777216.f; }; f = fopen((out + "stars.csv").c_str(), "w"); int n = 0;
  for (int i = 0; i < 40000 && n < 2600; i++) {
    float z = r(i, 1), a = r(i, 2) * 2 * PI, q = sqrtf(1 - z * z); V d = {q * cosf(a), z, q * sinf(a)}; float yaw = atan2f(d.x, -d.z) / DEG, pitch = asinf(d.y) / DEG; if (pitch < 2.5f || fabsf(yaw) > 118 && pitch < 40) continue;
    float band = dot(d, POLE), m = r(i, 3); if (r(i, 4) > .30f + .70f * expf(-band * band * 16)) continue; float bright = std::min(1.f, .075f * powf(m + 3e-3f, -.46f)); fprintf(f, "%.3f,%.3f,%.4f,%.3f\n", yaw, pitch, bright, r(i, 5) * r(i, 5) * .95f); n++;
  }
  fclose(f); printf("%d stars\n", n);
}
