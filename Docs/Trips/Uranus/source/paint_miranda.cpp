// Paints what the player sees at "Miranda": the highest cliff that we know of, on a moon that is so small that you see that it is a ball.
//   mkdir -p out && clang++ -O3 -ffast-math -std=c++17 paint_miranda.cpp -o out/paint_miranda && ./out/paint_miranda 8192 out/
// The deck falls along the cliff, so the cliff is a shape of its own that goes up. It writes:
//   Miranda_wall.ppm    the cliff and the land on top of it. Across: along the cliff. Down: from far inland, over the edge, to the foot of the cliff.
//                       A step across or down is small close to the deck and large far away, see alongAt and downAt. And what looks large from the
//                       deck gets more pixels, see share
//   Miranda_wall.bin    the shape: columns, rows, and for every corner x y z u v. +Z is ahead, like in Unity
//   Miranda_far.ppm     360 x 180 degrees: the stars, and the plain 20 km below the edge
#define main other_main
#include "../../../Planets/source/paint_space.cpp"
#undef main
// In metres
static const float R = 235800, DEEP = 19500, EDGE_X = -4.7f, EDGE_Y = -1.05f, ROUND = .55f, STRAIGHT = 46;
static const V SUN = look(57, 19), URANUS = look(11, 27);
static const V SUNLIGHT = V{1, .955f, .885f} * .92f, SHINE = V{.17f, .50f, .58f} * .30f, REST = V{.060f, .076f, .094f};
static float chance(int i, int j, int k) { return (hash(i * 31 + 7, j * 17 + 3, k) & 0xffffff) / 16777215.f; }

// --- From a place in the picture (0 to 1) to a place on the cliff ---
static const float S0 = 3, BACK = -8.6f, AHEAD = 9.75f;
static float alongAt(float u) { return S0 * sinhf(mix(BACK, AHEAD, u)); }
static float alongStep(float u) { return S0 * coshf(mix(BACK, AHEAD, u)) * (AHEAD - BACK); }
static float acrossOf(float s) { return (asinhf(s / S0) - BACK) / (AHEAD - BACK); }
// Down the picture: 0 to TOP is the land, up to LOW the part that the deck falls along, and then the depth
static const float TOP = .125f, LOW = .685f, INLAND = 9.3f, GROW = 6.05f;
static const float SLOPE = STRAIGHT / (LOW - TOP), FALLOFF = SLOPE * (1 - LOW) / GROW;
static float downAt(float v) {
  if (v < TOP) { float k = (TOP - v) / TOP * INLAND, a = SLOPE * TOP / INLAND; return -a * sinhf(k); }
  return v < LOW ? (v - TOP) * SLOPE : STRAIGHT + FALLOFF * (expf((v - LOW) / (1 - LOW) * GROW) - 1); }
static float downStep(float v) { const float e = 1e-4f; return (downAt(v + e) - downAt(v - e)) / (2 * e); }
static float rowOf(float w) {
  if (w < 0) { float a = SLOPE * TOP / INLAND; return TOP - asinhf(-w / a) / INLAND * TOP; }
  return w < STRAIGHT ? TOP + w / SLOPE : LOW + logf((w - STRAIGHT) / FALLOFF + 1) / GROW * (1 - LOW); }

// --- The shape ---
/// Broken ice: flat faces that all look another way. Between some of them is a crack
static float facets(float x, float y, int seed, float &crack, float &tone) {
  int i = (int)floorf(x), j = (int)floorf(y), a1 = 0, b1 = 0, a2 = 0, b2 = 0; float f1 = 9, f2 = 9, h = 0; for (int b = j - 1; b <= j + 1; b++) for (int a = i - 1; a <= i + 1; a++) {
    float dx = a + .08f + .84f * chance(a, b, seed) - x, dy = b + .08f + .84f * chance(a, b, seed + 1) - y, c = (chance(a, b, seed + 6) - .5f) * .5f, ax = fabsf(dx + dy * c), ay = fabsf(dy - dx * c), d = .55f * std::max(ax, ay) + .45f * sqrtf(dx * dx + dy * dy);
    if (d < f1) { f2 = f1; a2 = a1; b2 = b1; f1 = d; a1 = a; b1 = b; h = chance(a, b, seed + 2) - .5f - (dx * (chance(a, b, seed + 3) - .5f) + dy * (chance(a, b, seed + 4) - .60f)) * 2.1f; tone = chance(a, b, seed + 5) - .5f; } else if (d < f2) { f2 = d; a2 = a; b2 = b; } }
  float open = chance(a1 + a2, b1 + b2, seed + 7); crack = open > .74f ? (1 - step(.004f, .016f + .055f * (open - .74f) / .26f, f2 - f1)) * step(.74f, .90f, open) : 0; return h; }
