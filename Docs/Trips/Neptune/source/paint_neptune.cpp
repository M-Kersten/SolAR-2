// Paints two of the places at Neptune, with the tools of the other planets:
//   paint_neptune gale|storm 8192 OUT/        everything around the player: OUT/NAME.ppm, and OUT/NAME_away.f32 (1024 x 512, metres)
//   paint_neptune storm_flash 8192 OUT/       the light of its four strikes: red = far away on the left, green = nearer on the right, blue = right behind the player, alpha = high above
//   paint_neptune front_gale|front_storm|front_storm_flash 8192 OUT/   only the heads of cloud beside the deck, with their edges (PAM)
// Add "quick" for a small picture with few steps.
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main

static bool QUICK = false;
static V rgbOf(int c) { return rgb(c); }
static const vector<Mound> MOUNDS_GALE{{-52, 6.8f, -2.6f, 1.25f}, {-78, 5.6f, -1.6f, 1.35f}, {-108, 6.2f, -.6f, 1.75f}, {-140, 6.0f, -.1f, 1.95f}, {-172, 6.4f, -.9f, 1.70f}, {154, 5.9f, -.4f, 1.85f}, {122, 5.7f, -1.2f, 1.55f}, {92, 6.6f, -1.9f, 1.40f}, {66, 7.4f, -2.9f, 1.15f}};
static const vector<Mound> MOUNDS_GIANT{{-60, 6.6f, -2.5f, 1.30f}, {-86, 5.4f, -1.5f, 1.35f}, {-116, 6.0f, -.5f, 1.80f}, {-148, 6.2f, .2f, 2.05f}, {178, 6.0f, -.6f, 1.80f}, {146, 5.6f, -.3f, 1.70f}, {112, 5.9f, -1.0f, 1.60f}, {80, 6.8f, -2.2f, 1.35f}};

struct Light { V at; float reach, power; };
/// What one of the two places looks like: where there is cloud, what color it has, and what the air does
struct Place {
  string name; const CloudField front; V sun; float roof, bottom, end; vector<Light> strikes;
  std::function<float(V, int)> canyon; std::function<V(V, float)> colour; std::function<V(float)> haze; std::function<V(V)> beyond; float air, dim; bool isNight;
};

static float ridged(V p, int n) { float s = 0, a = 1; for (int i = 0; i < n; i++) { s += a * (1 - fabsf(noise(p)) * 2); a *= .5f; p = {p.x * 2.07f + 3.1f, p.y * 2.07f + 9.3f, p.z * 2.07f + 5.7f}; } return s; }

// The gale: a canyon that the wind tore into the clouds, straight away from the player. Everything in it is drawn out along the wind
static Place gale() {
  Place g{"gale", besideDeck(MOUNDS_GALE, 27.3f), look(31, 50), 74, -150, 700, {}, {}, {}, {}, {}, .52f, 1.f, false};
  g.canyon = [](V p, int n) {
    // The wind blows to -Z. Shreds hang over, and lag behind where they are higher
    const V q{p.x, p.y, p.z + p.y * .55f};
    const float bend = 13 * sinf(p.z / 118 + .35f) * step(10, 120, fabsf(p.z)) + 5 * sinf(p.z / 47 + 2.1f) * step(20, 90, fabsf(p.z));
    const float half = 27 + 6 * sinf(p.z / 71 + 1.2f) + 9 * noise({q.x / 34, q.y / 17, q.z / 96}) + 20 * step(-10, -86, p.y) - 9 * step(14, 52, p.y);
    float f = fabsf(p.x - bend) - half;
    // Long ledges, one above the other, as smooth as only a wind can make them
    const float level = p.y + 6 * noise({p.x / 40, 7, p.z / 130});
    f += 6.5f * expf(-powf((level - 24) / 5, 2)) + 5.0f * expf(-powf((level + 9) / 4, 2)) + 6.5f * expf(-powf((level + 38) / 7, 2)) + 3.5f * expf(-powf((level - 44) / 4, 2));
    f = std::min(f, (46 + 13 * noise({p.x / 26, 5, p.z / 90}) - p.y) * .8f);
    if (f < -15) return f + 7;
    f += 5.0f * CloudField::heads({q.x / 12 + 4.7f, q.y / 8.5f, q.z / 40}, std::min(n, 4), .56f);
    if (n > 3) f += 2.0f * ridged({q.x / 4.2f, q.y / 2.6f, q.z / 24 + 3}, n - 2) - 1.1f;
    // Shreds that came loose, and fly along in the middle
    return f; };
  g.colour = [](V p, float f) {
    const float d = p.y + 11 * noise({p.x / 34 + 3, p.y / 12, p.z / 120}) + 5 * noise({p.x / 9, p.y / 5 + 3, p.z / 50});
    V c = mix(rgbOf(0x1c4a86), rgbOf(0x3f86c9), step(-52, -8, d)); c = mix(c, rgbOf(0x8ec3ea), step(-10, 18, d)); c = mix(c, rgbOf(0xf2f9ff), step(12, 40, d));
    c = mix(c, rgbOf(0x0b2348), .85f * step(-34, -74, d)); return c * (1 - .34f * clamp(.5f - f * .12f)); };
  g.haze = [](float y) { return mix(mix(V{.0006f, .0026f, .0085f}, V{.008f, .040f, .125f}, step(-116, -16, y)), mix(V{.105f, .285f, .520f}, V{.60f, .80f, .95f}, step(16, 78, y)), step(-44, 30, y)); };
  g.beyond = [g](V d) { const float up = d.y > 0 ? 1.f : 0.f, a = acosf(clamp(dot(d, g.sun), -1, 1)) / DEG; V c = g.haze(d.y > 0 ? 30 + 80 * d.y : -122) * mix(.46f, 1.f, step(-.2f, .9f, d.y));
    return c + V{.90f, .97f, 1.f} * (up * (.70f * expf(-a / 4) + .22f * expf(-a / 14))) + V{.03f, .04f, .05f} * (up * fbm({d.x * 9, d.y * 9, d.z * 2.4f}, 6, .6f)); };
  return g;
}

