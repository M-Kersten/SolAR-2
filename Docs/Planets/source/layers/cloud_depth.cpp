// How far away every layer of clouds in paint_space.cpp is, for cloud_layers.py.   clang++ -O3 -ffast-math -std=c++17 cloud_depth.cpp -o depth
// ./depth 1024 WORK/   writes WORK/night1_half.f32 and so on: in metres, 1024 x 512. The coasts of the clouds are the same as in paint_space.cpp
#define main paint_main
#include "../paint_space.cpp"
#undef main
#include <chrono>
struct Set { const char *name; vector<Layer> layers; };
static vector<Set> sets() { return {
 {"storm", {{{{{-180, 12}, {-150, 17}, {-125, 14}, {-108, 6}, {-91, 3}, {-78, -7}, {-62, -15}, {-40, -22}, {-15, -27}, {10, -26}, {35, -24}, {55, -21}, {72, -17}, {86, -4}, {98, 13}, {116, 23}, {135, 15}, {155, 10}, {180, 12}}, -5.6f, 0}, 1}}},
 {"night", {
    {{{{-180, 8}, {-150, 17}, {-122, 21}, {-98, 5}, {-78, -9}, {-55, -13}, {-32, -5}, {-10, 4}, {10, -3}, {28, -17}, {48, -25}, {80, -28}, {108, -25}, {126, -13}, {143, 4}, {160, 11}, {180, 8}}, -5.6f, 0}, 1},
    {{{{-180, 15}, {-155, 22}, {-126, 25}, {-104, 8}, {-84, 0}, {-60, -4}, {-42, 9}, {-18, 19}, {4, 24}, {24, 15}, {40, -5}, {54, -19}, {68, -15}, {78, 9}, {90, 25}, {102, 21}, {114, 3}, {125, -12}, {138, 6}, {156, 17}, {180, 15}}, -5.6f, 41.3f}, 12},
    {{{{-180, 6}, {-140, 9}, {-110, 3.5f}, {-88, 1.2f}, {-62, 2}, {-30, 6}, {0, 8}, {30, 4.5f}, {52, 2.2f}, {66, 3.5f}, {88, 6}, {112, 7}, {126, 4}, {150, 8}, {180, 6}}, -5.6f, 87.9f}, 150}}},
 {"shadow", {
    {{{{-180, 12}, {-155, 19}, {-128, 15}, {-108, 1}, {-92, -10}, {-74, -17}, {-52, -20}, {-30, -15}, {-12, -19}, {10, -24}, {30, -17}, {46, -3}, {56, 3}, {66, -8}, {80, -20}, {98, -17}, {114, 0}, {132, 16}, {155, 11}, {180, 12}}, -5.6f, 23.7f}, 1},
    {{{{-180, 17}, {-152, 21}, {-128, 10}, {-112, 13}, {-98, 5}, {-84, -5}, {-60, -9}, {-40, -3}, {-26, 4}, {-13, 11}, {-2, 0}, {14, -9}, {32, -10}, {50, 7}, {60, 13}, {72, 0}, {88, -9}, {104, -4}, {120, 9}, {145, 19}, {180, 17}}, -5.6f, 63.1f}, 12},
    {{{{-180, 5}, {-150, 7}, {-120, 3}, {-96, 5.5f}, {-80, 1.0f}, {-58, -1.5f}, {-38, .5f}, {-22, 3}, {-4, -1}, {16, -1}, {38, 1.5f}, {60, 5}, {80, 0}, {96, -1.5f}, {116, 2.5f}, {150, 6}, {180, 5}}, -5.6f, 119.4f}, 150}}}}; }
int main(int n, char **a) { // depth W out/
  int W = atoi(a[1]), H = W / 2; string out = a[2];
  for (auto &s : sets()) for (size_t k = 0; k < s.layers.size(); k++) {
    auto start = std::chrono::steady_clock::now(); const CloudField &f0 = s.layers[k].field; const float S = s.layers[k].scale, near = S > 1 ? 7 : 2.4f, pixel = 2 * PI / 8192;
    vector<float> half(W * H), mean(W * H), cover(W * H);
    rows(H, [&](int y) { for (int x = 0; x < W; x++) { float u = ((x + .5f) / W - .5f) * 2 * PI, v = (.5f - (y + .5f) / H) * PI; V d{sinf(u) * cosf(v), sinf(v), -cosf(u) * cosf(v)}; if (d.y > .62f) continue;
      float left = 1, t = near, sum = 0, weight = 0, mid = 0; for (int i = 0; i < 280 && t < 95 && left > .01f; i++) { V p = d * t; int m = t * pixel > .10f ? 5 : t * pixel > .035f ? 6 : 7; float in = step(near, near + 4, t), f = f0.inside(p, m) * (S > 1 ? in : 1.f) - (S > 1 ? 3 * (1 - in) : 0);
        if (f <= 0) { t += std::min(3.f, std::max(.05f + .004f * t, -f * .42f)); continue; } float ds = .10f + .011f * t, q = CloudField::thick(f, t), al = 1 - expf(-q * 2.6f * ds); sum += t * left * al; weight += left * al; left *= 1 - al; if (left < .5f && !mid) mid = t; t += ds; }
      int i = y * W + x; cover[i] = 1 - left; mean[i] = weight > .02f ? sum / weight * S : 0; half[i] = mid * S; } });
    double took = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count(); string base = out + s.name + std::to_string(k); saveDepth(base + "_half.f32", half); saveDepth(base + "_mean.f32", mean); saveDepth(base + "_cover.f32", cover); printf("%s layer %zu scale %g: %.1f s for %d x %d\n", s.name, k, S, took, W, H); fflush(stdout); }
}