struct Size { float size, high; }; // From small to large
static const Size SIZES[] = {{.27f, .030f}, {.74f, .115f}, {2.1f, .38f}, {6.4f, 1.05f}, {23, 3.6f}, {85, 13}, {320, 48}, {1200, 165}, {4600, 560}};
/// How far it sticks out, in metres. WIDE = the size of what is too small to see
static float relief(float s, float w, float wide, float &crack, float &tone) {
  float below = std::max(0.f, w - STRAIGHT), far = sqrtf(s * s + below * below), h = 0; crack = 0; tone = 0; const float flat = mix(1, .32f, step(0, -5, w)), tall = w < 0 ? w : w / 1.9f;
  float bend = 2.0f * noise({s / 8, 1.5f, w / 12}), sway = .30f * noise({s / 1.5f, 3.5f, w / 2.4f});
  for (int k = 0; k < 9; k++) { const Size &z = SIZES[k]; float keep = 1 - step(.30f, .75f, wide / z.size); if (keep <= 0) continue; if (k > 3) keep *= step(z.size * .7f, z.size * 4.5f, far) * mix(1, .18f, step(0, -20 - .25f * far, w)); if (keep <= 0) continue;
    float c, t; float big = z.size > 5 ? 1 : z.size > 2 ? .35f : 0; float f = facets((s + bend * big + sway * std::min(1.f, z.size)) / z.size, (tall + bend * .5f * big) / z.size + 31, 100 + k * 10, c, t);
    // Not everywhere is it broken into small parts
    float rough = k < 2 ? step(-.45f, .25f, noise({s / (z.size * 7), 20.5f + k, w / (z.size * 9)})) : 1; h += keep * z.high * (f * rough - (k > 1 ? .34f : .2f) * c) * flat; crack = std::max(crack, keep * c * (k < 2 ? .25f * rough : k < 4 ? .62f : .5f)); tone += keep * t * (k < 2 ? .4f * rough : 1); }
  if (w > 0) { // It slid down here once, and that left grooves from top to bottom. And every few metres there is a ledge
    float smooth = step(.25f, -.35f, noise({s / 3.1f, 17, w / 7})) * step(0, 1.2f, w); if (wide < 1) h += (.17f * noise({s / 1.15f + .3f * noise({w / 9, 3, 1}), 4.5f, w / 19}) * (1 - step(.4f, 1, wide)) + (.075f * noise({s / .31f, .5f, w / 8}) + .030f * noise({s / .10f, 2.5f, w / 3.4f}) * (1 - step(.02f, .06f, wide))) * (1 - step(.08f, .2f, wide))) * (.35f + .65f * smooth);
    float layer = w / 6.9f + .62f * noise({s / 12, 8, w / 26}) + .035f * s / 6.9f, at = layer - floorf(layer); if (wide < 2) h += .85f * (step(0, .70f, at) - step(.78f, .95f, at)) * step(-.25f, .45f, noise({s / 7.5f, 12, floorf(layer) * 3.7f})) * (1 - step(.7f, 2, wide)) * step(.5f, 5, w);
  } else h += step(-12, -500, w) * 34 * std::max(0.f, fbm({s / 420, 3, w / 420}, 4)) + (.10f * noise({s / 2.5f, 1, w / 2.5f}) + .55f * noise({s / 11, 2, w / 11}) * step(-2, -14, w)) * step(0, -1.5f, w);
  return h; }
static float edgeAt(float s) { float a = fabsf(s), wide = a * 18.4f / 8192, wave = noise({s / 31, .5f, 2}) * .7f * step(4, 40, a) + detail({s / 700, 2.5f, 7}, 4, .5f, wide / 700) * .11f * a * step(60, 900, a); return EDGE_X + (s > 0 ? .20f * s * s / (s + 420) - .42f * std::max(0.f, s - 11000) : .15f * s * s / (a + 380) - .4f * std::max(0.f, a - 4500)) + wave - .8f * step(3, 16, a) * step(60, 18, a); }
static float leanAt(float w) { float d = std::max(0.f, w - 90); return .165f * d * d / (d + 700); }
static V baseAt(float s, float w, V &out) {
  float x = edgeAt(s), y = EDGE_Y - s * s / (2 * (R + DEEP)); if (w <= -ROUND) { out = {0, 1, 0}; return {x + w, y - w * w / (2 * (R + DEEP)), -s}; }
  if (w < ROUND) { float a = (w / ROUND + 1) * PI / 4; out = {sinf(a), cosf(a), 0}; return {x - ROUND + ROUND * sinf(a), y - ROUND + ROUND * cosf(a), -s}; }
  out = {1, 0, 0}; return {x + leanAt(w), y - w, -s}; }

