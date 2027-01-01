// Paints everything for the game at Uranus, except the moon: the sky behind the planet, the light in its rings, and the poster.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 paint_uranus.cpp -o out/paint_uranus && ./out/paint_uranus sky 8192 out/
// The first word is what it paints: sky (all around the eye), rings (2048 x 512, with alpha), poster or empty (1440 x 1560).
// to_pictures.py makes the pictures of the game from these.
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main

// --- Where everything is. The size of Uranus is 1 -------------------------------------------------------------------------
static const float KM = 1 / 25559.f, FAR_AWAY = 3.3f; static const V MIDDLE = look(-10, 14) * FAR_AWAY;
// The planet lies on its side, and in 1986 its pole pointed almost at the Sun. That is right behind it now
static V poleOf() { V c = unit(MIDDLE), right = unit(cross(c, {0, 1, 0})), up = cross(right, c); return unit(c + right * .17f - up * .155f); }

// --- The rings ------------------------------------------------------------------------------------------------------------
const float FIRST = 28000, LAST = 62000, BRIGHTEST = 1.6f; // The picture goes from FIRST to LAST, in km from the middle of the planet
struct Ring { float r, w, a; };
static const vector<Ring> RINGS{{41837, 60, .30f}, {42234, 60, .30f}, {42571, 60, .32f}, {44718, 110, .42f}, {45661, 120, .42f}, {47176, 60, .34f}, {47627, 90, .44f}, {48300, 120, .46f}, {51149, 420, .85f}};
static float bell(float x) { return expf(-x * x); }
// The dust between the rings. You only see it with the Sun behind it. The lanes are made up, but they are where Voyager 2 saw them
static V dustAt(float q, float angle) { // The angle goes from 0 to 1, and then it starts again
  V around = V{cosf(angle * 2 * PI), sinf(angle * 2 * PI), 0}; auto along = [&](float often, float wide, float seed) { return noise({around.x * often, around.y * often, q / wide + seed}); };
  float uneven = 1 + .20f * along(1.6f, 2600, 4) + .15f * along(5, 1100, 8) + .10f * along(14, 420, 15);
  float in = step(36800, 40200, q) * (1 - step(51350, 52400, q));
  float broad = clamp(.42f + .95f * fbm({q / 2300, 3.1f, 1}, 3)), lanes = powf(clamp(.46f + 1.15f * fbm({q / 620, 7.7f, 2}, 3, .62f)), 2.2f), fine = powf(clamp(.42f + 1.2f * noise({q / 170, 1.3f, 5})), 3);
  float dust = in * (.03f + .32f * broad * broad + 1.0f * lanes * (.35f + .65f * broad) + .46f * fine * broad) + .30f * bell((q - 43200) / 230) + .34f * bell((q - 45150) / 190);
  float bright = 1.05f * bell((q - 50024) / 130) + .30f * bell((q - 50024) / 420); // The brightest one of all
  for (float gap : {40950.f, 44130.f, 46480.f, 49150.f, 50620.f}) { float open = 1 - .88f * bell((q - gap) / 230); dust *= open; bright *= .3f + .7f * open; }
  float inner = .070f * step(29500, 37000, q) * (1 - step(37000, 40000, q)), out = .034f * step(51400, 52600, q) * (1 - step(52600, 60500, q)); float all = (dust + bright) * uneven;
  V warm = mix(mix(V{1, .30f, .12f}, V{1, .50f, .19f}, step(.04f, .30f, all)), V{1, .82f, .54f}, step(.28f, .95f, all)); return warm * all + V{1, .42f, .24f} * ((inner + out) * uneven);
}
static float coverAt(float q, float soft) { float cover = 0; for (auto &g : RINGS) { float w = g.w * .42f; cover = std::max(cover, g.a * step(g.r - w - soft, g.r - w + soft, q) * (1 - step(g.r + w - soft, g.r + w + soft, q))); } return cover; }
static void rings(const string &out) {
  int W = 2048, H = 512; vector<uint8_t> img((size_t)W * H * 4); rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float cover = 0; for (int i = 0; i < 4; i++) { float q = mix(FIRST, LAST, (x + (i + .5f) / 4) / W); c = c + dustAt(q, (y + .5f) / H); cover += coverAt(q, 6); } c = c * (.25f / BRIGHTEST); uint8_t *p = &img[((size_t)y * W + x) * 4]; p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); p[3] = 255 * clamp(cover / 4); } });
  FILE *f = fopen((out + "rings.rgba").c_str(), "wb"); fwrite(img.data(), 1, img.size(), f); fclose(f);
}

