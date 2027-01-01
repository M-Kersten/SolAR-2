// Makes the lightest net of triangles over a height map that is nowhere further off than it may be there. It starts with two
// triangles and puts in the worst point again and again (after Garland and Heckbert, Fast polygonal approximation, 1995).
//    clang++ -O3 -std=c++17 net.cpp -o net
//    net HEIGHTS OFF SIDE EVERY OUT [POINTS]
// HEIGHTS and OFF: SIDE x SIDE floats, the height of every point and how far the net may be off there.
// EVERY: on the border only every so many points are used, so that it fits exactly against what lies beside it.
// POINTS: pairs of numbers (x, y) of points that have to be in the net, for example where a hole will be cut out.
// OUT: the number of points and of triangles, x and y of every point, and three corners of every triangle.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <queue>
#include <vector>

struct Worst {
    float off;
    int triangle, version;
    bool operator<(const Worst& other) const { return off < other.off; }
};

static int side;
static std::vector<float> height, allowed;
static std::vector<int> px, py;             // The points of the net
static std::vector<int> corner, across;     // For every edge: where it starts, and the same edge of the neighbour (or -1)
static std::vector<int> worstX, worstY, version, changed;
static std::priority_queue<Worst> queue_;

static float at(int x, int y) { return height[(size_t)y * side + x]; }

static long long turn(int ax, int ay, int bx, int by, int cx, int cy) {
    return (long long)(bx - cx) * (ay - cy) - (long long)(by - cy) * (ax - cx);
}

static int add(int a, int b, int c, int ab, int bc, int ca, int place = -1) {
    if (place < 0) {
        place = (int)corner.size();
        corner.resize(place + 3);
        across.resize(place + 3);
        worstX.push_back(0);
        worstY.push_back(0);
        version.push_back(0);
    }
    const int points[] = {a, b, c}, edges[] = {ab, bc, ca};
    for (int i = 0; i < 3; i++) {
        corner[place + i] = points[i];
        across[place + i] = edges[i];
        if (edges[i] >= 0)
            across[edges[i]] = place + i;
    }
    version[place / 3]++;
    changed.push_back(place / 3);
    return place;
}

static bool isInCircle(int a, int b, int c, int p) {
    const double dx = px[a] - px[p], dy = py[a] - py[p], ex = px[b] - px[p], ey = py[b] - py[p], fx = px[c] - px[p], fy = py[c] - py[p];
    const double d = dx * dx + dy * dy, e = ex * ex + ey * ey, f = fx * fx + fy * fy;
    return dx * (ey * f - e * fy) - dy * (ex * f - e * fx) + d * (ex * fy - ey * fx) < 0;
}

// Turns an edge around when that makes better triangles
static void improve(int edge) {
    const int other = across[edge];
    if (other < 0)
        return;
    const int mine = edge - edge % 3, theirs = other - other % 3;
    const int left = mine + (edge + 1) % 3, right = mine + (edge + 2) % 3, farLeft = theirs + (other + 2) % 3, farRight = theirs + (other + 1) % 3;
    const int a = corner[right], b = corner[edge], c = corner[left], d = corner[farLeft];
    if (!isInCircle(a, b, c, d))
        return;
    const int l = across[left], r = across[right], fl = across[farLeft], fr = across[farRight];
    const int one = add(a, d, c, -1, fl, l, mine), two = add(d, a, b, one, r, fr, theirs);
    improve(one + 1);
    improve(two + 2);
}

static void splitEdge(int point, int edge) {
    const int mine = edge - edge % 3, left = mine + (edge + 1) % 3, right = mine + (edge + 2) % 3;
    const int a = corner[right], b = corner[edge], c = corner[left], l = across[left], r = across[right], other = across[edge];
    if (other < 0) {
        const int one = add(point, a, b, -1, r, -1, mine), two = add(a, point, c, one, -1, l);
        improve(one + 1);
        improve(two + 2);
        return;
    }
    const int theirs = other - other % 3, farLeft = theirs + (other + 2) % 3, farRight = theirs + (other + 1) % 3;
    const int d = corner[farLeft], fl = across[farLeft], fr = across[farRight];
    const int one = add(a, b, point, r, -1, -1, mine), two = add(b, d, point, fr, -1, one + 1, theirs);
    const int three = add(d, c, point, fl, -1, two + 1), four = add(c, a, point, l, one + 2, three + 1);
    improve(one);
    improve(two);
    improve(three);
    improve(four);
}