// --- Who gets the pixels ---
// Somebody who looks along the cliff sees the side of a column almost from the front, but it takes only a few steps along the cliff. With the same steps
// at every height it is drawn with a handful of pixels, and a crack in it gets teeth. So a part that looks large gets more of them, from the parts around it
static const float HEADSET = 1146;  // Pixels of the headset in every radian
static const float ENOUGH = 1.4f;   // So many of those may one pixel of the picture cover
static const float PICTURE = 8192;  // How wide the picture is in the game
static const float DEEPEST = -46;   // Of the deck, in metres
/// The corners of the shape: how far along the cliff and how far down the picture they are, and where across the picture. The last one is for every corner
static vector<float> ALONG, DOWN, ACROSS; static vector<int> COLUMN, ROW; static int COLUMNS, ROWS;
static int corner(const vector<float> &list, const vector<int> &first, float place, float value) { int i = first[std::max(0, std::min(4096, (int)(place * 4096)))]; while (i + 2 < (int)list.size() && list[i + 1] <= value) i++; return i; }
static float acrossAt(float s, float v) { int i = corner(ALONG, COLUMN, acrossOf(s), s), r = corner(DOWN, ROW, v, v); float a = clamp((s - ALONG[i]) / (ALONG[i + 1] - ALONG[i])), b = clamp((v - DOWN[r]) / (DOWN[r + 1] - DOWN[r])); const float *p = &ACROSS[(size_t)r * COLUMNS + i]; return mix(mix(p[0], p[1], a), mix(p[COLUMNS], p[COLUMNS + 1], a), b); }
/// PLACES = the corners, seen from the middle of the deck. US = where across the picture they are when nobody gets more than another
static void share(const vector<V> &places, const vector<float> &us) {
  const int C = COLUMNS, R = ROWS, N = C - 1; vector<double> seen((size_t)R * N), even(N), mean(N), fair(N), need((size_t)R * N); int middle = 0; for (int i = 0; i < C; i++) if (fabsf(ALONG[i]) < fabsf(ALONG[middle])) middle = i;
  auto eyes = [&](int r) { return clamp(places[(size_t)r * C + middle].y, DEEPEST, 0); };
  for (int r = 0; r + 1 < R; r++) { // How large every part looks from the deck, when it is at that height. What is behind something else is 0
    vector<V> way(C); vector<double> angle(C); int near = 0; float least = 1e9f; for (int i = 0; i < C; i++) { V p = (places[(size_t)r * C + i] + places[(size_t)(r + 1) * C + i]) * .5f; p.y -= (eyes(r) + eyes(r + 1)) * .5f; float away = sqrtf(dot(p, p)); if (away < least) { least = away; near = i; } way[i] = p * (1 / away); angle[i] = atan2(ALONG[i], -p.x); }
    auto look = [&](int i, double &top, double to) { double at = (angle[i] + angle[i + 1]) / 2; V d = way[i + 1] - way[i]; if (at * to > top * to && angle[i + 1] > angle[i]) seen[(size_t)r * N + i] = sqrtf(dot(d, d)); if (at * to > top * to) top = at; };
    near = std::min(near, N - 1); double top = -9; for (int i = near; i < N; i++) look(i, top, 1); top = 9; for (int i = near; i >= 0; i--) look(i, top, -1); }
  for (int i = 0; i < N; i++) { even[i] = us[i + 1] - us[i]; seen[(size_t)(R - 1) * N + i] = seen[(size_t)(R - 2) * N + i]; }
  // First the same for every height: half as it was, and half as large as it looks on average
  double all = 0; int count = 0; for (int r = 0; r + 1 < R; r++) { float y = places[(size_t)r * C + middle].y; if (y > -46 && y < -1.3f) { count++; for (int i = 0; i < N; i++) mean[i] += seen[(size_t)r * N + i]; } }
  for (int i = 0; i < N; i++) { fair[i] = (mean[std::max(0, i - 1)] + mean[i] + mean[std::min(N - 1, i + 1)]) / 3; all += fair[i]; } for (int i = 0; i < N; i++) fair[i] = .55 * even[i] + .45 * fair[i] / all;
  // Then what a part needs at its own height, and a bit of that above and below it too. Otherwise a straight line gets steps
  const int AROUND = 8; for (int r = 0; r < R; r++) for (int i = 0; i < N; i++) { double sum = 0; for (int k = -AROUND; k <= AROUND; k++) { int q = std::max(0, std::min(R - 1, r + k)); double own = seen[(size_t)q * N + i]; if (q > 0 && q < R - 1) own = std::max(own, seen[(size_t)(q - 1) * N + i]); sum += own * (AROUND + 1 - abs(k)); } need[(size_t)r * N + i] = sum / ((AROUND + 1) * (AROUND + 1)) * HEADSET / (PICTURE * ENOUGH); }
  ACROSS.assign((size_t)R * C, 0); for (int r = 0; r < R; r++) { vector<double> room(fair), free(N), given(N), from(N); const double *n = &need[(size_t)r * N];
    for (int i = 0; i < N; i++) free[i] = n[i] > fair[i] * .98 ? 0 : fair[i] - std::max(n[i], fair[i] * .28);
    // Everybody asks the parts around them, on their own side of the deck. When somebody is asked for too much, everybody gets a part of it
    auto ask = [&](auto give) { for (int i = 0; i < N; i++) { double more = n[i] - fair[i] * .98, sum = 0; if (more <= 0) continue; auto pull = [&](int k) { return (i < middle) == (k < middle) ? free[k] * exp(-.5 * (i - k) * (i - k) / 36.) : 0; }; for (int k = 0; k < N; k++) sum += pull(k); if (sum > 1e-12) for (int k = 0; k < N; k++) give(i, k, pull(k) / sum * more); } };
    ask([&](int, int k, double much) { given[k] += much; }); ask([&](int i, int k, double much) { double real = much / std::max(1., given[k] / std::max(free[k], 1e-12)); room[i] += real; from[k] += real; });
    double at = 0, total = 0; for (int i = 0; i < N; i++) total += room[i] -= from[i]; for (int i = 0; i < N; i++) { at += room[i] / total; ACROSS[(size_t)r * C + i + 1] = std::min(1., at); } }
  // Below the picture its last row goes on
  for (int r = 1; r < R; r++) if (DOWN[r - 1] >= 1) for (int i = 0; i < C; i++) ACROSS[(size_t)r * C + i] = ACROSS[(size_t)(r - 1) * C + i]; }