// --- The sky behind the planet: night, with a thin line of sunlight all around it --------------------------------------------
static V behind(V d) {
  V c = sky(d, 1.45f), cn = unit(MIDDLE), up = unit(V{0, 1, 0} - cn * cn.y), right = cross(cn, up); float b = dot(MIDDLE, d), miss = sqrtf(std::max(0.f, dot(MIDDLE, MIDDLE) - b * b)); if (b <= 0) return c;
  V side = d - cn * dot(d, cn); float sl = len(side); side = sl > 1e-5f ? side * (1 / sl) : up; float bright = .62f + .38f * dot(side, unit(up * .8f - right * .6f)); // The Sun is not quite in the middle behind it
  if (miss < 1) { V n = unit(d * (b - sqrtf(1 - miss * miss)) - MIDDLE); float edge = powf(1 - std::max(0.f, dot(n, d * -1)), 5); return V{.0036f, .0070f, .0088f} * (1 + .5f * fbm(n * 2.3f, 4)) + V{.10f, .34f, .36f} * (edge * bright * .5f); }
  float h = miss - 1; return c * (1 - expf(-h * 60)) + (V{.62f, 1.f, .96f} * (1.6f * expf(-h * 170)) + V{.20f, .62f, .66f} * (.46f * expf(-h * 42)) + V{.10f, .30f, .36f} * (.13f * expf(-h * 9))) * bright;
}

// --- The poster: a photo of the rings, printed in a few inks like the other posters ------------------------------------------
static float ball(float x, float y, float cx, float cy, float rx, float ry) { float u = (x - cx) / rx, v = (y - cy) / ry; return (sqrtf(u * u + v * v) - 1) * std::min(rx, ry); }
static float bar(float x, float y, float ax, float ay, float bx, float by, float r) { float px = x - ax, py = y - ay, qx = bx - ax, qy = by - ay, t = clamp((px * qx + py * qy) / (qx * qx + qy * qy)); px -= qx * t; py -= qy * t; return sqrtf(px * px + py * py) - r; }
static float robot(float x, float y) { // Wubbo from behind, 1 high, his feet at 0
  float s = ball(x, y, 0, .70f, .27f, .22f); s = std::min(s, bar(x, y, 0, .36f, 0, .46f, .135f)); s = std::min(s, bar(x, y, 0, .90f, -.02f, 1.0f, .014f)); s = std::min(s, ball(x, y, -.02f, 1.03f, .045f, .035f)); s = std::min(s, bar(x, y, -.07f, .22f, -.13f, .04f, .035f)); s = std::min(s, bar(x, y, .07f, .22f, .13f, .04f, .035f)); s = std::min(s, bar(x, y, 0, .22f, 0, .13f, .05f));
  s = std::min(s, bar(x, y, .14f, .44f, .25f, .30f, .038f)); return std::min(s, bar(x, y, -.14f, .44f, -.32f, .62f, .038f)); }
static float traveller(float x, float y) { // The player in a travel suit, 1 high, pointing at the rings with the right arm
  float s = ball(x, y, 0, .86f, .135f, .14f); s = std::min(s, bar(x, y, 0, .48f, 0, .63f, .125f)); s = std::min(s, bar(x, y, -.06f, .36f, -.075f, .03f, .058f)); s = std::min(s, bar(x, y, .06f, .36f, .075f, .03f, .058f)); s = std::min(s, bar(x, y, -.12f, .65f, -.20f, .42f, .042f)); s = std::min(s, bar(x, y, .12f, .66f, .25f, .84f, .040f)); return std::min(s, bar(x, y, .25f, .84f, .30f, 1.04f, .034f)); }
static float voyager(float x, float y) { // Its dish, its body and its long arms. The dish is 1 wide
  float s = ball(x, y, 0, 0, .50f, .46f); s = std::min(s, bar(x, y, .1f, -.1f, 1.05f, .52f, .018f)); s = std::min(s, ball(x, y, 1.05f, .56f, .13f, .10f)); s = std::min(s, bar(x, y, -.1f, -.2f, -.62f, -.72f, .020f)); s = std::min(s, bar(x, y, -.62f, -.72f, -.80f, -.90f, .065f)); return std::min(s, bar(x, y, -.2f, .1f, -1.25f, .75f, .010f)); }
