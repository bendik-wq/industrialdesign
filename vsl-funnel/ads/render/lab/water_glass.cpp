// A tumbler of water, traced ray by ray: glass and water with their real indices, a moving water surface, light that the glass gathers on the desk.
// Built and called by water_glass.py. Metres, x right, y away, z up, desk = z 0. Colours linear BGR.
#include <cmath>
#include <vector>
#include <cstring>
#include <algorithm>
typedef double D; typedef float f32;
struct V { D x, y, z; };
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; } static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, D k) { return {a.x * k, a.y * k, a.z * k}; } static inline D dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static inline V unit(V a) { return a * (1 / std::sqrt(dot(a, a))); }
struct Light { D c[3], u[3], v[3], col[3], kind, soft; };                 // kind 0 rectangle, 1 disc ; soft = share of the half size over which its edge fades
struct Scene {
    int n; const D *P;                                                       // profile of the solid glass: r z nr nz, closed, normals point out of the glass
    int inner; int nh; const D *H; D L, R, slosh[2]; bool full;              // first point that belongs to the inside ; water: height and slope over the radius, level, radius of the table
    D g[2], C[3], B[9], f, px, py;                                           // glass on the desk ; camera: place, right, forward, up, focal length and middle in pixels of the picture
    int w, h; const f32 *I; D desk[4], bill[5];                              // the picture behind the glass ; desk x0 x1 y0 y1 ; what stands upright behind it: distance, pixels a metre, its middle x, its foot y (pixels), brightness
    int nl; const Light *Li; D air[3];
    D zmax, rmax;
};
static const D NG = 1.50, NW = 1.333;
struct Hit { D t; V n; int k; };                                            // k 1 outer glass, 2 inner glass, 3 water
static inline void water(const Scene &s, D x, D y, D &h, D &hx, D &hy) {
    D r = std::sqrt(x * x + y * y), u = r / s.R * (s.nh - 1); int i = (int)u; if (i > s.nh - 2) i = s.nh - 2; u -= i; const D *a = s.H + 2 * i; h = a[0] * (1 - u) + a[2] * u; D d = a[1] * (1 - u) + a[3] * u; r = std::max(r, 1e-7); hx = d * x / r + s.slosh[0]; hy = d * y / r + s.slosh[1]; h += s.slosh[0] * x + s.slosh[1] * y;
}
static bool hit(const Scene &s, V o, V d, Hit &H) {
    o.x -= s.g[0]; o.y -= s.g[1]; H.t = 1e9; H.k = 0; const D e = 1e-7;
    D a = d.x * d.x + d.y * d.y, b = o.x * d.x + o.y * d.y, c = o.x * o.x + o.y * o.y, rm = s.rmax; D t0 = 0, t1 = 1e9;
    if (a > 1e-14) { D q = b * b - a * (c - rm * rm); if (q <= 0) return false; q = std::sqrt(q); t0 = (-b - q) / a; t1 = (-b + q) / a; } else if (c > rm * rm) return false;
    if (std::fabs(d.z) > 1e-14) { D p = (-1e-4 - o.z) / d.z, q = (s.zmax - o.z) / d.z; if (p > q) std::swap(p, q); t0 = std::max(t0, p); t1 = std::min(t1, q); } else if (o.z < -1e-4 || o.z > s.zmax) return false;
    if (t1 < std::max(t0, e)) return false;
    D za = o.z + d.z * std::max(t0, 0.), zb = o.z + d.z * t1; if (za > zb) std::swap(za, zb); za -= 1e-5; zb += 1e-5;
    for (int i = 0; i < s.n - 1; i++) {
        const D *p = s.P + 4 * i, *q = p + 4; D z0 = p[1], z1 = q[1], lo = std::min(z0, z1), hi = std::max(z0, z1); if (hi < za || lo > zb) continue; D dz = z1 - z0, T[2]; int m = 0;
        if (std::fabs(dz) < 1e-9) { if (std::fabs(d.z) < 1e-14) continue; D t = (z0 - o.z) / d.z; D x = o.x + t * d.x, y = o.y + t * d.y, r = std::sqrt(x * x + y * y), r0 = std::min(p[0], q[0]), r1 = std::max(p[0], q[0]); if (r < r0 || r > r1) continue; T[m++] = t; }
        else {
            D k = (q[0] - p[0]) / dz, r = p[0] + k * (o.z - z0), kd = k * d.z, A = a - kd * kd, B = b - r * kd, C = c - r * r;
            if (std::fabs(A) < 1e-14) { if (std::fabs(B) < 1e-14) continue; T[m++] = -C / (2 * B); }
            else { D q_ = B * B - A * C; if (q_ < 0) continue; q_ = std::sqrt(q_); D w = -(B + (B > 0 ? q_ : -q_)); T[m++] = w / A; if (std::fabs(w) > 1e-18) T[m++] = C / w; }
        }
        for (int j = 0; j < m; j++) {
            D t = T[j]; if (!(t > e) || t >= H.t) continue; D z = o.z + t * d.z, u; D x = o.x + t * d.x, y = o.y + t * d.y, r = std::sqrt(x * x + y * y);
            if (std::fabs(dz) < 1e-9) u = (r - p[0]) / (q[0] - p[0]); else { u = (z - z0) / dz; if (u < 0 || u > 1 || p[0] + u * (q[0] - p[0]) < 0) continue; }
            D nr = p[2] + u * (q[2] - p[2]), nz = p[3] + u * (q[3] - p[3]), l = 1 / std::sqrt(nr * nr + nz * nz); r = std::max(r, 1e-9); H.t = t; H.n = {nr * l * x / r, nr * l * y / r, nz * l}; H.k = i >= s.inner ? 2 : 1;
        }
    }
    if (s.full && std::fabs(d.z) > 1e-9) {                                 // the water: from its level a few steps to the wave
        D t = (s.L - o.z) / d.z, h, hx, hy; bool ok = true;
        for (int i = 0; i < 4 && ok; i++) { D x = o.x + t * d.x, y = o.y + t * d.y; if (x * x + y * y > s.R * s.R * 1.0) { ok = false; break; } water(s, x, y, h, hx, hy); D F = o.z + t * d.z - s.L - h, dF = d.z - hx * d.x - hy * d.y; if (std::fabs(dF) < 1e-6) { ok = false; break; } t -= F / dF; }
        if (ok && t > 2e-6 && t < H.t) { D x = o.x + t * d.x, y = o.y + t * d.y; if (x * x + y * y < s.R * s.R) { water(s, x, y, h, hx, hy); H.t = t; H.n = unit({-hx, -hy, 1}); H.k = 3; } }
    }
    return H.k > 0;
}
static inline bool wet(const Scene &s, V p) { if (!s.full) return false; D h, a, b, x = p.x - s.g[0], y = p.y - s.g[1], r = std::sqrt(x * x + y * y); if (r > s.R) { x *= s.R / r; y *= s.R / r; } water(s, x, y, h, a, b); return p.z < s.L + h; }
static inline void look(const Scene &s, D x, D y, D *c) {                   // the picture, between its pixels, its edge goes on
    x = std::min(std::max(x - .5, 0.), s.w - 1.001); y = std::min(std::max(y - .5, 0.), s.h - 1.001); int i = (int)x, j = (int)y; x -= i; y -= j; const f32 *p = s.I + 3 * (j * s.w + i), *q = p + 3 * s.w;
    for (int k = 0; k < 3; k++) c[k] = (p[k] * (1 - x) + p[k + 3] * x) * (1 - y) + (q[k] * (1 - x) + q[k + 3] * x) * y;
}
static void world(const Scene &s, V o, V d, D *c, bool top) {                          // what a ray meets that has left the glass
    for (int k = 0; k < 3; k++) c[k] = s.air[k];
    if (d.z < -1e-9) {
        D t = -o.z / d.z, x = o.x + t * d.x, y = o.y + t * d.y;
        if (x > s.desk[0] && x < s.desk[1] && y > s.desk[2] && y < s.desk[3]) {
            V q = V{x, y, 0} - V{s.C[0], s.C[1], s.C[2]}; const D *B = s.B; D a = q.x * B[0] + q.y * B[1] + q.z * B[2], b = q.x * B[3] + q.y * B[4] + q.z * B[5], e = q.x * B[6] + q.y * B[7] + q.z * B[8];
            if (b > .01) { D px = s.px + s.f * a / b, py = s.py - s.f * e / b; if (py < s.h + 400) { look(s, px, py, c); D over = std::max(0., std::max(py - s.h, std::max(-px, px - s.w))); if (over > 0) for (int k = 0; k < 3; k++) c[k] *= std::exp(-over / 500); return; } }
            return;
        }
    }
    if (d.y > 1e-6) {                                                       // the man and the room, upright behind the desk
        D t = (s.bill[0] - o.y) / d.y; if (t > 0) { D x = o.x + t * d.x, z = o.z + t * d.z; D py = s.bill[3] - z * s.bill[1], px = s.bill[2] + x * s.bill[1]; if (py > -500) { D q[3]; look(s, px, py, q); D k_ = s.bill[4] * std::exp(-std::max(0., -py) / 260) * std::exp(-std::max(0., std::max(-px, px - s.w)) / 400); for (int k = 0; k < 3; k++) c[k] += q[k] * k_; } }
    }
    for (int i = 0; i < s.nl; i++) {
        const Light &l = s.Li[i]; if (l.kind > 1.5 && !top) continue; V a{l.u[0], l.u[1], l.u[2]}, b{l.v[0], l.v[1], l.v[2]}, n{a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}, m = V{l.c[0], l.c[1], l.c[2]} - o; D k = dot(n, d); if (std::fabs(k) < 1e-12) continue; D t = dot(n, m) / k; if (t < 1e-4) continue;
        V q = o + d * t - V{l.c[0], l.c[1], l.c[2]}; D x = dot(q, a) / dot(a, a), y = dot(q, b) / dot(b, b), e = l.kind > .5 ? 1 - std::sqrt(x * x + y * y) : 1 - std::max(std::fabs(x), std::fabs(y)); if (e <= 0) continue; e = std::min(1., e / l.soft); e = e * e * (3 - 2 * e); for (int j = 0; j < 3; j++) c[j] += l.col[j] * e;
    }
}
static const D AB[3] = {1.0, .45, 1.2};                                      // what a metre of glass takes away: a breath of green
static bool trace(const Scene &s, V o, V d, D *out, bool eye = true) {                        // -> does it meet the glass ; out = light that comes this way
    struct R { V o, d; D w[3]; int depth; bool top, wt; }; R st[24]; int n = 0; st[n++] = {o, d, {1, 1, 1}, 0, false, false}; bool met = false; out[0] = out[1] = out[2] = 0;
    while (n) {
        R r = st[--n]; Hit h; if (!hit(s, r.o, r.d, h)) { D c[3]; world(s, r.o, r.d, c, r.top);
            if (eye && r.depth && !r.top && !r.wt) {                                 // hardly bent: what stands right behind the glass in the picture is seen through it, where it is
                D a = dot(r.d, d); if (a > .985) { D w = a > .9985 ? 1 : (a - .985) / .0135; const D *B = s.B; D x = r.d.x * B[0] + r.d.y * B[1] + r.d.z * B[2], y = r.d.x * B[3] + r.d.y * B[4] + r.d.z * B[5], z = r.d.x * B[6] + r.d.y * B[7] + r.d.z * B[8], q[3]; w = w * w * (3 - 2 * w); look(s, s.px + s.f * x / y, s.py - s.f * z / y, q); for (int k = 0; k < 3; k++) c[k] = c[k] * (1 - w) + q[k] * w; }
            } for (int k = 0; k < 3; k++) out[k] += r.w[k] * c[k]; continue; }
        met = true; V p = r.o + r.d * h.t; D cs = dot(r.d, h.n), n1, n2; bool enter = cs < 0; bool glass = false;
        if (h.k == 3) { n1 = enter ? 1. : NW; n2 = enter ? NW : 1.; } else { D side = h.k == 2 && wet(s, p) ? NW : 1.; n1 = enter ? side : NG; n2 = enter ? NG : side; glass = !enter; }
        if (glass) for (int k = 0; k < 3; k++) r.w[k] *= std::exp(-AB[k] * 4 * h.t);
        V N = enter ? h.n : h.n * -1.; cs = std::fabs(cs); D e = n1 / n2, q = 1 - e * e * (1 - cs * cs), F = 1; V T{0, 0, 0};
        if (q > 0) { D ct = std::sqrt(q), a = (n1 * cs - n2 * ct) / (n1 * cs + n2 * ct), b = (n1 * ct - n2 * cs) / (n1 * ct + n2 * cs); F = .5 * (a * a + b * b); T = r.d * e + N * (e * cs - ct); }
        V M = r.d + N * (2 * cs); D w = std::max(r.w[0], std::max(r.w[1], r.w[2]));
        if (r.depth > 11) continue;
        if (w * F > .012 && n < 23) st[n++] = {p + M * 1e-7, unit(M), {r.w[0] * F, r.w[1] * F, r.w[2] * F}, r.depth + 1, h.k == 3 && enter && q > 0, r.wt || n1 == NW};
        if (w * (1 - F) > .012 && n < 23) st[n++] = {p + T * 1e-7, unit(T), {r.w[0] * (1 - F), r.w[1] * (1 - F), r.w[2] * (1 - F)}, r.depth + 1, r.top, r.wt || n2 == NW};
    }
    return met;
}
static inline D rnd(unsigned &s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s * 2.3283064365386963e-10; }
static inline V ray(const Scene &s, D x, D y) { D a = (x - s.px) / s.f, e = (s.py - y) / s.f; const D *B = s.B; return unit({B[0] * a + B[3] + B[6] * e, B[1] * a + B[4] + B[7] * e, B[2] * a + B[5] + B[8] * e}); }
extern "C" void draw(const Scene *s_, int x0, int y0, int x1, int y1, f32 *O, f32 *Mi, int thr) {
    // O: the glass, colour times cover, cover ; Mi: the same, seen in the polish of the desk (may be null)
    const Scene &s = *s_; V C{s.C[0], s.C[1], s.C[2]};
#pragma omp parallel for schedule(dynamic, 4) num_threads(thr)
    for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) {
        unsigned sd = (unsigned)(y * 7919 + x * 104729 + 13) | 1; rnd(sd); D S[4] = {0, 0, 0, 0}, lo = 1e9, hi = -1e9; int n = 0, got = 0; D a[3];
        for (int pass = 0; pass < 2; pass++) {
            int m = pass ? 4 : 2; for (int j = 0; j < m; j++) for (int i = 0; i < m; i++) { D q[4] = {0, 0, 0, 0}; if (trace(s, C, ray(s, x + (i + rnd(sd)) / m, y + (j + rnd(sd)) / m), a)) { for (int k = 0; k < 3; k++) q[k] = std::min(a[k], 6.); q[3] = 1; got++; } D l = std::sqrt(q[1] + q[2]) + .3 * q[3]; lo = std::min(lo, l); hi = std::max(hi, l); for (int k = 0; k < 4; k++) S[k] += q[k]; n++; }
            if (hi - lo < .035) break;
        }
        if (got) { f32 *o = O + 4 * ((y - y0) * (x1 - x0) + x - x0); for (int k = 0; k < 4; k++) o[k] = (f32)(S[k] / n); }
        if (Mi) {
            D Sm[4] = {0, 0, 0, 0}; for (int j = 0; j < 4; j++) { V d = ray(s, x + (j % 2 + rnd(sd)) / 2, y + (j / 2 + rnd(sd)) / 2); if (d.z > -1e-4) continue; V p = C + d * (-C.z / d.z); if (p.x < s.desk[0] || p.x > s.desk[1] || p.y < s.desk[2] || p.y > s.desk[3]) continue; p.z = 1e-6; d.z = -d.z; if (trace(s, p, d, a, false)) { for (int k = 0; k < 3; k++) Sm[k] += std::min(a[k], 3.); Sm[3] += 1; } }
            f32 *o = Mi + 4 * ((y - y0) * (x1 - x0) + x - x0); for (int k = 0; k < 4; k++) o[k] = (f32)(Sm[k] / 4);
        }
    }
}
extern "C" void gather(const Scene *s_, const D *L, D rad, D half, int n, int q, f32 *E, int thr) {
    // light of a round lamp at L (radius rad) that reaches the desk through and past the glass: 1 = as if no glass stood there. E: n x n, half = half side in metres round the foot, q x q rays a cell
    const Scene &s = *s_; std::vector<std::vector<D>> A(thr, std::vector<D>(n * n, 0.));
#pragma omp parallel for schedule(static, 1) num_threads(thr)
    for (int t = 0; t < thr; t++) for (int j = t; j < n * q; j += thr) { unsigned sd = (unsigned)(j * 7349 + 77) | 1; rnd(sd); std::vector<D> &a = A[t]; D *e = a.data();
        for (int i = 0; i < n * q; i++) {
            D x = ((i + rnd(sd)) / (n * q) * 2 - 1) * half, y = ((j + rnd(sd)) / (n * q) * 2 - 1) * half, r = rad * std::sqrt(rnd(sd)), f = 6.2831853 * rnd(sd); V o{L[0] + r * std::cos(f), L[1] + r * std::sin(f), L[2]}, d = unit(V{x + s.g[0], y + s.g[1], 0} - o); D w = 1; bool ok = true;
            for (int k = 0; k < 12; k++) { Hit h; if (!hit(s, o, d, h)) break; V p = o + d * h.t; D cs = dot(d, h.n), n1, n2; bool en = cs < 0; if (h.k == 3) { n1 = en ? 1. : NW; n2 = en ? NW : 1.; } else { D side = h.k == 2 && wet(s, p) ? NW : 1.; n1 = en ? side : NG; n2 = en ? NG : side; } V N = en ? h.n : h.n * -1.; cs = std::fabs(cs); D u = n1 / n2, z = 1 - u * u * (1 - cs * cs); if (z <= 0) { d = unit(d + N * (2 * cs)); o = p + d * 1e-7; w *= .97; continue; } D ct = std::sqrt(z), a_ = (n1 * cs - n2 * ct) / (n1 * cs + n2 * ct), b_ = (n1 * ct - n2 * cs) / (n1 * ct + n2 * cs), F = .5 * (a_ * a_ + b_ * b_); if (rnd(sd) < F) d = unit(d + N * (2 * cs)); else d = unit(d * u + N * (u * cs - ct)); o = p + d * 1e-7; }
            if (d.z > -1e-6) continue; D m = -o.z / d.z; x = o.x + m * d.x - s.g[0]; y = o.y + m * d.y - s.g[1]; D u = (x / half + 1) * .5 * n - .5, v = (y / half + 1) * .5 * n - .5; int a0 = (int)std::floor(u), b0 = (int)std::floor(v); u -= a0; v -= b0;
            for (int c = 0; c < 4; c++) { int X = a0 + (c & 1), Y = b0 + (c >> 1); if (X >= 0 && X < n && Y >= 0 && Y < n) e[Y * n + X] += w * ((c & 1) ? u : 1 - u) * ((c >> 1) ? v : 1 - v); }
        } }
    for (int i = 0; i < n * n; i++) { D a = 0; for (auto &t : A) a += t[i]; E[i] = (f32)(a / (q * q)); }
}