static int W, H; static vector<float> HIGH, SPOT; static vector<uint8_t> CRACK, TONE;
/// How far along the cliff a pixel is, and how large it is there
static float alongOf(int i, int j) { return SPOT.empty() ? alongAt((i + .5f) / W) : SPOT[(size_t)j * W + i]; }
static float wideOf(int i, int j) { if (SPOT.empty()) return alongStep((i + .5f) / W) / W; int a = std::max(0, i - 12), b = std::min(W - 1, i + 12); return (SPOT[(size_t)j * W + b] - SPOT[(size_t)j * W + a]) / (b - a); }
static float highAt(float s, float w) { float row = clamp(rowOf(w)), u = (SPOT.empty() ? clamp(acrossOf(s)) : acrossAt(s, row)) * W - .5f, v = row * H - .5f; int i = std::max(0, std::min(W - 2, (int)u)), j = std::max(0, std::min(H - 2, (int)v)); float a = clamp(u - i), b = clamp(v - j); const float *p = &HIGH[(size_t)j * W + i]; return mix(mix(p[0], p[1], a), mix(p[W], p[W + 1], a), b); }
static V placeAt(int i, int j) { V n; i = std::max(0, std::min(W - 1, i)); j = std::max(0, std::min(H - 1, j)); V b = baseAt(alongOf(i, j), downAt((j + .5f) / H), n); return b + n * HIGH[(size_t)j * W + i]; }
/// Every place was measured once, so a thin crack that goes down at an angle is a stair. This rounds that off
template <class T> static void smooth(vector<T> &map) { vector<T> old(map); auto at = [&](const vector<T> &m, int i, int j) { return (float)m[(size_t)std::max(0, std::min(H - 1, j)) * W + std::max(0, std::min(W - 1, i))]; }; static const float K[5] = {.0625f, .25f, .375f, .25f, .0625f};
  rows(H, [&](int j) { for (int i = 0; i < W; i++) { float s = 0; for (int k = 0; k < 5; k++) s += K[k] * at(map, i + k - 2, j); old[(size_t)j * W + i] = (T)(std::is_integral<T>::value ? s + .5f : s); } }); rows(H, [&](int j) { for (int i = 0; i < W; i++) { float s = 0; for (int k = 0; k < 5; k++) s += K[k] * at(old, i, j + k - 2); map[(size_t)j * W + i] = (T)(std::is_integral<T>::value ? s + .5f : s); } }); }