// The thunderstorm: a hollow in the clouds at night, as large as a church. Straight ahead stands one high, smooth wall, 34 m away. On that wall the giant appears
static Place storm() {
  Place g{"storm", besideDeck(MOUNDS_GIANT, 71.9f), look(-20, 70), 96, -120, 420, {{{-92, 10, -96}, 58, 1.7f}, {{84, 14, -61}, 44, 1.2f}, {{21, -16, 11}, 62, .74f}, {{26, 78, -8}, 66, 1.3f}}, {}, {}, {}, {}, .9f, 1.f, true};
  g.canyon = [](V p, int n) {
    const float r = sqrtf(p.x * p.x + p.z * p.z), a = atan2f(p.x, -p.z) / DEG; // 0 is straight ahead
    // How far the wall is on every side. Left and right of the smooth one are gaps where you look far away
    const float ahead = expf(-powf(a / 40, 4)), gapLeft = expf(-powf((a + 56) / 13, 2)), gapRight = expf(-powf((a - 54) / 11, 2));
    float wall = mix(60.f, 35.f, ahead) + 74 * gapLeft + 58 * gapRight + 9 * noise({p.x / 31, p.y / 25, p.z / 31}) * (1 - .72f * ahead);
    // It hangs over a bit, so it stands around you
    wall += 16 * step(-6, -70, p.y) - 5.0f * step(2, 40, p.y);
    float f = r - wall;
    f = std::min(f, (mix(40.f, 31.f, ahead) + 26 * (gapLeft + gapRight) + 13 * noise({p.x / 21, 9, p.z / 21}) - p.y) * .8f);
    if (f < -14) return f + 6;
    // Large round heads everywhere, but on the wall ahead only soft ones
    const float much = mix(6.4f, 2.5f, ahead * step(44, 18, p.y) * step(-46, -16, p.y));
    return f + much * CloudField::heads({p.x / 14 + 31.7f, p.y / 12, p.z / 14}, n, mix(.53f, .47f, ahead)); };
  g.colour = [](V p, float f) { const float d = p.y + 12 * noise({p.x / 30 + 7, p.y / 14, p.z / 30}); V c = mix(rgbOf(0x5e8fc4), rgbOf(0xa9cdea), step(-46, 6, d)); c = mix(c, rgbOf(0xeaf4fc), step(4, 46, d)); return c * (1 - .16f * clamp(.4f - f * .1f)); };
  g.haze = [](float y) { return mix(V{.0012f, .0030f, .0080f}, V{.0100f, .0200f, .0400f}, step(-90, 70, y)); };
  g.beyond = [g](V d) { return d.y > 0 ? sky(d, .55f) * step(.05f, .5f, d.y) + g.haze(80) * .5f : g.haze(-90) * .6f; };
  return g;
}

