// Paints the sea of clouds above the pole of Uranus, once for light from five sides. The game mixes those, so the Sun can go all the way over.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 paint_long_day.cpp -o out/paint_long_day && ./out/paint_long_day 8192 out/
// Writes the lower part of what is around the eye, from 12 degrees above the horizon to straight down (see rowOf):
//   LongDay_A.rgba = light from ahead (4 degrees high), from ahead (42 degrees), from above, and where there are clouds
//   LongDay_B.rgba = light from behind (42 degrees), from behind (4 degrees), from the whole sky, and how clear the air is
//   LongDay_far.f32 = how far the clouds are, 512 x 128. Every light is the square of what is in the picture.
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
static const float TOP = 12 * DEG, SUN_YAW = 10;                       // The Sun comes up a little to the right of straight ahead
static const float DEEP = -58;                                          // Everything below this is thick
// More of the picture for what is near the horizon: v = 0 at the top, .125 at the horizon, 1 straight down
static float pitchOf(float v) { if (v < .125f) return TOP * (1 - v / .125f); float s = (v - .125f) / .875f; return -(PI / 2) * (.42f * s + .58f * s * s); }
static const V LIGHTS[6] = {look(SUN_YAW, 4), look(SUN_YAW, 42), look(SUN_YAW, 86), look(SUN_YAW + 180, 42), look(SUN_YAW + 180, 4), {0, 1, 0}};

static float puffs(V p, int n, float gain, float wide) { // Round heaps with sharp creases between them
  float s = 0, a = 1, t = 0; for (int i = 0; i < n; i++) { float keep = 1 - step(.22f, .6f, wide); if (keep <= 0) { s += a * .36f; t += a; a *= gain; continue; } s += a * mix(.36f, sqrtf(noise(p) * noise(p) + .004f) * 1.5f, keep); t += a; a *= gain; wide *= 2.07f; p = {p.x * 2.07f + 11.3f, p.y * 2.07f + 4.1f, p.z * 2.07f + 7.9f}; } return s / t; }
/// How high the clouds are here, without the small heaps. Low around the deck, with towers further away
static float heightAt(float x, float z) {
  float r = sqrtf(x * x + z * z), far = step(70, 1100, r); float wide = mix(62, 420, far);
  V q{x / wide, 0, z / wide}; float bend = noise(q * .7f + V{4, 1, 9}); q = q + V{bend * .6f, 0, noise(q * .8f + V{1, 7, 3}) * .6f};
  float heaps = puffs(q, 4, .50f, 0), big = mix(150, 900, far), field = .5f + .5f * noise({x / big + 3.7f, 5, z / big - 1.2f}) + .22f * noise({x / big * 2.3f + 1.7f, 2, z / big * 2.3f});
  // Towers with a round top, and between them valleys where the light doesn't come
  float tower = powf(step(.46f, .92f, field), .8f), valley = step(.44f, .12f, field); float high = mix(26, 150, far), low = mix(20, 60, far);
  float h = -19 + 19 * heaps * mix(1, 3.2f, far) + high * tower * (.62f + .62f * heaps) - low * valley * (1.15f - heaps);
  // Next to the deck there is a hole, so the player looks down into the depth
  float hole = expf(-powf(len({x + 5, 0, z + 14}) / 19, 2)); return h - 24 * hole - 9 * expf(-r * r / 130);
}
struct Map { int n; float side; vector<float> d; float at(float x, float z) const { float u = (x / side + .5f) * n, v = (z / side + .5f) * n; int i = (int)floorf(u), j = (int)floorf(v); if (i < 0 || j < 0 || i >= n - 1 || j >= n - 1) return 1e9f; float a = u - i, b = v - j; const float *p = &d[(size_t)j * n + i]; return (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[n] * (1 - a) + p[n + 1] * a) * b; } };
static Map CLOSE, WIDE;
static float topAt(float x, float z) { float h = CLOSE.at(x, z); if (h > 1e8f) h = WIDE.at(x, z); return h > 1e8f ? heightAt(x, z) : h; }
/// How deep this place is inside a cloud, in metres. Less than 0 = in the open air. WIDE = the size of what is too small to see
static float inside(V p, float wide, int n) {
  float h = topAt(p.x, p.z), d = h - p.y; if (d < -22) return d + 8; float r = sqrtf(p.x * p.x + p.z * p.z), big = mix(1, 4.2f, step(70, 900, r));
  V q = p * (1 / (13 * big)); q.y *= 1.15f; float bend = noise(q * .6f); q = q + V{bend, noise(q * .7f + V{5, 5, 5}), bend} * .35f; return d + (puffs(q, n, .58f, wide / (13 * big)) - .38f) * 15.5f * big; }
static float thick(float d, float soft) { return clamp(d / soft) ; }