/// How deep this place is in the ice. Less than 0 = outside. The edge is a bit round
static float inIce(V p) { float s = -p.z, top = EDGE_Y - s * s / (2 * (R + DEEP)), x = edgeAt(s), d = top - p.y, across = p.x - x; float w = std::max(0.f, d), ha = highAt(s, std::min(0.f, across)), hb = highAt(s, w), a = d + ha, b = leanAt(w) + hb - across; const float k = std::max(.06f, ROUND + .5f * (ha + hb)) * 1.25f; float m = std::max(0.f, k - fabsf(a - b)) / k; return std::min(a, b) - m * m * k / 4; }
/// How much light comes from there: 0 to 1
static float open(V p, V n, V l, float first, float grow, int steps, float soft) { float t = first, least = 1; for (int k = 0; k < steps; k++) { V q = p + n * (first * .4f) + l * t; float in = inIce(q); least = std::min(least, .5f - .5f * in / (soft * t)); if (least <= 0) return 0; t *= grow; } return step(0, 1, least); }

static V farAt(V d);
static V iceAt(int i, int j) {
  float v = (j + .5f) / H, s = alongOf(i, j), w = downAt(v), wide = std::max(wideOf(i, j), fabsf(downStep(v)) / H); V p = placeAt(i, j), n = unit(cross(placeAt(i, j + 1) - placeAt(i, j - 1), placeAt(i + 1, j) - placeAt(i - 1, j))); V outward; baseAt(s, w, outward); if (dot(n, outward) < 0) n = n * -1;
  size_t at = (size_t)j * W + i; float crack = CRACK[at] / 255.f, tone = TONE[at] / 127.5f - 1; float sun = std::max(0.f, dot(n, SUN)), step0 = std::max(.035f, wide * 1.6f);
  if (sun > 0) sun *= open(p, n, SUN, step0, 1.42f, 19, .16f); float shine = std::max(0.f, dot(n, URANUS)); float a = 0; static const V AROUND[7] = {{1, 0, 0}, {.7f, .7f, 0}, {.7f, -.7f, 0}, {.7f, 0, .7f}, {.7f, 0, -.7f}, {.45f, .63f, .63f}, {.45f, .63f, -.63f}};
  for (int k = 0; k < 7; k++) { V d = AROUND[k]; if (w < 0) d = {d.y, d.x, d.z}; a += open(p, n, unit(d + n * .25f), step0 * 1.3f, 1.9f, 6, .5f) / 7; }
  float stain = fbm({s / 1.9f, 4, w / 17}, 4), cloud = fbm({s / 26, 6, w / 44}, 4), fine = wide < .1f ? noise({s / .06f, 5, w / .06f}) * .5f + noise({s / .023f, 9, w / .023f}) * .5f : 0, layer = w > 0 ? noise({w / 2.7f + stain * .4f, 14, s / 160}) : 0;
  // Where frost lies it is white. Where a piece broke off you see the ice itself, and that is blue
  float bare = step(-.05f, .50f, tone * 1.15f + .55f * cloud + .10f * stain); V color = mix(V{.80f, .80f, .785f}, V{.36f, .49f, .56f}, bare * .82f) * (1 + .20f * cloud + .10f * layer);
  color = mix(color, V{.40f, .365f, .33f}, .66f * step(.10f, .80f, stain * .9f + .34f * layer)); color = color * (1 + .17f * fine);
  float dust = w > ROUND ? step(.36f, .78f, n.y) : step(.86f, .985f, n.y) * .5f; color = mix(color, V{.70f, .675f, .635f}, dust * .8f); color = mix(color, V{.17f, .33f, .41f}, crack * .72f);
  // Light that goes a bit into the ice, and comes out blue
  V deep = V{.016f, .070f, .092f} * (.35f + .5f * crack + .5f * bare) * a; V light = SUNLIGHT * sun + SHINE * (shine * a) + REST * a + V{.105f, .098f, .090f} * (a * a * .8f); V c = color * light + deep * (.35f + .65f * sun); float foot = step(8000, 18800, w); return foot > 0 ? mix(c, farAt(unit(p)), foot) : c; }

