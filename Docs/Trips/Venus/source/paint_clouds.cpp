// Paints what you see from the balloon in the clouds of Venus, 54 km high: a sea of cloud with towers in it, in the light of a Sun behind haze.
//   clang++ -O3 -ffast-math -std=c++17 -I ../../../Planets/source paint_clouds.cpp -o paint_clouds && ./paint_clouds 8192 out/
// It writes venus_clouds.ppm, the far part, and venus_clouds_near.pam with venus_clouds_near_depth.f32, the clouds around the deck. prep_clouds.py
// and build_clouds.py of the planets make those ready, as for Jupiter. With "near" at the end it paints only the clouds around the deck, and with
// "layers" it only measures, for wind_clouds.py. The tools come from paint_space.cpp.
#define main paint_space_main
#include "paint_space.cpp"
#undef main

int main(int count, char **words) {
  const int W = count > 1 ? atoi(words[1]) : 2048; const string out = count > 2 ? words[2] : "";
  // How high the edge of the clouds is, in degrees, for each direction (0 = ahead, 90 = right): around the deck, 12 times as big and 150 times as big.
  // Ahead and to the right there is a gap in all three, where you look down
  const vector<Layer> layers{
    {{{{-180, 9}, {-155, 14}, {-128, 17}, {-104, 10}, {-86, 3}, {-68, -9}, {-46, -15}, {-18, -22}, {6, -25}, {26, -26}, {44, -17}, {60, -9}, {74, -13}, {88, -6}, {102, 7}, {122, 15}, {146, 11}, {180, 9}}, -5.6f, 151.3f}, 1},
    {{{{-180, 12}, {-150, 19}, {-126, 13}, {-104, 3}, {-92, 12}, {-84, 15}, {-76, 22}, {-68, 20}, {-62, 11}, {-55, 9}, {-49, 4}, {-44, 13}, {-37, 17}, {-31, 14}, {-25, 18}, {-19, 11}, {-14, 12}, {-8, -5}, {6, -15}, {13, -12}, {19, 4}, {24, 12}, {30, 11}, {36, 19}, {42, 18}, {47, 9}, {53, 10}, {60, -4}, {72, -2}, {80, 12}, {87, 14}, {96, 23}, {103, 20}, {112, 9}, {130, -2}, {152, 8}, {180, 12}}, -5.6f, 197.9f}, 12},
    {{{{-180, 4}, {-150, 6}, {-118, 3}, {-92, 5.5f}, {-70, 3}, {-48, 4}, {-30, 6}, {-14, 11}, {-2, 5}, {8, 8.5f}, {20, 14}, {32, 5}, {48, -6}, {62, 4}, {74, 9}, {90, 4.5f}, {110, 6}, {140, 3}, {180, 4}}, -5.6f, 233.7f}, 150}};
  const V sun = look(-34, 38), LIGHT{1.40f, 1.24f, .93f}, SKY{.285f, .255f, .190f}, BELOW{.330f, .158f, .050f};
  const V AIR = rgb(0xf3cf8c);
  auto haze = [&](V d) { return mix(AIR, V{1.f, .93f, .74f}, .55f * powf(clamp(.5f + .5f * dot(d, sun)), 5)); };

  auto trace = [&](const Layer &layer, V d, int size, V &c, float &left, float &depth) { // Adds one layer behind what is there already
    const CloudField &f0 = layer.field; const float S = layer.scale, near = S > 1 ? 7 : 2.4f, pixel = 2 * PI / size, along = dot(d, sun), glow = .50f * phase(along, .60f) + .50f * phase(along, -.15f); float t = near, sum = 0, weight = 0; if (d.y > .55f) return;
    for (int i = 0; i < 280 && t < 95 && left > .01f; i++) { V p = d * t; int n = t * pixel > .10f ? 5 : t * pixel > .035f ? 6 : 7; float in = step(near, near + 4, t), f = f0.inside(p, n) * (S > 1 ? in : 1.f) - (S > 1 ? 3 * (1 - in) : 0); if (f <= 0) { t += std::min(3.f, std::max(.05f + .004f * t, -f * .42f)); continue; }
      const float ds = .10f + .011f * t, k = CloudField::thick(f, t), a = 1 - expf(-k * 2.6f * ds), air = 1 - expf(-t * S / (S > 100 ? 5200.f : 1500.f)), open = expf(-std::max(0.f, f) * .55f), up = clamp(.5f + (p.y - f0.SEA) / 22), tau = f0.between(p, sun, 7, .18f, 5);
      V l = LIGHT * (.92f * glow * (.62f * expf(-tau * 1.15f) + .30f * expf(-tau * .30f) + .08f * expf(-tau * .06f))) + SKY * (open * (.30f + .62f * up)) + BELOW * (open * (.55f - .45f * up));
      const float deep = clamp(.50f - (p.y - f0.SEA) / 9 + 1.1f * noise({p.x / 13 + f0.seed, p.y / 6 + 40, p.z / 13}) - .10f * f); V acid = mix(V{.985f, .935f, .800f}, V{.900f, .700f, .420f}, deep * .62f);
      const float share = left * a; c = c + mix(l * acid, haze(d) * .92f, air) * share; sum += t * S * share; weight += share; left *= 1 - a; t += ds; }
    depth = weight > .02f ? sum / weight : 0; };

  // Above: thin haze in long streaks, with the Sun as a bright spot behind it. Below, in the gap: deeper and deeper orange
  auto space = [&](V d) { const float high = asinf(clamp(d.y, -1, 1)) / DEG, toSun = acosf(clamp(dot(d, sun), -1, 1)) / DEG;
    if (high < 0) { const float down = clamp(-high / 38); V c = mix(haze(d), rgb(0xc9802f), step(0, .32f, down)); c = mix(c, rgb(0x7e4316), step(.25f, 1.f, down)); return c * (1 + .16f * fbm({d.x * 5 + 3, d.z * 5, 1}, 5)); }
    V c = mix(haze(d), rgb(0xf7dc9e), step(0, 24, high)); c = mix(c, rgb(0xe9b765), step(28, 90, high));
    const float flat = 1 / (d.y + .16f), streak = fbm({d.x * flat * 1.1f + 7, d.z * flat * .42f, 3}, 6), veil = fbm({d.x * flat * .33f, d.z * flat * .30f + 9, 5}, 5);
    c = c * (1 + (.20f * streak + .16f * veil) * step(3, 22, high)); return c + V{1.f, .94f, .76f} * (1.15f * expf(-toSun / 2.4f) + .34f * expf(-toSun / 9) + .16f * expf(-toSun / 26)); };

  const string only = count > 3 ? words[3] : "";
  if (only == "layers") { // For wind_clouds.py: how far away the two far layers are, and how thick. 1024 x 512, rows from the top
    for (int which = 1; which < 3; which++) { vector<float> data(1024 * 512 * 2);
      rows(512, [&](int y) { for (int x = 0; x < 1024; x++) { float u = ((x + .5f) / 1024 - .5f) * 2 * PI, v = (.5f - (y + .5f) / 512) * PI, left = 1, depth = 0; V c; trace(layers[which], V{sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}, 2048, c, left, depth);
        data[((size_t)y * 1024 + x) * 2] = depth; data[((size_t)y * 1024 + x) * 2 + 1] = 1 - left; } });
      FILE *f = fopen((out + "venus_clouds_layer" + std::to_string(which) + ".f32").c_str(), "wb"); fwrite(data.data(), 4, data.size(), f); fclose(f); }
    return 0; }

  const int H = W / 2, SS = 2; vector<uint8_t> img((size_t)W * H * 4); vector<float> far(1024 * 512);
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V c; float a = 0, z = 0, w = 0; for (int j = 0; j < SS; j++) for (int i = 0; i < SS; i++) { float u = ((x + (i + .5f) / SS) / W - .5f) * 2 * PI, v = (.5f - (y + (j + .5f) / SS) / H) * PI, left = 1, depth = 0; trace(layers[0], V{sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}, W * SS, c, left, depth); a += 1 - left; z += depth * (1 - left); w += 1 - left; }
      const float e = std::max(a, 1e-3f); a /= SS * SS; if (a > .985f) a = 1; uint8_t *p = &img[((size_t)y * W + x) * 4]; c = film(c * (1 / e)); float grain = ((hash(x, y, 3) & 255) / 255.f - .5f) / 255; p[0] = code(c.x + grain * c.x); p[1] = code(c.y + grain * c.y); p[2] = code(c.z + grain * c.z); p[3] = 255 * a + .5f;
      const int k = std::max(1, W / 1024); if (x % k == 0 && y % k == 0) far[(size_t)(y / k) * 1024 + x / k] = a > .05f ? z / w : 0; } });
  savePam(out + "venus_clouds_near.pam", W, H, img); saveDepth(out + "venus_clouds_near_depth.f32", far);
  if (only != "near") save("venus_clouds", W, out, [&](V d) { V c; float left = 1, depth; trace(layers[1], d, W * 2, c, left, depth); trace(layers[2], d, W * 2, c, left, depth); return left > .01f ? c + space(d) * left : c; });
}
