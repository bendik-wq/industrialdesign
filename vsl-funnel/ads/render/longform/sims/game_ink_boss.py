"""Bake for the reel r_boss_level.py: 500 attempts at one gap, 500 NOs, one pit. Plain python (numba), half a second a take:  python3 game_ink_boss.py        (or with numbers: cast these takes and keep the best)"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../lab', HERE + '/..']
import math, time, numpy as np
import game_ink as G; from game_ink import *
W, H_, ROWS, PITCH, N = 6.2, 1.15, 40, .3425, 500                              # pit, height of the runner, courses, height of a course, blocks (world units)
SLOT = np.array((7.05, 1.66)); OFF, CHEST = .34, .44; G_, VM = 33., 16.
# when they hit him, in seconds before the last block lies still (the reel adds its own zero): waves of attempts, (centre, how many, spread)
WAVES = [(-8.83, 1, 0), (-8.13, 1, 0), (-7.53, 2, .06), (-6.98, 3, .09), (-6.48, 5, .11), (-5.93, 10, .12), (-5.28, 26, .14), (-4.65, 52, .15), (-3.62, 100, .17), (-2.70, 100, .16), (-1.75, 100, .15), (-.98, 99, .11), (-.36, 1, 0)]
def fall(z0, v0, z1):
    """seconds from height z0 (speed v0 up) down to z1"""
    z, v, t = z0, v0, 0.
    while z > z1: v = max(-VM, v - G_ / 480); z += v / 480; t += 1 / 480
    return t
def bake(seed=1, show=False):
    g = np.random.default_rng(100 + seed); goal, H = courses(N, W, ROWS, PITCH, seed, gap=.028); r_ = goal[:, 1] / PITCH; f_ = g.uniform(0, 6.3, 3); pr = r_ + 1.5 * np.sin(1.15 * goal[:, 0] + .33 * r_ + f_[0]) + .9 * np.sin(2.4 * goal[:, 0] - .21 * r_ + f_[1]) + g.uniform(0, 1.3, N); order = np.argsort(pr); depth = ROWS * PITCH; floor = -depth
    hits = np.sort(np.concatenate([c + (np.linspace(-1, 1, n) * s if n > 1 else np.zeros(1)) + g.normal(0, s * .15, n) for c, n, s in WAVES])); assert len(hits) == N
    # the last block belongs in the middle of the top course, where a jump ends
    top = np.flatnonzero(goal[:, 1] > depth - PITCH); last = top[np.argmin(np.abs(goal[top, 0] - 3.1))]; order = np.r_[order[order != last], last]
    X0, V0, t0, land = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N), np.zeros(N); kind = np.zeros(N, int); pw = np.ones(N); start = np.zeros(N); rows = []; hit = np.zeros((N, 3)); F = int(2.35 * 48) + 1; sup = {i: np.flatnonzero((np.abs(goal[:, 1] - goal[i, 1] + PITCH) < .01) & (np.abs(goal[:, 0] - goal[i, 0]) < H[:, 0] + H[i, 0])) for i in range(N)}
    for j, i in enumerate(order):
        th = hits[j]; gx, gz = goal[i, 0], goal[i, 1] + floor; lone = j < 4 or j == N - 1; best = None
        for tr in range(1 if lone else 5):                                       # a few candidates for this attempt; the one whose jump suits the place of its block runs
            z_ = g.random(); vk = g.normal(1, .035) if not lone else 1.; press = g.normal(-.26, .24) if not lone else -.14; hold = np.clip(g.normal(.27, .06), .06, .36) if not lone else .30; press = min(press, .34)
            if not lone and z_ < .05: press, hold = 99., 0.                       # runs straight off the edge
            elif not lone and z_ < .13: hold = g.uniform(.04, .12)                # a tap: far too short
            P, inf = play(-5.4, 0., vk, press, hold, 0., 9.7, 0, -1., 2.3, 48, int(g.integers(1 << 30))); tj = inf[0]; a = tj + (g.uniform(.22, .52) if not lone else .40)
            while P[int(a * 48), PZ] * H_ + CHEST < gz + .75 and a > tj + .1: a -= .02
            f = int(a * 48); hx, hz = P[f, PX] * H_, P[f, PZ] * H_ + CHEST
            sc = abs(hx - (gx * .5 + 1.0))
            if best is None or sc < best[0]: best = (sc, a, hx, hz, vk, press, hold)
        _, a, hx, hz, vk, press, hold = best; s = int(g.integers(1 << 30)); P, inf = play(-5.4, 0., vk, press, hold, 0., 9.7, 0, a, 2.35, 48, s); rows.append(P.astype(np.float32)); start[j] = th - a; hit[j] = th, hx, hz
        if gx > 4.15 and not lone:                                               # these fall short: thrown from the slot straight into the pit
            kind[i] = 1; v0 = g.uniform(1.6, 3.0); tau = fall(SLOT[1], v0, gz); X0[i] = (*SLOT, 0); V0[i] = (0, v0, g.choice([-1, 1]) * g.uniform(.5, 2)); land[i] = th + tau * .55; t0[i] = land[i] - tau; pw[i] = max(2., g.uniform(9, 11.5) * tau / (SLOT[0] - gx))
        else:
            v0 = g.uniform(.2, 1.8); tau = fall(hz, v0, gz); X0[i] = (hx + OFF, hz, 0); pw[i] = 1.5; V0[i] = (0, v0, g.choice([-1, 1]) * g.uniform(1, 4)); t0[i] = th; land[i] = th + tau
    # nobody lands before what carries him: push late ones back a little (their attempt moves with them)
    num = np.empty(N, int); num[order] = np.arange(N); push = np.zeros(N)
    for i in np.argsort(goal[:, 1]):
        if len(sup[i]): push[i] = max(0., (land[sup[i]] + push[sup[i]]).max() + .04 - land[i])
    t0 += push; land += push; start += push[order]; hit[:, 0] += push[order]
    Z0 = t0.min() - .02; walls = np.array([[W / 2, floor - 1., W / 2 + 3, 1.], [-1., floor / 2, 1., -floor / 2], [W + 1., floor / 2, 1., -floor / 2]]); goal2 = goal + (0, floor, 0); secs = land.max() - Z0 + 1.2
    T, push_ = tumble(X0, V0, H, t0 - Z0, land - Z0, pw, walls, secs, goal2, mu=.12, up=140., damp=14., pull=200., near=.2, sub=8, stiff=2.)
    E = T[-1]; a = np.degrees(np.abs((E[:, 2] + np.pi) % (2 * np.pi) - np.pi)); t_ = np.sort(E[:, 1] + H[:, 1])[-13:]; off = E[:, :2] - goal2[:, :2]; tops = [i for i in range(N) if goal[i, 1] > depth - PITCH]; z_ = E[tops, 1] + H[tops, 1]; tops = sorted(tops, key=lambda i: goal[i, 0]); zl = E[tops, 1] + H[tops, 1]; edge = float(np.abs(zl[:3] - np.median(zl)).max() + .5 * np.abs(zl[-2:] - np.median(zl)).max())
    q = dict(off=OFF, pw=pw, T=T.astype(np.float32), H=H, goal=goal2, land=land, t0=t0, X0=X0, kind=kind, order=order, num=num, rows=np.array(rows), start=start, hit=hit, zero=Z0, floor=floor, push=push_)
    return q, dict(seed=seed, top=(round(float(z_.min()), 3), round(float(np.median(z_)), 3), round(float(z_.max()), 3)), edge=round(edge, 3), tilt=np.percentile(a, (50, 90, 100)).round(1), toptilt=a[tops].max().round(1), rms=np.sqrt((off ** 2).mean(0)).round(3), pushed=round(float(push.max()), 2), last=round(float(land[last]), 2), before=round(float(np.delete(land, last).max() - land[last]), 2))
if __name__ == '__main__':
    t = time.time(); best = None
    for s in ([int(x) for x in sys.argv[1:]] or [156]):                       # 156 = the best of 200 takes: flattest road, last block alone
        q, r = bake(s); flat = r['top'][2] - r['top'][0]; sc = flat + r['edge'] + .01 * r['toptilt'] + .002 * r['tilt'][1] + 3 * max(0., r['before'] + .24); print(r, round(sc, 3), round(time.time() - t, 1), 's', flush=True)
        if best is None or sc < best[0]: best = (sc, q, r)
    q, r = best[1:]; d = G.M.LF + '/sims/boss_money.npz'; np.savez_compressed(d, **q); print('kept', r['seed'], f'{os.path.getsize(d) / 1e6:.1f} MB')