// --- The plain, 20 km below. In kilometres ---
static const float PIT[5] = {10, 4.6f, 2.0f, .85f, .34f};
/// Holes of all sizes. Every square of the plain has one, or none
static float pits(float x, float z, float wide) {
  float h = 0; for (int k = 0; k < 5; k++) { if (PIT[k] < wide * 1.6f) break; float cell = PIT[k] * (k == 0 ? 6.5f : 3.6f); int i = (int)floorf(x / cell), j = (int)floorf(z / cell);
    for (int b = j - 1; b <= j + 1; b++) for (int a = i - 1; a <= i + 1; a++) { if (chance(a, b, 900 + k) > (k < 2 ? .5f : .62f)) continue; float r = PIT[k] * (.45f + .85f * powf(chance(a, b, 910 + k), 2)), dx = x - (a + .1f + .8f * chance(a, b, 920 + k)) * cell, dz = z - (b + .1f + .8f * chance(a, b, 930 + k)) * cell, d2 = (dx * dx + dz * dz) / (r * r); if (d2 > 3.4f) continue;
      float d = sqrtf(d2), age = .35f + .65f * chance(a, b, 940 + k); float bowl = d < 1 ? std::max(-.155f, (d * d - 1) * .30f + .055f) : .055f * powf(d, -4.5f) * step(1.8f, 1.2f, d); if (d < .22f && r > 3) bowl += .05f * step(.22f, .06f, d); h += age * r * bowl; } }
  return h; }
/// Ridges beside each other, in the shape of a V: Miranda has a few such places, and nobody knows how they came
static float grooves(float x, float z, float wide, float &inside) { float cx = x - 27, cz = z + 33; float a = .55f; float u = cx * cosf(a) + cz * sinf(a), v = -cx * sinf(a) + cz * cosf(a); float bent = (sqrtf(u * u + 2.6f) - 1.6f) * .78f + v + 1.6f * noise({x * .11f, 3, z * .11f}) + .4f * noise({x * .5f, 4, z * .5f}); inside = step(0, 2.5f, bent + 17) * step(0, 2.5f, 19 - bent) * step(0, 3, 24 - fabsf(u) - .2f * v); auto one = [&](float f, float k, float push) { return (1 - step(.12f, .34f, wide * f)) * noise({bent * f, k, u * push}); }; return inside * (one(.62f, 1, 0) + .6f * one(1.5f, 5, .03f) + .33f * one(3.4f, 8, .05f) + .2f * one(8, 9, .3f)) * .36f; }
static float plainAt(float x, float z, float wide, float &inside) {
  float g = grooves(x, z, wide, inside), h = .42f * detail({x * .045f, 3, z * .045f}, 10, .57f, wide * .045f) + .10f * fabsf(detail({x * .4f, 7, z * .4f}, 6, .6f, wide * .4f)) * (1 - .72f * inside) + g + pits(x, z, wide) * (1 - .8f * inside);
  return h; }