static void put(int triangle, int x, int y) {
    const int e = triangle * 3, a = corner[e], b = corner[e + 1], c = corner[e + 2], point = (int)px.size();
    px.push_back(x);
    py.push_back(y);
    if (turn(px[a], py[a], px[b], py[b], x, y) == 0)
        return splitEdge(point, e);
    if (turn(px[b], py[b], px[c], py[c], x, y) == 0)
        return splitEdge(point, e + 1);
    if (turn(px[c], py[c], px[a], py[a], x, y) == 0)
        return splitEdge(point, e + 2);
    const int ab = across[e], bc = across[e + 1], ca = across[e + 2];
    const int one = add(a, b, point, ab, -1, -1, e), two = add(b, c, point, bc, -1, one + 1), three = add(c, a, point, ca, one + 2, two + 1);
    improve(one);
    improve(two);
    improve(three);
}

// A point that has to be in the net
static void require(int x, int y) {
    for (int t = 0; t < (int)corner.size() / 3; t++) {
        const int a = corner[t * 3], b = corner[t * 3 + 1], c = corner[t * 3 + 2];
        if ((px[a] == x && py[a] == y) || (px[b] == x && py[b] == y) || (px[c] == x && py[c] == y))
            return;
        const long long u = turn(px[a], py[a], px[b], py[b], x, y), v = turn(px[b], py[b], px[c], py[c], x, y), w = turn(px[c], py[c], px[a], py[a], x, y);
        if ((u >= 0 && v >= 0 && w >= 0) || (u <= 0 && v <= 0 && w <= 0))
            return put(t, x, y);
    }
}

// The point under a triangle that it misses by most
static void measure(int t) {
    const int a = corner[t * 3], b = corner[t * 3 + 1], c = corner[t * 3 + 2];
    const double whole = (double)turn(px[a], py[a], px[b], py[b], px[c], py[c]), way = whole > 0 ? 1 : -1;
    float worst = 0;
    if (whole != 0)
        for (int y = std::max(1, std::min({py[a], py[b], py[c]})); y <= std::min(side - 2, std::max({py[a], py[b], py[c]})); y++)
            for (int x = std::max(1, std::min({px[a], px[b], px[c]})); x <= std::min(side - 2, std::max({px[a], px[b], px[c]})); x++) {
                const double w = turn(px[a], py[a], px[b], py[b], x, y) * way, u = turn(px[b], py[b], px[c], py[c], x, y) * way, v = turn(px[c], py[c], px[a], py[a], x, y) * way;
                if (u < 0 || v < 0 || w < 0)
                    continue;
                const double net = (at(px[a], py[a]) * u + at(px[b], py[b]) * v + at(px[c], py[c]) * w) / (whole * way);
                const float off = (float)std::fabs(net - at(x, y)) / allowed[(size_t)y * side + x];
                if (off > worst && !(x == px[a] && y == py[a]) && !(x == px[b] && y == py[b]) && !(x == px[c] && y == py[c])) {
                    worst = off;
                    worstX[t] = x;
                    worstY[t] = y;
                }
            }
    if (worst > 1)
        queue_.push({worst, t, version[t]});
}

static std::vector<float> readFloats(const char* path, size_t many) {
    std::vector<float> all(many);
    FILE* file = fopen(path, "rb");
    if (!file || fread(all.data(), 4, many, file) != many)
        exit(1);
    fclose(file);
    return all;
}

int main(int count, char** words) {
    side = atoi(words[3]);
    height = readFloats(words[1], (size_t)side * side);
    allowed = readFloats(words[2], (size_t)side * side);
    const int every = atoi(words[4]), last = side - 1;
    px = {0, last, 0, last};
    py = {0, 0, last, last};
    add(0, 3, 1, add(3, 0, 2, -1, -1, -1), -1, -1);
    for (int i = every; i < last; i += every) {
        require(i, 0);
        require(i, last);
        require(0, i);
        require(last, i);
    }
    if (count > 6) {
        FILE* file = fopen(words[6], "rb");
        int point[2];
        while (file && fread(point, 4, 2, file) == 2)
            require(point[0], point[1]);
        if (file)
            fclose(file);
    }
    changed.clear();
    for (int t = 0; t < (int)corner.size() / 3; t++)
        measure(t);
    while (!queue_.empty()) {
        const Worst next = queue_.top();
        queue_.pop();
        if (version[next.triangle] != next.version)
            continue;
        put(next.triangle, worstX[next.triangle], worstY[next.triangle]);
        std::vector<int> now;
        now.swap(changed);
        std::sort(now.begin(), now.end());
        now.erase(std::unique(now.begin(), now.end()), now.end());
        for (int t : now)
            measure(t);
    }
    const int points = (int)px.size(), triangles = (int)corner.size() / 3;
    FILE* file = fopen(words[5], "wb");
    fwrite(&points, 4, 1, file);
    fwrite(&triangles, 4, 1, file);
    for (int i = 0; i < points; i++) {
        fwrite(&px[i], 4, 1, file);
        fwrite(&py[i], 4, 1, file);
    }
    fwrite(corner.data(), 4, corner.size(), file);
    fclose(file);
    printf("%d points, %d triangles\n", points, triangles);
}