static void paint(const Place &g, int W, const string &out, bool flashes) {
  auto inside = [&](V p, int n) { return FRONT ? g.front.inside(p, n) : g.canyon(p, n); };
  auto between = [&](V p, V to, int steps, float first, int n, float most = 1e9f) { float tau = 0, s = first, at = 0; for (int j = 0; j < steps && at < most; j++) { const float v = inside(p + to * (at + s * .5f), j < 3 ? n : std::min(n, 3)); tau += clamp(v / (FRONT ? .5f : 2.2f)) * s; at += s; s *= 1.8f; } return tau; };
  auto thickAir = [&](float y) { return expf(-(y - 10) / 52); };
  const float RIM = g.isNight ? 50 : 46;
  auto trace = [&](V d, int size, V &c, float *light, float &left, float &depth) {
    const float pixel = 2 * PI / size, glow = .55f * phase(dot(d, g.sun), .60f) + .45f * phase(dot(d, g.sun), -.18f), END = FRONT ? 11.5f : g.end, seedOf = hash((int)(d.x * 9e4f), (int)(d.y * 9e4f), (int)(d.z * 9e4f)) % 1000 / 1000.f;
    float t = FRONT ? 2.4f : 7, sum = 0, weight = 0, beam = 0;
    for (int i = 0; i < 460 && t < END && left > .012f; i++) {
      const V p = d * t; if (!FRONT && (p.y > g.roof + 26 || p.y < g.bottom - 10)) break;
      const float wide = t * pixel; const int n = FRONT ? (wide > .035f ? 6 : 7) : wide > .5f ? 3 : wide > .22f ? 4 : wide > .09f ? 5 : wide > .04f ? 6 : 7; const float f = inside(p, n);
      const float jump = f <= 0 ? std::min(FRONT ? 3.f : 9.f, std::max(.05f + .004f * t, -f * (FRONT ? .42f : .48f))) : FRONT ? stepIn(t) : .22f + .010f * t;
      if (!FRONT) {
        const float much = g.air * thickAir(p.y) / 330 * jump;
        if (much > 1e-4f) { const float share = left * (1 - expf(-much)); V a = g.haze(p.y);
          if (flashes) { for (int s = 0; s < 4; s++) { const V e = g.strikes[s].at - p; const float r = g.strikes[s].reach; light[s] += share * g.strikes[s].power * (s == 2 ? .10f : .30f) * r * r / (dot(e, e) * 2.2f + r * r); } }
          else { if (!g.isNight && i % 3 == 0) beam = expf(-between(p + g.sun * (2 * seedOf), g.sun, 5, 2.4f, 3) * .5f) * expf(-std::max(0.f, RIM - p.y) / 62); c = c + (a * mix(.26f, .88f, step(-66, 12, p.y)) + V{.72f, .90f, 1.f} * (g.isNight ? 0.f : .22f * beam * glow * step(-52, 26, p.y))) * share; }
          left *= expf(-much); } }
      if (f <= 0) { t += jump; continue; }
      const float k = FRONT ? clamp(f / .16f) : clamp(f / (.9f + .012f * t)), a = 1 - expf(-k * (FRONT ? 9.f : 1.5f) * jump), share = left * a, hollow = FRONT ? crease(g.front, p) : 1.f, open = expf(-std::max(0.f, f) * (FRONT ? .55f : .16f)) * hollow;
      if (flashes) for (int s = 0; s < 4; s++) { const Light &l = g.strikes[s]; const V e = l.at - p; const float away = len(e), q = l.power * l.reach * l.reach / (away * away + l.reach * l.reach); if (q < .012f) continue; const float tau = between(p, e * (1 / away), 5, FRONT ? .3f : 1.6f, 4, away) * (FRONT ? 1.f : .30f); light[s] += share * q * (FRONT ? .45f : 1.f) * (.62f * expf(-tau * .9f) + .22f * expf(-tau * .22f)); }
      else if (g.isNight) { const float up = step(-60, 60, p.y); c = c + g.colour(p, f) * (V{.026f, .046f, .082f} * ((FRONT ? 1.2f : .22f + 1.5f * expf(-between(p, {-.25f, .92f, .30f}, 4, 1.1f, std::min(5, n)) * .40f)) * open * (.16f + .84f * up))) * share; }
      else { const float tau = between(p, g.sun, 6, FRONT ? .06f : .9f, FRONT ? 6 : std::min(5, n)) * (FRONT ? 3.4f : .42f), down = expf(-std::max(0.f, RIM - p.y) / 66), up = step(-70, 74, p.y), folds = FRONT ? .10f + .95f * hollow * hollow : 1.f;
        V l = V{.92f, .97f, 1.f} * ((FRONT ? 1.45f : 1.90f) * down * folds * glow * (.62f * expf(-tau * 1.1f) + .28f * expf(-tau * .30f) + .07f * expf(-tau * .06f)));
        const float above = FRONT ? 1.f : .30f + 1.15f * expf(-between(p, {.18f, .98f, 0}, 4, 1.1f, std::min(5, n)) * .34f);
        l = l + V{.17f, .30f, .47f} * (above * open * (.05f + .95f * up * up)) + V{.010f, .034f, .090f} * (open * (.75f - .4f * up)); c = c + l * g.colour(p, f) * share; }
      sum += t * share; weight += share; left *= 1 - a; t += jump; }
    depth = weight > .02f ? sum / weight : 0; };
  const int H = W / 2; const string name = out + g.name; auto ray = [&](float x, float y) { const float u = (x / W - .5f) * 2 * PI, v = (.5f - y / H) * PI; return V{sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}; };
  if (flashes) { vector<uint8_t> img((size_t)W * H * 4); rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float l[4] = {}, left = 1, depth; trace(ray(x + .5f, y + .5f), W, c, l, left, depth); const float e = FRONT ? std::max(1 - left, 1e-3f) : 1; for (int s = 0; s < 4; s++) img[((size_t)y * W + x) * 4 + s] = 255 * sqrtf(clamp(l[s] / e)) + .5f; } }); savePam(name + (FRONT ? "_front" : "") + "_flash.pam", W, H, img); return; }
  if (FRONT) { vector<uint8_t> img((size_t)W * H * 4); vector<float> far(1024 * 512);
    rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float a = 0, z = 0, w = 0; for (int s = 0; s < 4; s++) { float left = 1, depth = 0, none[4]; trace(ray(x + (s % 2 + .5f) / 2, y + (s / 2 + .5f) / 2), W * 2, c, none, left, depth); a += 1 - left; z += depth * (1 - left); w += 1 - left; }
        a *= .25f; if (a > .985f) a = 1; const float e = std::max(a, 1e-3f); c = film(c * (.25f / e)); const float grain = ((hash(x, y, 3) & 255) / 255.f - .5f) / 255; uint8_t *p = &img[((size_t)y * W + x) * 4]; p[0] = code(c.x + grain * c.x); p[1] = code(c.y + grain * c.y); p[2] = code(c.z + grain * c.z); p[3] = 255 * a + .5f; const int k = std::max(1, W / 1024); if (x % k == 0 && y % k == 0) far[(size_t)(y / k) * 1024 + x / k] = a > .05f ? z / w : 0; } });
    savePam(name + "_front.pam", W, H, img); saveDepth(name + "_front_away.f32", far); return; }
  { vector<float> far(1024 * 512); rows(512, [&](int y) { for (int x = 0; x < 1024; x++) { const float u = ((x + .5f) / 1024 - .5f) * 2 * PI, v = (.5f - (y + .5f) / 512) * PI; V c; float left = 1, depth, none[4]; trace({sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}, 2048, c, none, left, depth); far[(size_t)y * 1024 + x] = depth; } }); saveDepth(name + "_away.f32", far); }
  save(g.name, W, out, [&](V d) { V c; float left = 1, depth, none[4]; trace(d, W, c, none, left, depth); return c + g.beyond(d) * left; }, W > 5000 || QUICK ? 1 : 2);
}

int main(int n, char **a) {
  if (n < 4) { puts("paint_neptune gale|storm|storm_flash|front_gale|front_storm|front_storm_flash WIDTH OUT/"); return 1; }
  string what = a[1]; const int W = atoi(a[2]); const string out = a[3]; QUICK = n > 4; makeStars();
  if (what.rfind("front_", 0) == 0) { FRONT = true; what = what.substr(6); }
  const bool flashes = what.size() > 6 && what.substr(what.size() - 6) == "_flash"; if (flashes) what = what.substr(0, what.size() - 6);
  paint(what == "gale" ? gale() : storm(), W, out, flashes); return 0;
}