static V paperAt(float x, float z, float wide) { V c = V{.80f, .775f, .715f} * (1 + .05f * noise({x * .6f, 2, z * .6f}) + .03f * noise({x * 3, 4, z * 3})); auto line = [&](float a, float every) { float d = fabsf(a / every - roundf(a / every)) * every; return expf(-powf(d / std::max(.07f, wide * .62f), 2)) * std::min(1.f, .16f / std::max(.07f, wide * .62f)); }; float l = std::max(line(x + .15f * noise({x * .2f, 1, z * .3f}), 9), line(z + .15f * noise({x * .3f, 6, z * .2f}), 9)); return mix(c, V{.30f, .33f, .37f}, clamp(l * .62f)); }
static V farAt(V d) {
  const float r = R / 1000, high = DEEP / 1000 + .001f; V c = {0, -(high + r), 0}; float b = dot(d, c), q = b * b - (dot(c, c) - r * r); if (q <= 0 || b < 0) { V s = sky(d, .85f) + sunAt(d, SUN, .06f, 1.6f, {1, .97f, .92f}); return s; }
  float t = b - sqrtf(q); V p = d * t, n0 = unit(p - c); V up = n0; // Kilometres along the ball, so that it stays flat for the pattern
  float a = acosf(clamp(up.y, -1, 1)) * r, k = a / std::max(1e-4f, sqrtf(up.x * up.x + up.z * up.z)); float x = up.x * k, z = up.z * k, straight = std::max(.02f, -dot(n0, d)), wide = t * (2 * PI / 8192) / sqrtf(straight), inside; const float e = std::max(.03f, wide * .7f);
  float h = plainAt(x, z, wide, inside), i2; float hx = (plainAt(x + e, z, wide, i2) - h) / e, hz = (plainAt(x, z + e, wide, i2) - h) / e; V n = unit(n0 - V{hx, 0, hz} * 1.25f); float light = std::max(0.f, dot(n, SUN)) * step(-.03f, .10f, dot(n0, SUN));
  if (light > 0) { float s = .22f, l = 1; for (int j = 0; j < 9; j++) { float hh = plainAt(x + SUN.x * s, z + SUN.z * s, std::max(wide, s * .12f), i2); l = std::min(l, .5f + .5f * (h + SUN.y * s - hh) / (.09f * s + .02f)); s *= 1.55f; } light *= step(0, 1, l); }
  V color = mix(V{.25f, .255f, .26f}, V{.60f, .60f, .59f}, clamp(.5f + .75f * fbm({x * .05f, 9, z * .05f}, 6, .58f) + .22f * detail({x * .7f, 2, z * .7f}, 4, .6f, wide * .7f))); color = mix(color, mix(V{.33f, .33f, .335f}, V{.74f, .74f, .73f}, clamp(.5f + 1.5f * grooves(x + .15f, z, wide, i2))), inside * .7f);
  V ground = color * (SUNLIGHT * light * .92f + SHINE * std::max(0.f, dot(n, URANUS)) + REST * .8f);
  // Here the good map stops
  float border = 31 + 6 * noise({z * .055f, 3, 1}) + 2.4f * noise({z * .24f, 5, 2}) + .9f * noise({z * .9f, 7, 3}), beyond = x - border + .16f * z * step(20, -60, z) * -1; float paper = step(-.6f, .9f, beyond), seam = expf(-powf((beyond - .2f) / (.55f + wide), 2)); V white = paperAt(x, z, wide) * (.44f + .60f * std::max(0.f, dot(n0, SUN)));
  return mix(ground, white, paper) * (1 - .35f * seam); }

