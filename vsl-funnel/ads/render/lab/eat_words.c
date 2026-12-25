// eat_words.c: letters as grains in a soft skin. Position based: grains push grains, grains push the skin, the skin holds its length and its air. y runs DOWN, units are pixels of his picture.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MX 4096
typedef struct { float x, y, px, py, a, r; int st; } G;   // st 0 = not there, 1 = in the belly, 2 = out in the world
static int head_[1 << 16], nxt[MX];
static inline float cl(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
static void pair(G *p, G *q, float mu) {
    float dx = q->x - p->x, dy = q->y - p->y, R = (p->r + q->r) * .97f, d2 = dx * dx + dy * dy; if (d2 >= R * R || d2 < 1e-6f) return;
    float d = sqrtf(d2), o = (R - d) * .5f; dx /= d; dy /= d; if (o > .35f * R) o = .35f * R; p->x -= dx * o; p->y -= dy * o; q->x += dx * o; q->y += dy * o;
    float tx = -dy, ty = dx, v = ((q->x - q->px) - (p->x - p->px)) * tx + ((q->y - q->py) - (p->y - p->py)) * ty, m = cl(v * .5f, -mu * o * 2, mu * o * 2); p->x += tx * m; p->y += ty * m; q->x -= tx * m; q->y -= ty * m; p->a -= m / p->r * .5f; q->a -= m / q->r * .5f;
}
// one frame. s: skin points (x y px py w) * m, rest = length of one skin edge, air = wanted area. hf: ground/his outline as heights from x0 in steps of hs (y of the surface), sk: floor for the skin. push: circles (x y r) that press on the skin
void step(G *g, int n, float *s, int m, float rest, float air, float give, float bend, float grav, float gx, int sub, int it, float drag, float mu, float *hf, float hx0, float hs, int hn, float sfloor, float *push, int np_, float vmax) {
    float dt = 1.f / 24 / sub, gg = grav * dt * dt, gxx = gx * dt * dt, D = powf(drag, 1.f / sub), cell = 0; for (int i = 0; i < n; i++) if (g[i].r > cell) cell = g[i].r; cell = cell * 2 + 1; float vm = vmax / 24 / sub;
    for (int q = 0; q < sub; q++) {
        for (int i = 0; i < n; i++) { G *p = g + i; if (!p->st) continue; float vx = cl((p->x - p->px) * D, -vm, vm), vy = cl((p->y - p->py) * D, -vm, vm); if (vx * vx + vy * vy < 4e-5f) vx = vy = 0; p->px = p->x; p->py = p->y; p->x += vx + gxx; p->y += vy + gg; }
        for (int i = 0; i < m; i++) { float *p = s + 5 * i; if (p[4] <= 0) continue; float vx = cl((p[0] - p[2]) * D * .997f, -vm, vm), vy = cl((p[1] - p[3]) * D * .997f, -vm, vm); p[2] = p[0]; p[3] = p[1]; p[0] += vx + gxx; p[1] += vy + gg * .6f; }
        for (int k = 0; k < it; k++) {
            memset(head_, -1, sizeof head_);
            for (int i = 0; i < n; i++) if (g[i].st) { int h = (((int)floorf(g[i].x / cell) * 73856093) ^ ((int)floorf(g[i].y / cell) * 19349663)) & 65535; nxt[i] = head_[h]; head_[h] = i; }
            for (int i = 0; i < n; i++) if (g[i].st) { int cx = floorf(g[i].x / cell), cy = floorf(g[i].y / cell); for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) for (int j = head_[(((cx + a) * 73856093) ^ ((cy + b) * 19349663)) & 65535]; j >= 0; j = nxt[j]) if (j > i && g[j].st == g[i].st) pair(g + i, g + j, mu); }
            // skin: length, air, stiffness
            if (m) {
                for (int i = 0; i < m; i++) { float *p = s + 5 * i, *r = s + 5 * ((i + 1) % m); float dx = r[0] - p[0], dy = r[1] - p[1], d = sqrtf(dx * dx + dy * dy) + 1e-6f, w = p[4] + r[4]; if (w <= 0) continue; float o = (d - rest) / d / w * (d > rest ? give : give * .25f); p[0] += dx * o * p[4]; p[1] += dy * o * p[4]; r[0] -= dx * o * r[4]; r[1] -= dy * o * r[4]; }
                float A = 0, P = 0; for (int i = 0; i < m; i++) { float *p = s + 5 * i, *r = s + 5 * ((i + 1) % m); A += p[0] * r[1] - r[0] * p[1]; P += hypotf(r[0] - p[0], r[1] - p[1]); } A *= .5f; float sg = A > 0 ? 1 : -1, l = cl((air - fabsf(A)) / P * .5f, -4, 4);
                for (int i = 0; i < m; i++) { float *p = s + 5 * i, *a = s + 5 * ((i + m - 1) % m), *b = s + 5 * ((i + 1) % m); if (p[4] <= 0) continue; float tx = b[0] - a[0], ty = b[1] - a[1], d = sqrtf(tx * tx + ty * ty) + 1e-6f; p[0] += ty / d * l * sg; p[1] -= tx / d * l * sg; p[0] += ((a[0] + b[0]) * .5f - p[0]) * bend; p[1] += ((a[1] + b[1]) * .5f - p[1]) * bend; }
                for (int i = 0; i < m; i++) { float *p = s + 5 * i; if (p[4] <= 0) continue; if (p[1] > sfloor) { p[1] = sfloor; p[0] += (p[2] - p[0]) * .5f; } for (int j = 0; j < np_; j++) { float dx = p[0] - push[3 * j], dy = p[1] - push[3 * j + 1], d = sqrtf(dx * dx + dy * dy) + 1e-6f; if (d < push[3 * j + 2]) { float o = (push[3 * j + 2] - d) / d * .5f; p[0] += dx * o; p[1] += dy * o; } } }
                // letters stay inside
                for (int i = 0; i < n; i++) if (g[i].st == 1) { G *p = g + i; int c = 0; for (int e = 0; e < m; e++) { float *a = s + 5 * e, *b = s + 5 * ((e + 1) % m); if ((a[1] > p->y) != (b[1] > p->y) && p->x < (b[0] - a[0]) * (p->y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; }
                    float bd = 1e9f, bx = 0, by = 0, bu = 0; int be = -1; for (int e = 0; e < m; e++) { float *a = s + 5 * e, *b = s + 5 * ((e + 1) % m); float ex = b[0] - a[0], ey = b[1] - a[1], u = cl(((p->x - a[0]) * ex + (p->y - a[1]) * ey) / (ex * ex + ey * ey + 1e-6f), 0, 1), qx = a[0] + ex * u, qy = a[1] + ey * u, d = (p->x - qx) * (p->x - qx) + (p->y - qy) * (p->y - qy); if (d < bd) { bd = d; bx = qx; by = qy; bu = u; be = e; } }
                    bd = sqrtf(bd) + 1e-6f; if (c && bd >= p->r) continue; float nx = (p->x - bx) / bd, ny = (p->y - by) / bd, o = c ? p->r - bd : p->r + bd; if (!c) { nx = -nx; ny = -ny; } if (o > 3 * p->r) o = 3 * p->r;
                    float *a = s + 5 * be, *b = s + 5 * ((be + 1) % m), wa = a[4] * (1 - bu), wb = b[4] * bu, wl = .5f, sw = wl + wa * (1 - bu) + wb * bu; p->x += nx * o * wl / sw * 1.f; p->y += ny * o * wl / sw; a[0] -= nx * o * wa / sw; a[1] -= ny * o * wa / sw; b[0] -= nx * o * wb / sw; b[1] -= ny * o * wb / sw;
                    float tx = -ny, ty = nx, v = (p->x - p->px) * tx + (p->y - p->py) * ty, f = cl(v, -mu * o, mu * o); p->x -= tx * f; p->y -= ty * f; p->a -= f / p->r * .5f; }
            }
            // the world: a line of heights (his real shoulder, a table)
            if (hn) for (int i = 0; i < n; i++) if (g[i].st == 2) { G *p = g + i; float u = (p->x - hx0) / hs; int j = u; if (u < 1 || j >= hn - 2) continue; float h = hf[j] + (hf[j + 1] - hf[j]) * (u - j), sl = (hf[j + 1] - hf[j]) / hs, nn = sqrtf(1 + sl * sl), d = (h - p->y) / nn; if (d < p->r && d > -60) { float nx = sl / nn, ny = -1 / nn, o = p->r - d; if (o > 12) o = 12; p->x += nx * o; p->y += ny * o; float tx = -ny, ty = nx, v = (p->x - p->px) * tx + (p->y - p->py) * ty, f = cl(v, -mu * .6f * o, mu * .6f * o); p->x -= tx * f; p->y -= ty * f; p->a += v / p->r * .5f; } }
        }
    }
}
// letters onto a picture. atlas: n cells of c*c, distance field 0..255 (128 = edge, sp = pixels of the cell per 127). out: h*w*3
void ink(unsigned char *im, int h, int w, const float *L, int n, const unsigned char *at, int c, float sp, const float *col, float al) {
    for (int i = 0; i < n; i++) { const float *p = L + 6 * i; float x = p[0], y = p[1], R = p[3], a = p[5] * al; int gl = p[4]; if (R <= .3f || a <= 0) continue; float cs = cosf(p[2]), sn = sinf(p[2]), k = c / (2 * R), soft = sp / 127.f / k;
        int x0 = floorf(x - R * 1.42f), x1 = ceilf(x + R * 1.42f), y0 = floorf(y - R * 1.42f), y1 = ceilf(y + R * 1.42f); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 >= w) x1 = w - 1; if (y1 >= h) y1 = h - 1; const unsigned char *A = at + (size_t)gl * c * c;
        for (int v = y0; v <= y1; v++) for (int u = x0; u <= x1; u++) { float dx = u - x, dy = v - y, sx = (dx * cs + dy * sn) * k + c * .5f, sy = (-dx * sn + dy * cs) * k + c * .5f; if (sx < 1 || sy < 1 || sx >= c - 2 || sy >= c - 2) continue; int ix = sx, iy = sy; float fx = sx - ix, fy = sy - iy; const unsigned char *q = A + iy * c + ix; float d = (q[0] * (1 - fx) + q[1] * fx) * (1 - fy) + (q[c] * (1 - fx) + q[c + 1] * fx) * fy, m = (d - 128) * soft + .5f; if (m <= 0) continue; if (m > 1) m = 1; m *= a; unsigned char *o = im + 3 * ((size_t)v * w + u); for (int z = 0; z < 3; z++) o[z] = o[z] * (1 - m) + col[z] * m + .5f; } }
}