struct Seen { float light[6] = {}; float cover = 0, far = 0; };
static Seen look_at(V d, float pixel, float shake) {
  Seen s; float through = 1, t = 1.5f, weight = 0; const float FAR = 7000; float bow = 0;
  for (int i = 0; i < 420 && t < FAR && through > .012f; i++) {
    V p = d * t; bow = t * t / (2 * 4.2e5f); p.y += bow; if (p.y > 210 && d.y > 0) break; float wide = t * pixel; int n = 6; float in = inside(p, wide, n);
    if (in <= 0) { t += std::max(std::max(.10f, t * pixel * 1.5f), -in * .42f) * (i ? 1 : .3f + shake); continue; }
    float soft = std::max(2.4f, wide * 3), sigma = .95f * thick(in, soft) / std::max(1.f, t / 160), dt = std::max(.32f, t * .0065f) * (.7f + .6f * shake), part = 1 - expf(-sigma * dt);
    if (part > .004f) {
      float w = through * part;
      for (int k = 0; k < 6; k++) {
        const V L = LIGHTS[k]; float deep = 0, a = .8f * std::max(1.f, t / 130), at = a * (.4f + .6f * shake); int steps = k == 0 || k == 4 ? 9 : 6;
        for (int j = 0; j < steps; j++) { V q = p + L * at; if (q.y > 210) break; float g = inside(q, std::max(wide, a * .5f), 3); deep += .95f * thick(g, 3.2f + a * .3f) / std::max(1.f, t / 160) * a; a *= 1.62f; at += a; if (deep > 34) break; }
        float along = dot(d, L), light = 0;
        if (k == 5) light = .62f * expf(-deep * .13f) + .38f * expf(-deep * .035f);
        else { float b = 1, dim = 1, g = .72f; for (int o = 0; o < 4; o++) { float hg = (1 - g * g) / powf(1 + g * g - 2 * g * along, 1.5f), back = (1 - .16f) / powf(1.16f + .8f * along, 1.5f); light += b * expf(-deep * dim * .62f) * mix(back, hg, .62f); b *= .62f; dim *= .32f; g *= .48f; } light *= .44f; }
        s.light[k] += w * light;
      }
      s.far += w * t; weight += w;
    }
    through *= 1 - part; t += dt;
  }
  s.cover = 1 - through; if (s.cover > .97f) { float k = 1 / s.cover; for (float &l : s.light) l *= k; s.cover = 1; } s.far = weight > 0 ? s.far / weight : FAR; return s;
}
int main(int n, char **a) {
  const int W = atoi(a[1]), H = W / 4; const string out = a[2]; const int NEAR = 2400;
  auto fill = [](Map &m, int size, float side) { m.n = size; m.side = side; m.d.resize((size_t)size * size); rows(size, [&](int j) { for (int i = 0; i < size; i++) m.d[(size_t)j * size + i] = heightAt(((i) / (float)size - .5f) * side, ((j) / (float)size - .5f) * side); }); };
  fill(CLOSE, NEAR, 1200); fill(WIDE, 2400, 15000);
  vector<uint8_t> A((size_t)W * H * 4), B((size_t)W * H * 4); const int FW = 512, FH = 128; vector<float> far(FW * FH, 0), many(FW * FH, 0); vector<vector<float>> farRow(H), manyRow(H); float most[6] = {}; std::atomic<int> done{0};
  rows(H, [&](int y) { farRow[y].assign(FW, 0); manyRow[y].assign(FW, 0); float peak[6] = {};
    for (int x = 0; x < W; x++) { const int SS = W > 3000 ? 1 : 1; float shake = (hash(x, y, 5) & 0xffff) / 65536.f; float yaw = ((x + .5f) / W - .5f) * 2 * PI, pitch = pitchOf((y + .5f) / H); (void)SS;
      V d{sinf(yaw) * cosf(pitch), sinf(pitch), -cosf(yaw) * cosf(pitch)}; Seen s = look_at(d, 2 * PI / W, shake);
      auto put = [&](float v) { return (uint8_t)(255 * sqrtf(clamp(v / 1.35f)) + .5f); }; for (int k = 0; k < 6; k++) peak[k] = std::max(peak[k], s.light[k]);
      uint8_t *p = &A[((size_t)y * W + x) * 4], *q = &B[((size_t)y * W + x) * 4]; p[0] = put(s.light[0]); p[1] = put(s.light[1]); p[2] = put(s.light[2]); p[3] = 255 * s.cover + .5f; q[0] = put(s.light[3]); q[1] = put(s.light[4]); q[2] = put(s.light[5]);
      q[3] = 255 * expf(-powf(s.far / 2600, 1.2f)) + .5f; if (s.cover > .2f) { farRow[y][x * FW / W] += 1 / s.far; manyRow[y][x * FW / W] += 1; } }
    static std::mutex m; std::lock_guard<std::mutex> lock(m); for (int k = 0; k < 6; k++) most[k] = std::max(most[k], peak[k]); done++; if (done % (H / 8) == 0) { printf("%d%% ", done * 100 / H); fflush(stdout); } });
  for (int y = 0; y < H; y++) for (int x = 0; x < FW; x++) { far[(y * FH / H) * FW + x] += farRow[y][x]; many[(y * FH / H) * FW + x] += manyRow[y][x]; } for (int i = 0; i < FW * FH; i++) far[i] = many[i] > 0 ? many[i] / far[i] : 0;
  auto write = [&](const string &name, const void *d, size_t size) { FILE *f = fopen((out + name).c_str(), "wb"); fwrite(d, 1, size, f); fclose(f); }; write("LongDay_A.rgba", A.data(), A.size()); write("LongDay_B.rgba", B.data(), B.size()); write("LongDay_far.f32", far.data(), far.size() * 4);
  printf("\nbrightest: "); for (float v : most) printf("%.2f ", v); printf("\n");
}