static void write(const string &file, const vector<uint8_t> &img, int w, int h) { FILE *f = fopen(file.c_str(), "wb"); fprintf(f, "P6\n%d %d\n255\n", w, h); fwrite(img.data(), 1, img.size(), f); fclose(f); }
int main(int argc, char **argv) {
  W = atoi(argv[1]); H = W; const string out = argv[2], what = argc > 3 ? argv[3] : "all"; makeStars();
  if (what != "wall") { const int fw = W, fh = W / 2; vector<uint8_t> far((size_t)fw * fh * 3); const int SS = 2; rows(fh, [&](int y) { for (int x = 0; x < fw; x++) { V c; for (int k = 0; k < SS * SS; k++) { float u = (x + (k % SS + .5f) / SS) / fw, v = (y + (k / SS + .5f) / SS) / fh, a = (u - .5f) * 2 * PI, b = (.5f - v) * PI; c = c + farAt({sinf(a) * cosf(b), sinf(b), -cosf(a) * cosf(b)}); } c = film(c * (1.f / (SS * SS))); uint8_t *p = &far[((size_t)y * fw + x) * 3]; p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); } }); write(out + "Miranda_far.ppm", far, fw, fh); printf("far\n"); fflush(stdout); }
  if (what == "far") return 0;
  auto measure = [&] { HIGH.resize((size_t)W * H); CRACK.resize((size_t)W * H); TONE.resize((size_t)W * H);
    rows(H, [&](int j) { float w = downAt((j + .5f) / H), dw = fabsf(downStep((j + .5f) / H)) / H; for (int i = 0; i < W; i++) { float c, t; size_t at = (size_t)j * W + i; HIGH[at] = relief(alongOf(i, j), w, std::max(wideOf(i, j), dw), c, t); CRACK[at] = 255 * clamp(c); TONE[at] = 127.5f * (1 + clamp(t, -1, 1)); } }); smooth(HIGH); smooth(CRACK); smooth(TONE); };
  measure(); printf("shape\n"); fflush(stdout);
  // The corners of the shape: close together where the deck falls, and further apart elsewhere
  vector<float> us, vs; { float s = 0, u = acrossOf(0); us.push_back(u); for (; u < 1;) { float d = s < 7 ? .28f : .28f + (s - 7) * .105f; s += d; u = acrossOf(s); us.push_back(std::min(1.f, u)); } s = 0; u = acrossOf(0); vector<float> l; for (; u > 0;) { float d = s < 5 ? .30f : .30f + (s - 5) * .13f; s += d; u = acrossOf(-s); l.push_back(std::max(0.f, u)); } us.insert(us.begin(), l.rbegin(), l.rend()); }
  { vector<float> l; float w = 0; while (w > downAt(0)) { float d = w > -2 ? .20f : -w * .15f; w -= d; l.push_back(std::max(downAt(0), w)); } for (int k = l.size() - 1; k >= 0; k--) vs.push_back(rowOf(l[k])); w = 0; while (w < DEEP) { vs.push_back(rowOf(w)); w += w < STRAIGHT + 3 ? .27f : .27f + (w - STRAIGHT - 3) * .15f; } vs.push_back(rowOf(DEEP)); }
  FILE *f = fopen((out + "Miranda_wall.bin").c_str(), "wb"); int size[2] = {(int)us.size(), (int)vs.size()}; fwrite(size, 4, 2, f); float nearest = 1e9f, most = -1e9f;
  vector<V> places((size_t)size[0] * size[1]); for (int j = 0; j < size[1]; j++) for (int i = 0; i < size[0]; i++) { float s = alongAt(us[i]), w = downAt(vs[j]), h = 0; float ds = (i + 1 < size[0] ? alongAt(us[i + 1]) - s : s - alongAt(us[i - 1])) * .25f, dw = (j + 1 < size[1] ? downAt(vs[j + 1]) - w : w - downAt(vs[j - 1])) * .25f; for (int k = 0; k < 9; k++) h += highAt(s + ds * (k % 3 - 1), w + dw * (k / 3 - 1)) / 9; V n, p = baseAt(s, w, n) + baseAt(s, w, n) * 0; baseAt(s, w, n); p = p + n * h; if (w > -1 && w < STRAIGHT) { nearest = std::min(nearest, sqrtf(p.x * p.x + p.z * p.z)); if (fabsf(p.z) < 2) most = std::max(most, p.x); } places[(size_t)j * size[0] + i] = p; }
  // From here on the picture is divided by what the player sees
  COLUMNS = size[0]; ROWS = size[1]; DOWN = vs; for (float u : us) ALONG.push_back(alongAt(u)); for (auto [list, first] : {std::pair{&us, &COLUMN}, std::pair{&vs, &ROW}}) for (int k = 0; k <= 4096; k++) { int i = first->empty() ? 0 : first->back(); while (i + 2 < (int)list->size() && (*list)[i + 1] <= k / 4096.f) i++; first->push_back(i); }
  share(places, us); for (int j = 0; j < size[1]; j++) for (int i = 0; i < size[0]; i++) { V p = places[(size_t)j * size[0] + i]; float o[5] = {p.x, p.y, -p.z, ACROSS[(size_t)j * size[0] + i], vs[j]}; fwrite(o, 4, 5, f); } fclose(f); if (what == "shape") return 0;
  vector<float> spot((size_t)W * H); rows(H, [&](int j) { float v = (j + .5f) / H; int r = corner(DOWN, ROW, v, v), i = 0; float b = clamp((v - DOWN[r]) / (DOWN[r + 1] - DOWN[r])); auto at = [&](int k) { return mix(ACROSS[(size_t)r * COLUMNS + k], ACROSS[(size_t)(r + 1) * COLUMNS + k], b); };
    for (int x = 0; x < W; x++) { float u = (x + .5f) / W; while (i + 2 < COLUMNS && at(i + 1) <= u) i++; float from = at(i), to = at(i + 1); spot[(size_t)j * W + x] = mix(ALONG[i], ALONG[i + 1], clamp((u - from) / std::max(1e-9f, to - from))); } }); SPOT.swap(spot);
  measure(); printf("shape again\n"); fflush(stdout);
  vector<uint8_t> img((size_t)W * H * 3); rows(H, [&](int j) { for (int i = 0; i < W; i++) { V c = film(iceAt(i, j)); uint8_t *p = &img[((size_t)j * W + i) * 3]; p[0] = code(c.x); p[1] = code(c.y); p[2] = code(c.z); } }); write(out + "Miranda_wall.ppm", img, W, H); printf("light\n");
  printf("%d x %d corners, %d triangles. Closest to the middle of the deck: %.2f m\n", size[0], size[1], (size[0] - 1) * (size[1] - 1) * 2, nearest);
}
