// Broken ice that goes on without a seam, for the mountains that the player draws.   ./bin/paint_ice 1024 out/
//   Ice_rock.ppm  red and green = which way it leans (128 is flat), blue = how white it is: frost or bare ice.   Ice_high.pgm = how far it sticks out
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
static float chance(int i, int j, int k) { return (hash(i * 31 + 7, j * 17 + 3, k) & 0xffffff) / 16777215.f; }
static int wrap(int a, int n) { return ((a % n) + n) % n; }
/// Smooth hills that begin again after N
static float hills(float x, float y, int n, int seed) { int i = (int)floorf(x), j = (int)floorf(y); float a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); auto c = [&](int p, int q) { return chance(wrap(p, n), wrap(q, n), seed) * 2 - 1; }; return mix(mix(c(i, j), c(i + 1, j), a), mix(c(i, j + 1), c(i + 1, j + 1), a), b); }
static float facets(float x, float y, int n, int m, int seed, float &crack, float &tone) {
  int i = (int)floorf(x), j = (int)floorf(y); float f1 = 9, f2 = 9, h = 0; for (int b = j - 1; b <= j + 1; b++) for (int a = i - 1; a <= i + 1; a++) { int p = wrap(a, n), q = wrap(b, m);
    float dx = a + .08f + .84f * chance(p, q, seed) - x, dy = b + .08f + .84f * chance(p, q, seed + 1) - y, c = (chance(p, q, seed + 6) - .5f) * .5f, ax = fabsf(dx + dy * c), ay = fabsf(dy - dx * c), d = .5f * std::max(ax, ay) + .5f * sqrtf(dx * dx + dy * dy);
    if (d < f1) { f2 = f1; f1 = d; h = chance(p, q, seed + 2) - .5f - (dx * (chance(p, q, seed + 3) - .5f) + dy * (chance(p, q, seed + 4) - .62f)) * 2.0f; tone = chance(p, q, seed + 5) - .5f; } else if (d < f2) f2 = d; }
  crack = 1 - step(.01f, .07f, f2 - f1); return h; }
/// Sharp edges between smooth sides, which begins again after N
static float edges(float x, float y, int n, int seed) { float v = 1 - fabsf(hills(x, y, n, seed)) * 1.7f; v = std::max(0.f, v); return v * v; }
int main(int argc, char **argv) {
  const int W = atoi(argv[1]); const string out = argv[2]; vector<float> high((size_t)W * W), white(high.size());
  rows(W, [&](int y) { for (int x = 0; x < W; x++) { float u = (x + .5f) / W, v = (y + .5f) / W, h = 0, t = 0; float bx = .030f * hills(u * 4, v * 4, 4, 40) + .010f * hills(u * 11, v * 11, 11, 41), by = .030f * hills(u * 4, v * 4, 4, 42) + .010f * hills(u * 11, v * 11, 11, 43);
    // Edges that mostly run down, because that is how ice breaks and slides
    float a = .021f, w = 1; for (int k = 0, n = 10; k < 5; k++, n = n * 2 + 1) { float e; int m = n * 5 / 8 + 1; e = edges(fmodf((u + bx + 1) * n, (float)n), (v + by) * m, n, 60 + k) * .5f + .5f * edges((u + bx) * n, (v + by) * n, n, 70 + k); h += a * e * w; w = clamp(.35f + e * 1.1f); a *= .47f; }
    // Flat faces, each of them leaning its own way
    float c, tone; h += .022f * facets((u + bx * .6f) * 11, (v + by * .6f) * 7, 11, 7, 20, c, tone); t += .50f * tone; h += .0085f * facets((u + bx * .6f) * 27, (v + by * .6f) * 19, 27, 19, 30, c, tone); t += .30f * tone; h += .0011f * hills(u * 130, v * 130, 130, 45) + .0005f * hills(u * 270, v * 270, 270, 48);
    size_t at = (size_t)y * W + x; high[at] = h; white[at] = t + .32f * hills(u * 3, v * 3, 3, 46) + .35f * hills(u * 9, v * 9, 9, 47); } });
  // Frost stays where it is hollow
  { const int far = W / 90; vector<float> soft(high.size()), other(high); for (int pass = 0; pass < 2; pass++) { rows(W, [&](int y) { for (int x = 0; x < W; x++) { float s = 0; for (int k = -far; k <= far; k++) s += other[(size_t)y * W + wrap(x + k, W)]; soft[(size_t)y * W + x] = s / (2 * far + 1); } }); rows(W, [&](int y) { for (int x = 0; x < W; x++) { float s = 0; for (int k = -far; k <= far; k++) s += soft[(size_t)wrap(y + k, W) * W + x]; other[(size_t)y * W + x] = s / (2 * far + 1); } }); }
    for (size_t i = 0; i < high.size(); i++) white[i] += clamp((other[i] - high[i]) * 75, -.7f, .7f); }
  FILE *f = fopen((out + "Ice_rock.ppm").c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", W, W); vector<uint8_t> img((size_t)W * W * 3); rows(W, [&](int y) { for (int x = 0; x < W; x++) { auto at = [&](int a, int b) { return high[(size_t)wrap(b, W) * W + wrap(a, W)]; }; float hx = (at(x + 1, y) - at(x - 1, y)) * W / 2, hy = (at(x, y + 1) - at(x, y - 1)) * W / 2; V n = unit({-hx, hy, 1}); size_t i = (size_t)y * W + x; img[i * 3] = 255 * clamp(.5f + .5f * n.x); img[i * 3 + 1] = 255 * clamp(.5f + .5f * n.y); img[i * 3 + 2] = 255 * clamp(.5f + .75f * white[i]); } }); fwrite(img.data(), 1, img.size(), f); fclose(f); printf("ice\n"); }
