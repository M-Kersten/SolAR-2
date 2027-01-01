// Paints Miranda, the patchwork moon of Uranus, as a round picture with alpha.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 moon.cpp -o out/moon && ./out/moon 1024 out/moon.rgba
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
// Craters: the depth at a point of the ball. Every size has its own cells
static float craters(V p, float size, float often, int seed) {
  V q = p * (1 / size); int x = floorf(q.x), y = floorf(q.y), z = floorf(q.z); float h = 0;
  for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { uint32_t s = hash(x + i, y + j, z + k + seed * 71); auto r = [&](int n) { return (hash(s & 0xffff, s >> 16, n) & 0xffff) / 65536.f; }; if (r(1) > often) continue;
    V m = V{x + i + .2f + .6f * r(2), y + j + .2f + .6f * r(3), z + k + .2f + .6f * r(4)}; if (fabsf(len(m * size) - 1) > .55f * size) continue; V on = unit(m * size) * (1 / size); float w = .16f + .30f * r(5) * r(5) * 1.6f, d = len(q - on) / w; if (d > 1.7f) continue;
    float bowl = d < 1 ? (d * d - 1) * .55f : 0, rim = .30f * expf(-powf((d - 1) / .20f, 2)); h += (bowl + rim) * w * size; }
  return h;
}
struct Patch { V at; float turn, wide, high, square; int kind; };
// Three patches with ridges, as if they come from somewhere else. Real names: Inverness, Arden and Elsinore
static const vector<Patch> PATCHES{{unit(V{.02f, -.06f, 1}), 24, .40f, .34f, 5.f, 0}, {unit(V{-.86f, .16f, .58f}), 12, .62f, .74f, 2.6f, 1}, {unit(V{.72f, .50f, .55f}), -28, .50f, .42f, 2.8f, 2}};
// How deep inside a patch this is: 1 = its middle, 0 = its edge
static float inside(const Patch &p, V n, float &a, float &b) { V r = unit(cross({0, 1, 0}, p.at)), u = cross(p.at, r); float c = cosf(p.turn * DEG), s = sinf(p.turn * DEG), x = dot(n, r), y = dot(n, u); a = (x * c + y * s) / p.wide; b = (-x * s + y * c) / p.high; if (dot(n, p.at) < .1f) return -1; float wob = .05f * noise(n * 5.f) + .02f * noise(n * 13.f); return 1 - powf(powf(fabsf(a), p.square) + powf(fabsf(b), p.square), 1 / p.square) + wob; }
static void surface(V n, float &h, V &tint) {
  V w = n + V{noise(n * 3.f), noise(n * 3.f + V{9, 2, 4}), noise(n * 3.f + V{3, 8, 1})} * .035f; h = .020f * fbm(n * 2.6f, 5) + .007f * fbm(n * 11.f, 5, .55f); float old = 1; tint = mix(rgb(0xcfc9bd), rgb(0xa6a3a2), clamp(.5f + 1.1f * fbm(n * 2.1f + V{4, 4, 4}, 4)));
  for (auto &p : PATCHES) { float a, b, in = inside(p, w, a, b); if (in < -.12f) continue; float edge = step(-.012f, .012f, in), cliff = -.030f * expf(-powf((in + .015f) / .022f, 2)); float k = 0; V t;
    if (p.kind == 0) { // The chevron: ridges with a corner in them, and one bright tick
      float bent = fabsf(a + .25f) * .85f + b * .9f; k = sinf(bent * 26 + 1.6f * noise(w * 7.f)); float tick = step(.20f, .10f, fabsf(bent + .12f)) * step(.15f, .35f, in); t = mix(rgb(0x7f8694), rgb(0xfbf6e8), clamp(.34f + .30f * k + .75f * tick)); h += edge * (.007f * k - .010f); }
    else if (p.kind == 1) { float round = in * 24 + 1.2f * noise(w * 6.f); k = sinf(round); float band = step(.10f, .22f, in) * (1 - step(.34f, .46f, in)); t = mix(mix(rgb(0xc7a991), rgb(0x85655c), band), rgb(0xf3dfc2), clamp(.22f + .34f * k)); h += edge * (.008f * k - .008f + .012f * step(.3f, .7f, in)); }
    else { float round = in * 28 + 1.6f * noise(w * 8.f); k = sinf(round); t = mix(rgb(0x8d9fb4), rgb(0xe9f0f4), clamp(.42f + .36f * k)); h += edge * (.007f * k + .006f); }
    tint = mix(tint, t, edge); tint = tint * (1 - .45f * expf(-powf((in + .008f) / .016f, 2))); h += cliff * (.6f + .4f * noise(w * 9.f)); old = std::min(old, 1 - .82f * edge); }
  h += old * (craters(n, .46f, .75f, 1) * .75f + craters(n, .21f, .62f, 2) * .85f + craters(n, .095f, .42f, 3)) + (.12f + .6f * old) * craters(n, .050f, .30f, 4);
  // The real one is grey. A little colour shows that the patches do not belong together
  float grey = tint.x * .3f + tint.y * .59f + tint.z * .11f; tint = mix(V{grey, grey * .985f, grey * .965f}, tint, .62f);
  // Long cracks run right through everything
  for (int i = 0; i < 3; i++) { static const V S[] = {unit(V{.55f, .80f, -.10f}), unit(V{-.20f, .92f, .36f}), unit(V{.80f, -.55f, .20f})}; float away = dot(w, S[i]) - (i == 0 ? .06f : i == 1 ? .30f : -.36f); h -= .016f * expf(-powf(away / .011f, 2)) * step(-.2f, .3f, noise(n * 1.7f + V{(float)i, 0, 0}) + .15f); }
}
int main(int c, char **a) {
  int W = atoi(a[1]); const V sun = unit({-.52f, .40f, .80f}); vector<uint8_t> img(W * W * 4); const float R = .97f;
  rows(W, [&](int y) { for (int x = 0; x < W; x++) { V sum; float cover = 0; for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { float u = ((x + (i + .5f) / 3) / W * 2 - 1) / R, v = (1 - (y + (j + .5f) / 3) / W * 2) / R, q = u * u + v * v; if (q >= 1) continue; V n{u, v, sqrtf(1 - q)}; cover += 1;
        V r = unit(cross({0, 1, 0}, n)), up = cross(n, r); const float e = .0035f; float h, hr, hu; V t, no; surface(n, h, t); surface(unit(n + r * e), hr, no); surface(unit(n + up * e), hu, no); V m = unit(n - r * ((hr - h) / e * .95f) - up * ((hu - h) / e * .95f));
        float l = std::max(0.f, dot(m, sun)), day = step(-.12f, .30f, dot(n, sun)); float lit = powf(l, .9f) * day * 1.16f + .05f * (.6f + .4f * m.y); sum = sum + t * V{1.02f, 1, .97f} * lit * (1 + .10f * noise(n * 40.f)); }
      if (cover > 0) sum = sum * (1 / cover); sum = film(sum); uint8_t *p = &img[(y * W + x) * 4]; p[0] = code(sum.x); p[1] = code(sum.y); p[2] = code(sum.z); p[3] = 255 * cover / 9; } });
  FILE *o = fopen(a[2], "wb"); fwrite(img.data(), 1, img.size(), o); fclose(o);
}