static void poster(const string &out, bool isEmpty) {
  const int W = 1440, H = 1560, EDGE = 34; const V night = rgb(0x0c2a31), deep = rgb(0x174d53), teal = rgb(0x2f8284), aqua = rgb(0xa4dccf), cream = rgb(0xf4e6c2), gold = rgb(0xe8a765), paper = rgb(0xeedbb2); vector<uint8_t> img((size_t)W * H * 3);
  const float CX = 720, CY = 545, R = 208; // The planet on the paper
  rows(H, [&](int y) { for (int x = 0; x < W; x++) {
      // Three layers of spray, from coarse to fine
      auto grain = [&](int k) { return .30f * (.5f + .5f * noise({x / 7.f, y / 7.f, 3.f * k})) + .70f * ((hash(x / 2, y / 2, k) & 0xffff) / 65536.f); }; auto spray = [&](V a, V b, float t, int k) { return grain(k) < t ? b : a; };
      float dx = x - CX, dy = CY - y, away = sqrtf(dx * dx + dy * dy) / R, q = sqrtf(powf((dx - 7) / R, 2) + powf((dy + 5) / R, 2)) * 1.0f; V c;
      if (isEmpty) { // Nobody has been there with a camera, so there is only what Wubbo drew with a pencil
        c = spray(paper, rgb(0xe3cb9b), .18f + .25f * step(500, 1500, y), 1); V pencil = rgb(0x2b6467); float a = atan2f(dx, dy), wob = 1 + .010f * sinf(a * 3 + 1) + .007f * sinf(a * 7), press = .55f + .35f * noise({cosf(a) * 4, sinf(a) * 4, 2});
        auto line = [&](float s, float wide) { return clamp(.5f + (wide - fabsf(s)) / 1.6f); }; float ink = 0; float r0 = sqrtf(dx * dx + dy * dy) * wob; ink = std::max(ink, line(r0 - 250, 4.2f) * press); ink = std::max(ink, line(r0 - 246 - 6 * sinf(a * .5f), 2.4f) * .45f);
        // The rings stand upright. He heard that, but he is not sure
        for (int i = 0; i < 2; i++) { float u = (dx * cosf(.22f) + dy * sinf(.22f)) / (118 + 26 * i), v = (-dx * sinf(.22f) + dy * cosf(.22f)) / (408 + 32 * i), e = (sqrtf(u * u + v * v) - 1) * 118; bool isBehind = dx < 0 && r0 < 248; float dash = .5f + .5f * sinf(atan2f(u, v) * 44); if (!isBehind) ink = std::max(ink, line(e, 2.8f) * step(.35f, .6f, dash) * .8f); }
        // A question mark, in the middle
        float qx = dx + 4, qy = dy - 28; float hook = 1e9f; { float ha = atan2f(qx, qy), hr = sqrtf(qx * qx + qy * qy); if (ha > -1.75f && ha < 2.55f) hook = fabsf(hr - 62); for (float k : {-1.75f, 2.55f}) hook = std::min(hook, sqrtf(powf(qx - 62 * sinf(k), 2) + powf(qy - 62 * cosf(k), 2))); } hook = std::min(hook, bar(qx, qy, 62 * sinf(2.55f), 62 * cosf(2.55f), 2, -104, 0)); hook = std::min(hook, bar(qx, qy, 2, -150, 2, -151, 0) - 3);
        ink = std::max(ink, clamp(.5f + (13 - hook) / 2.2f)); ink *= grain(4) < .93f ? 1 : .35f; c = mix(c, pencil, clamp(ink)); // The words need something dark under them
        float ground = 1100 + 14 * sinf(x / 160.f) + 8 * noise({x / 60.f, 3, 3}); if (y > ground) c = spray(teal, deep, step(ground - 60, ground + 330, y) * .9f, 5); }
      else {
        c = spray(night, deep, .10f + .42f * expf(-fabsf(away - 1.9f) * .9f), 1); // Stars
        { int gx = x / 46, gy = y / 46; uint32_t s = hash(gx, gy, 77); if ((s & 15) < 6) { float sx = gx * 46 + 8 + (s >> 4 & 31), sy = gy * 46 + 8 + (s >> 9 & 31), sr = 1.6f + (s >> 14 & 7) * .42f; if (powf(x - sx, 2) + powf(y - sy, 2) < sr * sr) c = (s >> 20 & 3) ? cream : aqua; } }
        V a = {}; float km = q / KM; if (km > FIRST) { float angle = atan2f(dx, dy) / (2 * PI) + .5f; if (km < LAST) a = dustAt(km, angle); float light = a.x; // The light of the lanes in three steps, from gold to cream
          c = spray(c, gold, clamp(light * 2.3f + .03f), 2); c = spray(c, cream, clamp((light - .20f) * 2.4f), 3); float nu = bell((km - 67300) / 1300), mu = bell((km - 97700) / 3000); c = spray(c, rgb(0xd9785a), nu * .55f, 2); c = spray(c, rgb(0x6fb3c9), mu * .42f, 3); }
        if (away < 1.42f) { float glow = expf(-(away - 1) * 13); if (away >= 1) c = spray(c, teal, clamp(glow * 1.1f), 6); if (away >= 1 && away < 1.022f) c = cream; else if (away >= 1.022f && away < 1.05f) c = spray(c, aqua, .92f, 7); }
        if (away < 1) c = spray(rgb(0x081d23), night, .20f + .5f * step(.55f, 1, away) * clamp(.5f + (dy - dx) / (2 * R)), 8);
        // Who was there: on the deck, seen from behind, with the light of the rings on their edges
        float deck = 1118 + (x - 720.f) * (x - 720.f) / 9000.f; V dark = rgb(0x07181d); float who = std::min(robot((x - 560) / 215.f, (deck - 6 - y) / 215.f) * 215, traveller((x - 735) / 262.f, (deck + 4 - y) / 262.f) * 262); who = std::min(who, voyager((x - 1130) / 190.f, (900 - y) / 190.f) * 190);
        float rail = std::min(fabsf(y - (deck - 92)) - 6.5f, fabsf(y - (deck - 40)) - 2.6f); for (int i = -5; i <= 5; i++) { float px = 720 + i * 150 + 75, py = 1118 + (px - 720) * (px - 720) / 9000.f; rail = std::min(rail, bar(x, y, px, py - 92, px, py + 10, 6)); rail = std::min(rail, ball(x, y, px, py - 104, 11, 11)); }
        float all = std::min(who, rail); if (y > deck) all = std::min(all, deck - y); if (all < 4.5f && all > 0 && y < deck) { float toLight = clamp(1.15f - (y - 700) / 700.f); if (grain(9) < toLight * .95f) c = gold; } if (all <= 0) c = y > deck ? spray(dark, rgb(0x0f3a41), .10f + .30f * step(deck, deck + 400, y), 5) : dark; }
      // The paper around it, with a rough edge. The first coat of ink misses some spots
      float rough = 3.2f * noise({x / 22.f, y / 22.f, 40}) + 1.6f * noise({x / 7.f, y / 7.f, 41}), in = std::min(std::min(x, W - 1 - x), std::min(y, H - 1 - y)) - EDGE + rough; if (in < 0) c = mix(paper, rgb(0xe5d0a2), .4f * grain(12)); else if (!isEmpty && (hash(x / 2, y / 2, 90) & 1023) < 5) c = mix(c, paper, .7f);
      uint8_t *p = &img[((size_t)y * W + x) * 3]; p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); } });
  FILE *f = fopen((out + (isEmpty ? "empty.ppm" : "poster.ppm")).c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", W, H); fwrite(img.data(), 1, img.size(), f); fclose(f);
}

int main(int n, char **a) {
  string what = a[1], out = a[3]; makeStars();
  if (what == "sky") save("behind", atoi(a[2]), out, behind); if (what == "rings") rings(out); if (what == "poster") poster(out, false); if (what == "empty") poster(out, true);
  if (what == "place") { V p = poleOf(), m = unit(MIDDLE); printf("middle %f %f %f\npole %f %f %f\n", m.x, m.y, -m.z, p.x, p.y, -p.z); } // For Unity, where +z is straight ahead
}
